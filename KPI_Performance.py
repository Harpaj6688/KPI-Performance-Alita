import glob
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# 1. PAGE CONFIG & CLEAN LIGHT STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="BAKTI 4G LTE KPI Performance",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; }
    div[data-testid="metric-container"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        padding: 12px 14px;
        border-radius: 10px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    div[data-testid="stMetricValue"] { font-size: 1.45rem; }
    div[data-testid="stMetricLabel"] { font-size: 0.80rem; font-weight: 600; color: #475569; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. DATA LOADER (CACHED PER FILE WITH VERSION BUMP)
# ---------------------------------------------------------
DATA_FOLDER = "Data_KPI"
CACHE_VERSION = "v4"

NEEDED_COLS = [
    "Local Date", "Week", "Site ID", "Site ID Opsel", "Site Name",
    "Transmission Type", "Satellite/MW Brand", "Provinsi", "Kab/Kota",
    "Status", "Status Kahar",
    "Availability (%)", "Availability Num", "Availability Denum",
    "Accessibility (%)", "RRC Setup SR Num", "RRC Setup SR Denum",
    "ERAB Setup SR Num", "ERAB Setup SR Denum",
    "S1 Signaling SR Num", "S1 Signaling SR Denum",
    "Retainability (%)", "Retainability Num", "Retainability Denum",
    "Payload DL (MB)", "Payload UL (MB)", "Traffic/Payload (MB)",
    "User Throughput DL (Mbps)", "User Throughput UL (Mbps)",
    "Cell Throughput DL (Mbps)", "Cell Throughput UL (Mbps)",
    "DL PRB Utilization (%)", "UL PRB Utilization (%)",
    "Good CQI (%)", "Average Active User", "Max Active User",
]


@st.cache_data(show_spinner=False)
def load_single_csv(filepath: str, mtime: float, version: str) -> pd.DataFrame:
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

    text_cols = {
        "Local Date", "Site ID", "Site ID Opsel", "Site Name",
        "Transmission Type", "Satellite/MW Brand", "Provinsi", "Kab/Kota",
        "Status", "Status Kahar", "Date_Parsed", "Year", "Month_Period", "Month_Label",
    }
    for col in df.columns:
        if col not in text_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def load_all_data(data_folder: str = DATA_FOLDER) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(data_folder, "*.csv")))
    if not files:
        return pd.DataFrame()
    dfs = [load_single_csv(f, os.path.getmtime(f), CACHE_VERSION) for f in files]
    return pd.concat(dfs, ignore_index=True)


# ---------------------------------------------------------
# 3. LOAD DATA & GLOBAL SIDEBAR FILTERS
# ---------------------------------------------------------
with st.spinner("Memuat dataset KPI harian..."):
    raw_df = load_all_data(DATA_FOLDER)

if raw_df.empty:
    st.error(f"Folder `{DATA_FOLDER}/` kosong atau belum terbaca.")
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

st.sidebar.divider()
sla_threshold = st.sidebar.slider("Baseline / Target SLA (%)", 90.0, 99.5, 95.0, 0.5)
prb_threshold = st.sidebar.slider("Threshold High PRB Util (%)", 50.0, 95.0, 70.0, 5.0)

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
# 4. HEADER & SHARED AGGREGATIONS
# ---------------------------------------------------------
min_dt = filtered_df["Date_Parsed"].min().strftime("%d %b %Y")
max_dt = filtered_df["Date_Parsed"].max().strftime("%d %b %Y")
nan_val = float("nan")

st.title("📡 BAKTI 4G LTE Network & Site KPI Monitor")
st.caption(
    f"Periode Data: **{min_dt} – {max_dt}** | "
    f"Total Site Aktif: **{filtered_df['Site ID'].nunique()} Site** | "
    f"Penyedia MSS: **PT Alita Praya Mitra**"
)

total_avail_num = filtered_df["Availability Num"].sum()
total_avail_den = filtered_df["Availability Denum"].sum()
weighted_avail = (total_avail_num / total_avail_den * 100) if total_avail_den > 0 else 0.0

rrc_sr = filtered_df["RRC Setup SR Num"].sum() / max(filtered_df["RRC Setup SR Denum"].sum(), 1)
erab_sr = filtered_df["ERAB Setup SR Num"].sum() / max(filtered_df["ERAB Setup SR Denum"].sum(), 1)
s1_sr = filtered_df["S1 Signaling SR Num"].sum() / max(filtered_df["S1 Signaling SR Denum"].sum(), 1)
weighted_access = (rrc_sr * erab_sr * s1_sr) * 100

ret_num = filtered_df["Retainability Num"].sum()
ret_den = filtered_df["Retainability Denum"].sum()
weighted_retain = (ret_num / ret_den * 100) if ret_den > 0 else 0.0

total_payload_tb = filtered_df["Traffic/Payload (MB)"].sum() / (1024 * 1024)


def build_site_summary(df_source: pd.DataFrame) -> pd.DataFrame:
    summary = (
        df_source.groupby(
            ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"],
            as_index=False,
        )
        .agg(
            Avail_Num=("Availability Num", "sum"),
            Avail_Denum=("Availability Denum", "sum"),
            Accessibility=("Accessibility (%)", "mean"),
            Retainability=("Retainability (%)", "mean"),
            Payload_GB=("Traffic/Payload (MB)", lambda x: x.sum() / 1024),
            DL_Thp_Mbps=("User Throughput DL (Mbps)", "mean"),
            DL_PRB_Util=("DL PRB Utilization (%)", "mean"),
            Good_CQI=("Good CQI (%)", "mean"),
            Avg_Active_User=("Average Active User", "mean"),
        )
    )
    summary["Availability (%)"] = pd.to_numeric(
        summary["Avail_Num"] / summary["Avail_Denum"].replace(0, nan_val) * 100, errors="coerce"
    ).round(2)
    summary["Accessibility (%)"] = pd.to_numeric(summary["Accessibility"], errors="coerce").round(2)
    summary["Retainability (%)"] = pd.to_numeric(summary["Retainability"], errors="coerce").round(2)
    summary["Payload (GB)"] = pd.to_numeric(summary["Payload_GB"], errors="coerce").round(2)
    summary["DL Thp (Mbps)"] = pd.to_numeric(summary["DL_Thp_Mbps"], errors="coerce").round(2)
    summary["DL PRB (%)"] = pd.to_numeric(summary["DL_PRB_Util"], errors="coerce").round(2)
    summary["Good CQI (%)"] = pd.to_numeric(summary["Good_CQI"], errors="coerce").round(2)
    summary["Avg Users"] = pd.to_numeric(summary["Avg_Active_User"], errors="coerce").round(1)
    summary["Label"] = summary["Site ID"] + " (" + summary["Site Name"].str[:14] + ")"
    return summary


site_summary = build_site_summary(filtered_df)
below_sla_count = int((site_summary["Availability (%)"] < sla_threshold).sum())

# ---------------------------------------------------------
# 5. MAIN NAVIGATION TABS
# ---------------------------------------------------------
tab_exec, tab_site = st.tabs(["📊 Executive Overview", "📡 Site-Level KPI Monitor"])

# =========================================================
# TAB 1: EXECUTIVE OVERVIEW
# =========================================================
with tab_exec:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🟢 Weighted Availability", f"{weighted_avail:.2f}%", f"{weighted_avail - sla_threshold:+.2f}% vs SLA")
    c2.metric("📶 Weighted Accessibility", f"{weighted_access:.2f}%")
    c3.metric("🔗 Weighted Retainability", f"{weighted_retain:.2f}%")
    c4.metric("📦 Total Payload", f"{total_payload_tb:,.2f} TB")
    c5.metric(f"⚠️ Site < {sla_threshold:.0f}% SLA", f"{below_sla_count} Site", f"dari {len(site_summary)} site", delta_color="inverse")

    st.divider()

    col_left, col_right = st.columns([1.4, 1])

    with col_left:
        st.subheader("📈 Tren Weighted Availability Bulanan")
        monthly_trend = (
            filtered_df.groupby(["Month_Period", "Month_Label"], as_index=False)
            .agg(Num=("Availability Num", "sum"), Denum=("Availability Denum", "sum"))
            .sort_values("Month_Period")
        )
        monthly_trend["Weighted Availability (%)"] = (
            monthly_trend["Num"] / monthly_trend["Denum"].replace(0, nan_val) * 100
        ).round(2)

        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=monthly_trend["Month_Label"],
                y=monthly_trend["Weighted Availability (%)"],
                mode="lines+markers+text",
                text=monthly_trend["Weighted Availability (%)"].apply(lambda v: f"{v:.2f}%" if pd.notna(v) else ""),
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
            height=360,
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
        reg_summary["Weighted Availability (%)"] = (
            reg_summary["Num"] / reg_summary["Denum"].replace(0, nan_val) * 100
        ).round(2)

        fig_tree = px.treemap(
            reg_summary,
            path=["Provinsi", "Kab/Kota"],
            values="Total_Site",
            color="Weighted Availability (%)",
            color_continuous_scale=["#E15759", "#F1CE63", "#59A14F"],
            range_color=[90, 100],
            hover_data={"Total_Site": True, "Weighted Availability (%)": ":.2f"},
        )
        fig_tree.update_layout(height=360, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_tree, use_container_width=True)

    st.divider()
    st.subheader("📋 Rekapitulasi Seluruh Site")
    search_exec = st.text_input("🔍 Cari Site ID / Site ID Opsel / Nama Site:", "", key="search_exec")
    exec_table = site_summary.sort_values("Availability (%)", ascending=True).copy()
    if search_exec:
        q = search_exec.strip().lower()
        exec_table = exec_table[
            exec_table["Site ID"].str.lower().str.contains(q, na=False)
            | exec_table["Site ID Opsel"].str.lower().str.contains(q, na=False)
            | exec_table["Site Name"].str.lower().str.contains(q, na=False)
        ]

    st.dataframe(
        exec_table[
            [
                "Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota",
                "Status", "Satellite/MW Brand", "Availability (%)",
                "Accessibility (%)", "Retainability (%)", "Payload (GB)",
                "DL Thp (Mbps)", "DL PRB (%)", "Good CQI (%)",
            ]
        ],
        use_container_width=True,
        height=420,
        hide_index=True,
        column_config={
            "Availability (%)": st.column_config.ProgressColumn(
                "Availability (%)", format="%.2f%%", min_value=0, max_value=100
            ),
            "DL PRB (%)": st.column_config.ProgressColumn(
                "DL PRB (%)", format="%.2f%%", min_value=0, max_value=100
            ),
        },
    )

# =========================================================
# TAB 2: SITE-LEVEL KPI MONITOR (9-GRID KPI + INDEPENDENT TOP/WORST 10)
# =========================================================
with tab_site:
    min_date_avail = filtered_df["Date_Parsed"].min().date()
    max_date_avail = filtered_df["Date_Parsed"].max().date()

    ctrl1, ctrl2, ctrl3 = st.columns([1.2, 1.8, 1])

    with ctrl1:
        date_range = st.date_input(
            "📅 Filter Tanggal Grafik KPI (Start – End):",
            value=(min_date_avail, max_date_avail),
            min_value=min_date_avail,
            max_value=max_date_avail,
            key="site_date_range",
        )

    with ctrl2:
        site_options = ["ALL SITES (Aggregate Terfilter)"] + sorted(
            (site_summary["Site ID"] + " | " + site_summary["Site ID Opsel"] + " - " + site_summary["Site Name"]).tolist()
        )
        selected_site_label = st.selectbox(
            "🎯 Pilih Site ID:",
            site_options,
            index=0,
            key="site_id_selector",
        )

    with ctrl3:
        date_granularity = st.selectbox(
            "🗓️ Kategori Tanggal Grafik (Axis):",
            ["Day", "Week", "Month", "Year"],
            index=0,
            key="date_granularity_selector",
        )

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = date_range[0], date_range[1]
    elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
        start_d = end_d = date_range[0]
    else:
        start_d = end_d = date_range

    date_filtered_df = filtered_df[
        (filtered_df["Date_Parsed"].dt.date >= start_d)
        & (filtered_df["Date_Parsed"].dt.date <= end_d)
    ].copy()

    if date_filtered_df.empty:
        st.warning("Tidak ada data pada rentang tanggal yang dipilih.")
        st.stop()

    if selected_site_label == "ALL SITES (Aggregate Terfilter)":
        site_df = date_filtered_df.copy()
        chart_suffix = "ALL SITES"
        scope_title = f"Agregat {site_df['Site ID'].nunique()} Site Terfilter ({start_d.strftime('%d %b %Y')} – {end_d.strftime('%d %b %Y')})"
    else:
        chosen_site_id = selected_site_label.split(" | ")[0].strip()
        site_df = date_filtered_df[date_filtered_df["Site ID"] == chosen_site_id].copy()
        chart_suffix = chosen_site_id
        meta_row = site_summary[site_summary["Site ID"] == chosen_site_id].iloc[0]
        scope_title = (
            f"{meta_row['Site ID']} ({meta_row['Site ID Opsel']}) — {meta_row['Site Name']} | "
            f"{meta_row['Kab/Kota']}, {meta_row['Provinsi']} | {meta_row['Satellite/MW Brand']} ({meta_row['Status']})"
        )

    if site_df.empty:
        st.warning("Tidak ada data untuk site tersebut pada rentang tanggal yang dipilih.")
        st.stop()

    st.info(f"**Scope Grafik KPI:** {scope_title}")

    # --- TOP 8 COMPACT KPI SCOREBOARDS ---
    s_avail = (site_df["Availability Num"].sum() / max(site_df["Availability Denum"].sum(), 1)) * 100
    s_rrc = site_df["RRC Setup SR Num"].sum() / max(site_df["RRC Setup SR Denum"].sum(), 1)
    s_erab = site_df["ERAB Setup SR Num"].sum() / max(site_df["ERAB Setup SR Denum"].sum(), 1)
    s_s1 = site_df["S1 Signaling SR Num"].sum() / max(site_df["S1 Signaling SR Denum"].sum(), 1)
    s_access = (s_rrc * s_erab * s_s1) * 100
    s_retain = (site_df["Retainability Num"].sum() / max(site_df["Retainability Denum"].sum(), 1)) * 100
    s_payload_gb = site_df["Traffic/Payload (MB)"].sum() / 1024
    s_dl_thp = site_df["User Throughput DL (Mbps)"].mean()
    s_dl_prb = site_df["DL PRB Utilization (%)"].mean()
    s_cqi = site_df["Good CQI (%)"].mean()
    s_users = site_df["Average Active User"].mean()

    k1, k2, k3, k4, k5, k6, k7, k8 = st.columns(8)
    k1.metric("4G AVAIL", f"{s_avail:.2f}%")
    k2.metric("ACCESS SR", f"{s_access:.2f}%")
    k3.metric("RETAIN SR", f"{s_retain:.2f}%")
    k4.metric("PAYLOAD", f"{s_payload_gb:,.1f} GB")
    k5.metric("DL USER THP", f"{s_dl_thp:.2f} Mbps" if pd.notna(s_dl_thp) else "0.00 Mbps")
    k6.metric("DL PRB UTIL", f"{s_dl_prb:.1f}%" if pd.notna(s_dl_prb) else "0.0%")
    k7.metric("GOOD CQI", f"{s_cqi:.1f}%" if pd.notna(s_cqi) else "0.0%")
    k8.metric("AVG USERS", f"{s_users:.1f}" if pd.notna(s_users) else "0.0")

    st.markdown("")

    # --- AGGREGATE BY DATE CATEGORY (DAY / WEEK / MONTH / YEAR) ---
    if date_granularity == "Day":
        site_df["Time_Sort"] = site_df["Date_Parsed"].dt.floor("D")
        site_df["Time_Label"] = site_df["Date_Parsed"].dt.strftime("%m/%d/%Y")
    elif date_granularity == "Week":
        w_chart_period = site_df["Date_Parsed"].dt.to_period("W")
        site_df["Time_Sort"] = w_chart_period.dt.start_time
        site_df["Time_Label"] = w_chart_period.dt.start_time.dt.strftime("%Y-W%V (%d %b)")
    elif date_granularity == "Month":
        site_df["Time_Sort"] = site_df["Date_Parsed"].dt.to_period("M").dt.to_timestamp()
        site_df["Time_Label"] = site_df["Date_Parsed"].dt.strftime("%b %Y")
    else:
        site_df["Time_Sort"] = site_df["Date_Parsed"].dt.to_period("Y").dt.to_timestamp()
        site_df["Time_Label"] = site_df["Date_Parsed"].dt.strftime("%Y")

    for thp_col in ["Cell Throughput DL (Mbps)", "Cell Throughput UL (Mbps)", "User Throughput DL (Mbps)", "User Throughput UL (Mbps)"]:
        if thp_col not in site_df.columns:
            site_df[thp_col] = nan_val

    ts_df = (
        site_df.groupby(["Time_Sort", "Time_Label"], as_index=False)
        .agg(
            Avail_Num=("Availability Num", "sum"),
            Avail_Den=("Availability Denum", "sum"),
            RRC_Num=("RRC Setup SR Num", "sum"),
            RRC_Den=("RRC Setup SR Denum", "sum"),
            ERAB_Num=("ERAB Setup SR Num", "sum"),
            ERAB_Den=("ERAB Setup SR Denum", "sum"),
            S1_Num=("S1 Signaling SR Num", "sum"),
            S1_Den=("S1 Signaling SR Denum", "sum"),
            Ret_Num=("Retainability Num", "sum"),
            Ret_Den=("Retainability Denum", "sum"),
            Max_Active_User=("Max Active User", "max"),
            Total_Payload_GB=("Traffic/Payload (MB)", lambda x: x.sum() / 1024),
            DL_PRB=("DL PRB Utilization (%)", "mean"),
            Cell_DL_Thp=("Cell Throughput DL (Mbps)", "mean"),
            Cell_UL_Thp=("Cell Throughput UL (Mbps)", "mean"),
            User_DL_Thp=("User Throughput DL (Mbps)", "mean"),
            User_UL_Thp=("User Throughput UL (Mbps)", "mean"),
            UL_PRB=("UL PRB Utilization (%)", "mean"),
        )
        .sort_values("Time_Sort")
    )

    ts_df["Availability (%)"] = pd.to_numeric(
        ts_df["Avail_Num"] / ts_df["Avail_Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(2)

    rrc_t = ts_df["RRC_Num"] / ts_df["RRC_Den"].replace(0, nan_val)
    erab_t = ts_df["ERAB_Num"] / ts_df["ERAB_Den"].replace(0, nan_val)
    s1_t = ts_df["S1_Num"] / ts_df["S1_Den"].replace(0, nan_val)
    ts_df["Accessibility (%)"] = pd.to_numeric(rrc_t * erab_t * s1_t * 100, errors="coerce").round(3)

    ts_df["Retainability (%)"] = pd.to_numeric(
        ts_df["Ret_Num"] / ts_df["Ret_Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(3)

    ts_df["Total Payload (GB)"] = pd.to_numeric(ts_df["Total_Payload_GB"], errors="coerce").round(2)
    ts_df["DL PRB (%)"] = pd.to_numeric(ts_df["DL_PRB"], errors="coerce").round(2)
    ts_df["UL PRB (%)"] = pd.to_numeric(ts_df["UL_PRB"], errors="coerce").round(2)

    if ts_df["Cell_DL_Thp"].notna().any():
        ts_df["DL_Thp_Plot"] = pd.to_numeric(ts_df["Cell_DL_Thp"], errors="coerce").round(2)
        dl_thp_title = f"Avg of Cell DL Thp (Mbps) - {chart_suffix}"
    else:
        ts_df["DL_Thp_Plot"] = pd.to_numeric(ts_df["User_DL_Thp"], errors="coerce").round(2)
        dl_thp_title = f"Avg of User DL Thp (Mbps) - {chart_suffix}"

    if ts_df["Cell_UL_Thp"].notna().any():
        ts_df["UL_Thp_Plot"] = pd.to_numeric(ts_df["Cell_UL_Thp"], errors="coerce").round(2)
        ul_thp_title = f"Avg of Cell UL Thp (Mbps) - {chart_suffix}"
    else:
        ts_df["UL_Thp_Plot"] = pd.to_numeric(ts_df["User_UL_Thp"], errors="coerce").round(2)
        ul_thp_title = f"Avg of User UL Thp (Mbps) - {chart_suffix}"

    def render_kpi_chart(df_plot, y_col, title_text, chart_type="line", baseline=None, y_fmt=".2f"):
        fig = go.Figure()
        if chart_type == "area":
            fig.add_trace(
                go.Scatter(
                    x=df_plot["Time_Label"],
                    y=df_plot[y_col],
                    mode="lines",
                    fill="tozeroy",
                    line=dict(color="#6B8EAE", width=1.8),
                    fillcolor="rgba(107, 142, 174, 0.45)",
                    hovertemplate=f"%{{x}}<br><b>%{{y:{y_fmt}}}</b><extra></extra>",
                )
            )
        else:
            fig.add_trace(
                go.Scatter(
                    x=df_plot["Time_Label"],
                    y=df_plot[y_col],
                    mode="lines+markers" if len(df_plot) <= 35 else "lines",
                    line=dict(color="#3B6998", width=2.2),
                    marker=dict(size=5, color="#3B6998"),
                    connectgaps=False,
                    hovertemplate=f"%{{x}}<br><b>%{{y:{y_fmt}}}</b><extra></extra>",
                )
            )

        if baseline is not None:
            fig.add_hline(
                y=baseline,
                line_color="#E15759",
                line_width=1.5,
                annotation_text=f"Baseline ({baseline:.0f}%)",
                annotation_position="top left",
                annotation_font=dict(size=10, color="#64748B"),
            )

        fig.update_layout(
            title=dict(text=title_text, font=dict(size=13, color="#1E293B"), x=0.5, xanchor="center"),
            height=245,
            margin=dict(l=35, r=15, t=36, b=45),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            xaxis=dict(
                title="",
                tickangle=-90 if len(df_plot) > 15 else (-35 if len(df_plot) > 6 else 0),
                tickfont=dict(size=9, color="#64748B"),
                showgrid=False,
            ),
            yaxis=dict(
                title="",
                tickfont=dict(size=10, color="#64748B"),
                gridcolor="#F1F5F9",
            ),
            showlegend=False,
        )
        with st.container(border=True):
            st.plotly_chart(fig, use_container_width=True)

    # --- 3x3 GRID OF 9 KPI CHARTS ---
    r1c1, r1c2, r1c3 = st.columns(3)
    with r1c1:
        render_kpi_chart(ts_df, "Availability (%)", f"Avg of Availability (%) - {chart_suffix}", "line", baseline=sla_threshold, y_fmt=".2f")
    with r1c2:
        render_kpi_chart(ts_df, "Accessibility (%)", f"Avg of Accessibility (%) - {chart_suffix}", "line", baseline=sla_threshold, y_fmt=".3f")
    with r1c3:
        render_kpi_chart(ts_df, "Retainability (%)", f"Avg of Retainability (%) - {chart_suffix}", "line", baseline=sla_threshold, y_fmt=".3f")

    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        render_kpi_chart(ts_df, "Max_Active_User", f"Max Active User - {chart_suffix}", "area", y_fmt=",.0f")
    with r2c2:
        render_kpi_chart(ts_df, "Total Payload (GB)", f"Total Payload (GB) - {chart_suffix}", "area", y_fmt=",.2f")
    with r2c3:
        render_kpi_chart(ts_df, "DL PRB (%)", f"Avg of DL PRB Utilization (%) - {chart_suffix}", "line", y_fmt=".2f")

    r3c1, r3c2, r3c3 = st.columns(3)
    with r3c1:
        render_kpi_chart(ts_df, "DL_Thp_Plot", dl_thp_title, "line", y_fmt=".2f")
    with r3c2:
        render_kpi_chart(ts_df, "UL_Thp_Plot", ul_thp_title, "line", y_fmt=".2f")
    with r3c3:
        render_kpi_chart(ts_df, "UL PRB (%)", f"Avg of UL PRB Utilization (%) - {chart_suffix}", "line", y_fmt=".2f")

    st.divider()

    # --- INDEPENDENT TOP 10 & WORST 10 SITES RANKING ---
    st.subheader("🏅 Site Performance Ranking (Top 10 & Worst 10)")

    rk_ctrl1, rk_ctrl2, rk_ctrl3 = st.columns([1.2, 1, 1.4])

    rank_metric_options = [
        "Payload (GB)",
        "DL PRB (%)",
        "DL Thp (Mbps)",
        "Avg Users",
        "Good CQI (%)",
        "Availability (%)",
    ]

    with rk_ctrl1:
        shared_rank_metric = st.selectbox(
            "📊 Pilih Metrik Ranking (Top & Worst):",
            rank_metric_options,
            index=0,
            key="shared_rank_metric_selector",
        )

    with rk_ctrl2:
        rank_period_type = st.selectbox(
            "⏱️ Periode Ranking:",
            ["Day", "Week", "Month", "Year"],
            index=2,  # Default: Month
            key="rank_period_type_selector",
        )

    # Build period options dynamically from filtered_df (latest first)
    rank_base_df = filtered_df.copy()
    if rank_period_type == "Day":
        rank_base_df["P_Sort"] = rank_base_df["Date_Parsed"].dt.floor("D")
        rank_base_df["P_Label"] = rank_base_df["Date_Parsed"].dt.strftime("%d %b %Y")
    elif rank_period_type == "Week":
        w_period = rank_base_df["Date_Parsed"].dt.to_period("W")
        rank_base_df["P_Sort"] = w_period.dt.start_time
        rank_base_df["P_Label"] = (
            w_period.dt.start_time.dt.strftime("%Y-W%V (")
            + w_period.dt.start_time.dt.strftime("%d %b")
            + " – "
            + w_period.dt.end_time.dt.strftime("%d %b %Y)")
        )
    elif rank_period_type == "Month":
        rank_base_df["P_Sort"] = rank_base_df["Date_Parsed"].dt.to_period("M").dt.to_timestamp()
        rank_base_df["P_Label"] = rank_base_df["Date_Parsed"].dt.strftime("%b %Y")
    else:  # Year
        rank_base_df["P_Sort"] = rank_base_df["Date_Parsed"].dt.to_period("Y").dt.to_timestamp()
        rank_base_df["P_Label"] = rank_base_df["Date_Parsed"].dt.strftime("%Y")

    period_choices_df = (
        rank_base_df[["P_Sort", "P_Label"]]
        .dropna()
        .drop_duplicates()
        .sort_values("P_Sort", ascending=False)
    )
    period_labels_list = period_choices_df["P_Label"].tolist()

    with rk_ctrl3:
        selected_rank_period = st.selectbox(
            f"📅 Pilih Tanggal ({rank_period_type}):",
            period_labels_list,
            index=0,
            key="selected_rank_period_value",
        )

    rank_period_df = rank_base_df[rank_base_df["P_Label"] == selected_rank_period].copy()
    rank_site_summary = build_site_summary(rank_period_df)

    rank_left, rank_right = st.columns(2)

    with rank_left:
        st.markdown(f"**🏆 Top 10 Sites — {shared_rank_metric} ({selected_rank_period})**")
        top10_sites = rank_site_summary.dropna(subset=[shared_rank_metric]).nlargest(10, shared_rank_metric).copy()
        fig_top10 = px.bar(
            top10_sites,
            x="Label",
            y=shared_rank_metric,
            text=shared_rank_metric,
            color_discrete_sequence=["#4E79A7"],
        )
        fig_top10.update_traces(texttemplate="%{text:,.1f}", textposition="outside")
        fig_top10.update_layout(
            height=340,
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_title="",
            yaxis_title=shared_rank_metric,
            xaxis_tickangle=-35,
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_top10, use_container_width=True)

    with rank_right:
        st.markdown(f"**📉 Worst 10 Sites — {shared_rank_metric} ({selected_rank_period})**")
        worst10_sites = rank_site_summary.dropna(subset=[shared_rank_metric]).nsmallest(10, shared_rank_metric).copy()
        fig_worst10 = px.bar(
            worst10_sites,
            x="Label",
            y=shared_rank_metric,
            text=shared_rank_metric,
            color_discrete_sequence=["#E15759"],
        )
        fig_worst10.update_traces(texttemplate="%{text:,.1f}", textposition="outside")
        fig_worst10.update_layout(
            height=340,
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_title="",
            yaxis_title=shared_rank_metric,
            xaxis_tickangle=-35,
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_worst10, use_container_width=True)

    st.divider()

    # --- BOTTOM DUAL WATCHLIST TABLES (ALIGNED WITH RANKING PERIOD) ---
    w_left, w_right = st.columns(2)
    rank_below_sla = int((rank_site_summary["Availability (%)"] < sla_threshold).sum())
    rank_high_prb = int((rank_site_summary["DL PRB (%)"] >= prb_threshold).sum())

    with w_left:
        h1, h2 = st.columns([3, 1])
        with h1:
            st.markdown(f"**🚨 Worst Availability Sites — {selected_rank_period} (`< {sla_threshold:.1f}% SLA`: {rank_below_sla} Site)**")
        with h2:
            worst_avail_df = rank_site_summary.sort_values("Availability (%)", ascending=True).copy()
            st.download_button(
                "⬇️ CSV",
                data=worst_avail_df.to_csv(index=False).encode("utf-8"),
                file_name=f"worst_availability_{selected_rank_period.replace(' ', '_')}.csv",
                mime="text/csv",
                key="dl_worst_avail",
            )

        st.dataframe(
            worst_avail_df[
                ["Site ID", "Site Name", "Kab/Kota", "Availability (%)", "Payload (GB)", "DL Thp (Mbps)"]
            ].head(20),
            use_container_width=True,
            height=360,
            hide_index=True,
            column_config={
                "Availability (%)": st.column_config.ProgressColumn(
                    "Avail (%)", format="%.2f%%", min_value=0, max_value=100
                ),
            },
        )

    with w_right:
        h3, h4 = st.columns([3, 1])
        with h3:
            st.markdown(f"**🔥 High DL PRB Utilization Sites — {selected_rank_period} (`>= {prb_threshold:.0f}%`: {rank_high_prb} Site)**")
        with h4:
            high_prb_df = rank_site_summary.sort_values("DL PRB (%)", ascending=False).copy()
            st.download_button(
                "⬇️ CSV",
                data=high_prb_df.to_csv(index=False).encode("utf-8"),
                file_name=f"high_prb_{selected_rank_period.replace(' ', '_')}.csv",
                mime="text/csv",
                key="dl_high_prb",
            )

        st.dataframe(
            high_prb_df[
                ["Site ID", "Site Name", "DL PRB (%)", "Avg Users", "DL Thp (Mbps)", "Availability (%)"]
            ].head(20),
            use_container_width=True,
            height=360,
            hide_index=True,
            column_config={
                "DL PRB (%)": st.column_config.ProgressColumn(
                    "DL PRB (%)", format="%.2f%%", min_value=0, max_value=100
                ),
            },
        )
