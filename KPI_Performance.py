import glob
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# 1. PAGE CONFIG & STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="BAKTI 4G LTE KPI Monitoring",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    div[data-testid="metric-container"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        padding: 14px 18px;
        border-radius: 10px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. DATA LOADER (CACHED PER FILE FOR FAST INCREMENTAL UPDATE)
# ---------------------------------------------------------
DATA_FOLDER = "Data_KPI"

NEEDED_COLS = [
    "Local Date", "Week", "Site ID", "Site ID Opsel", "Site Name",
    "Transmission Type", "Satellite/MW Brand", "Provinsi", "Kab/Kota",
    "Status", "Status Kahar",
    "Availability (%)", "Availability Num", "Availability Denum",
    "Accessibility (%)", "RRC Setup SR Num", "RRC Setup SR Denum",
    "ERAB Setup SR Num", "ERAB Setup SR Denum",
    "S1 Signaling SR Num", "S1 Signaling SR Denum",
    "Retainability (%)", "Retainability Num", "Retainability Denum",
    "Traffic/Payload (MB)", "User Throughput DL (Mbps)",
    "DL PRB Utilization (%)", "Good CQI (%)", "Average Active User",
]


@st.cache_data(show_spinner=False)
def load_single_csv(filepath: str, mtime: float) -> pd.DataFrame:
    df = pd.read_csv(
        filepath,
        sep=None,
        engine="python",
        usecols=lambda c: c.strip() in NEEDED_COLS,
    )
    df.columns = [c.strip() for c in df.columns]

    df["Date_Parsed"] = pd.to_datetime(df["Local Date"], errors="coerce")
    df["Year"] = df["Date_Parsed"].dt.year
    df["Month_Period"] = df["Date_Parsed"].dt.to_period("M")
    df["Month_Label"] = df["Date_Parsed"].dt.strftime("%b %Y")

    num_cols = [c for c in df.columns if c not in [
        "Local Date", "Site ID", "Site ID Opsel", "Site Name",
        "Transmission Type", "Satellite/MW Brand", "Provinsi", "Kab/Kota",
        "Status", "Status Kahar", "Date_Parsed", "Year", "Month_Period", "Month_Label"
    ]]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def load_all_data(data_folder: str = DATA_FOLDER) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(data_folder, "*.csv")))
    if not files:
        return pd.DataFrame()
    dfs = [load_single_csv(f, os.path.getmtime(f)) for f in files]
    return pd.concat(dfs, ignore_index=True)


# ---------------------------------------------------------
# 3. LOAD DATA & SIDEBAR FILTERS
# ---------------------------------------------------------
with st.spinner("Memuat data KPI harian..."):
    raw_df = load_all_data(DATA_FOLDER)

if raw_df.empty:
    st.error(f"Folder `{DATA_FOLDER}/` kosong atau tidak ditemukan. Pastikan semua file CSV bulanan berada di dalam folder `{DATA_FOLDER}/`.")
    st.stop()

st.sidebar.header("🎛️ Filter Operasional")

years = sorted(raw_df["Year"].dropna().unique().astype(int).tolist())
selected_years = st.sidebar.multiselect("Tahun", years, default=years)

df_year = raw_df[raw_df["Year"].isin(selected_years)]
month_map = (
    df_year[["Month_Period", "Month_Label"]]
    .dropna()
    .drop_duplicates()
    .sort_values("Month_Period")
)
all_month_labels = month_map["Month_Label"].tolist()
selected_months = st.sidebar.multiselect("Bulan", all_month_labels, default=all_month_labels)

provinces = sorted(df_year["Provinsi"].dropna().unique().tolist())
selected_provs = st.sidebar.multiselect("Provinsi", provinces, default=provinces)

avail_kabs = sorted(
    df_year[df_year["Provinsi"].isin(selected_provs)]["Kab/Kota"].dropna().unique().tolist()
)
selected_kabs = st.sidebar.multiselect("Kab/Kota (Opsional)", avail_kabs, default=[])

statuses = sorted(df_year["Status"].dropna().unique().tolist())
selected_status = st.sidebar.multiselect("Status BAPL", statuses, default=statuses)

kahar_list = sorted(df_year["Status Kahar"].dropna().unique().tolist())
selected_kahar = st.sidebar.multiselect("Status Kahar", kahar_list, default=kahar_list)

sla_threshold = st.sidebar.slider("Target SLA Availability (%)", 90.0, 99.5, 95.0, 0.5)

filtered_df = df_year[
    (df_year["Month_Label"].isin(selected_months))
    & (df_year["Provinsi"].isin(selected_provs))
    & (df_year["Status"].isin(selected_status))
    & (df_year["Status Kahar"].isin(selected_kahar))
]
if selected_kabs:
    filtered_df = filtered_df[filtered_df["Kab/Kota"].isin(selected_kabs)]

if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter saat ini.")
    st.stop()

# ---------------------------------------------------------
# 4. HEADER & KPI SCOREBOARDS
# ---------------------------------------------------------
st.title("📡 BAKTI 4G LTE Network KPI Dashboard")
min_dt = filtered_df["Date_Parsed"].min().strftime("%d %b %Y")
max_dt = filtered_df["Date_Parsed"].max().strftime("%d %b %Y")
st.caption(f"Periode Data: **{min_dt} – {max_dt}** | Total Site Aktif Terfilter: **{filtered_df['Site ID'].nunique()} Site**")

total_avail_num = filtered_df["Availability Num"].sum()
total_avail_den = filtered_df["Availability Denum"].sum()
weighted_avail = (total_avail_num / total_avail_den * 100) if total_avail_den > 0 else 0.0

rrc_sr = filtered_df["RRC Setup SR Num"].sum() / filtered_df["RRC Setup SR Denum"].sum()
erab_sr = filtered_df["ERAB Setup SR Num"].sum() / filtered_df["ERAB Setup SR Denum"].sum()
s1_sr = filtered_df["S1 Signaling SR Num"].sum() / filtered_df["S1 Signaling SR Denum"].sum()
weighted_access = (rrc_sr * erab_sr * s1_sr) * 100

ret_num = filtered_df["Retainability Num"].sum()
ret_den = filtered_df["Retainability Denum"].sum()
weighted_retain = (ret_num / ret_den * 100) if ret_den > 0 else 0.0

total_payload_tb = filtered_df["Traffic/Payload (MB)"].sum() / (1024 * 1024)

site_summary = (
    filtered_df.groupby(
        ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"],
        as_index=False,
    )
    .agg(
        Avail_Num=("Availability Num", "sum"),
        Avail_Denum=("Availability Denum", "sum"),
        Avg_Access=("Accessibility (%)", "mean"),
        Avg_Retain=("Retainability (%)", "mean"),
        Total_Payload_GB=("Traffic/Payload (MB)", lambda x: x.sum() / 1024),
        Avg_DL_Thp=("User Throughput DL (Mbps)", "mean"),
    )
)
site_summary["Weighted_Avail (%)"] = (site_summary["Avail_Num"] / site_summary["Avail_Denum"] * 100).round(2)
below_sla_count = (site_summary["Weighted_Avail (%)"] < sla_threshold).sum()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("🟢 Weighted Availability", f"{weighted_avail:.2f}%", f"{weighted_avail - sla_threshold:+.2f}% vs SLA")
c2.metric("📶 Weighted Accessibility", f"{weighted_access:.2f}%")
c3.metric("🔗 Weighted Retainability", f"{weighted_retain:.2f}%")
c4.metric("📦 Total Payload", f"{total_payload_tb:,.2f} TB")
c5.metric(f"⚠️ Site < {sla_threshold:.0f}% SLA", f"{below_sla_count} Site", f"dari {len(site_summary)} site", delta_color="inverse")

st.divider()

# ---------------------------------------------------------
# 5. CHARTS: MONTHLY TREND & REGIONAL BREAKDOWN
# ---------------------------------------------------------
col_left, col_right = st.columns([1.4, 1])

with col_left:
    st.subheader("📈 Tren Weighted Availability Bulanan")
    monthly_trend = (
        filtered_df.groupby(["Month_Period", "Month_Label"], as_index=False)
        .agg(Num=("Availability Num", "sum"), Denum=("Availability Denum", "sum"))
        .sort_values("Month_Period")
    )
    monthly_trend["Weighted Availability (%)"] = (monthly_trend["Num"] / monthly_trend["Denum"] * 100).round(2)

    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=monthly_trend["Month_Label"],
            y=monthly_trend["Weighted Availability (%)"],
            mode="lines+markers+text",
            text=monthly_trend["Weighted Availability (%)"].apply(lambda v: f"{v:.2f}%"),
            textposition="top center",
            line=dict(color="#4E79A7", width=3),
            marker=dict(size=8, color="#4E79A7"),
            name="Weighted Availability",
        )
    )
    fig_trend.add_hline(
        y=sla_threshold,
        line_dash="dash",
        line_color="#E15759",
        annotation_text=f"Target SLA ({sla_threshold:.1f}%)",
        annotation_position="bottom right",
    )
    fig_trend.update_layout(
        height=370,
        margin=dict(l=20, r=20, t=20, b=20),
        yaxis=dict(range=[max(80, monthly_trend["Weighted Availability (%)"].min() - 2), 100.5], title="Availability (%)"),
        xaxis=dict(title=""),
        plot_bgcolor="white",
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
    st.subheader("🗺️ Sebaran Site & Availability per Wilayah")
    reg_summary = (
        filtered_df.groupby(["Provinsi", "Kab/Kota"], as_index=False)
        .agg(
            Total_Site=("Site ID", "nunique"),
            Num=("Availability Num", "sum"),
            Denum=("Availability Denum", "sum"),
        )
    )
    reg_summary["Weighted Availability (%)"] = (reg_summary["Num"] / reg_summary["Denum"] * 100).round(2)

    fig_tree = px.treemap(
        reg_summary,
        path=["Provinsi", "Kab/Kota"],
        values="Total_Site",
        color="Weighted Availability (%)",
        color_continuous_scale=["#E15759", "#F1CE63", "#59A14F"],
        range_color=[90, 100],
        hover_data={"Total_Site": True, "Weighted Availability (%)": ":.2f"},
    )
    fig_tree.update_layout(height=370, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_tree, use_container_width=True)

st.divider()

# ---------------------------------------------------------
# 6. SITE PERFORMANCE TABLE (COLOR-CODED SLA)
# ---------------------------------------------------------
st.subheader("📋 Detail Performa per Site (Diurutkan dari Availability Terendah)")

search_site = st.text_input("🔍 Cari Site ID / Site ID Opsel / Nama Site:", "")
display_df = site_summary.sort_values("Weighted_Avail (%)", ascending=True).copy()

if search_site:
    q = search_site.strip().lower()
    display_df = display_df[
        display_df["Site ID"].str.lower().str.contains(q, na=False)
        | display_df["Site ID Opsel"].str.lower().str.contains(q, na=False)
        | display_df["Site Name"].str.lower().str.contains(q, na=False)
    ]

display_cols = [
    "Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota",
    "Status", "Satellite/MW Brand", "Weighted_Avail (%)",
    "Avg_Access", "Avg_Retain", "Total_Payload_GB", "Avg_DL_Thp",
]
display_df = display_df[display_cols].rename(
    columns={
        "Weighted_Avail (%)": "Availability (%)",
        "Avg_Access": "Accessibility (%)",
        "Avg_Retain": "Retainability (%)",
        "Total_Payload_GB": "Total Payload (GB)",
        "Avg_DL_Thp": "Avg DL Thp (Mbps)",
    }
)


def highlight_sla(val):
    if pd.isna(val):
        return ""
    if val < sla_threshold:
        return "background-color: #FEE2E2; color: #991B1B; font-weight: bold;"
    elif val < 98.0:
        return "background-color: #FEF3C7; color: #92400E;"
    return "background-color: #DCFCE7; color: #166534;"


styled_table = (
    display_df.style
    .map(highlight_sla, subset=["Availability (%)"])
    .format({
        "Availability (%)": "{:.2f}%",
        "Accessibility (%)": "{:.2f}%",
        "Retainability (%)": "{:.2f}%",
        "Total Payload (GB)": "{:,.2f}",
        "Avg DL Thp (Mbps)": "{:.2f}",
    })
)

st.dataframe(styled_table, use_container_width=True, height=450, hide_index=True)
