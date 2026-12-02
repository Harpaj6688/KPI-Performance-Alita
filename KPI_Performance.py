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
    div[data-testid="stMetricLabel"] { font-size: 0.82rem; font-weight: 600; color: #475569; }
    .panel-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

TABLEAU_20 = [
    "#4E79A7", "#A0CBE8", "#F28E2B", "#FFBE7D",
    "#59A14F", "#8CD17D", "#B6992D", "#F1CE63",
    "#499894", "#86BCB6", "#E15759", "#FF9D9A",
]

# ---------------------------------------------------------
# 2. DATA LOADER (CACHED PER FILE)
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
    "Payload DL (MB)", "Payload UL (MB)", "Traffic/Payload (MB)",
    "User Throughput DL (Mbps)", "User Throughput UL (Mbps)",
    "DL PRB Utilization (%)", "UL PRB Utilization (%)",
    "Good CQI (%)", "Average Active User", "Max Active User",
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
    dfs = [load_single_csv(f, os.path.getmtime(f)) for f in files]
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
sla_threshold = st.sidebar.slider("Target SLA Availability (%)", 90.0, 99.5, 95.0, 0.5)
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
# 4. SHARED AGGREGATIONS
# ---------------------------------------------------------
min_dt = filtered_df["Date_Parsed"].min().strftime("%d %b %Y")
max_dt = filtered_df["Date_Parsed"].max().strftime("%d %b %Y")

st.title("📡 BAKTI 4G LTE Network & Site KPI Monitor")
st.caption(
    f"Periode Data: **{min_dt} – {max_dt}** | "
    f"Total Site Aktif: **{filtered_df['Site ID'].nunique()} Site** | "
    f"Penyedia MSS: **PT Alita Praya Mitra**"
)

# Macro weighted metrics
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
total_payload_gb = filtered_df["Traffic/Payload (MB)"].sum() / 1024

# Site-level aggregation
site_summary = (
    filtered_df.groupby(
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
        UL_Thp_Mbps=("User Throughput UL (Mbps)", "mean"),
        DL_PRB_Util=("DL PRB Utilization (%)", "mean"),
        UL_PRB_Util=("UL PRB Utilization (%)", "mean"),
        Good_CQI=("Good CQI (%)", "mean"),
        Avg_Active_User=("Average Active User", "mean"),
        Max_Active_User=("Max Active User", "max"),
    )
)
site_summary["Availability (%)"] = (site_summary["Avail_Num"] / site_summary["Avail_Denum"] * 100).round(2)
site_summary["Accessibility (%)"] = site_summary["Accessibility"].round(2)
site_summary["Retainability (%)"] = site_summary["Retainability"].round(2)
site_summary["Payload (GB)"] = site_summary["Payload_GB"].round(2)
site_summary["DL Thp (Mbps)"] = site_summary["DL_Thp_Mbps"].round(2)
site_summary["DL PRB (%)"] = site_summary["DL_PRB_Util"].round(2)
site_summary["Good CQI (%)"] = site_summary["Good_CQI"].round(2)
site_summary["Avg Users"] = site_summary["Avg_Active_User"].round(1)

below_sla_count = int((site_summary["Availability (%)"] < sla_threshold).sum())
high_prb_count = int((site_summary["DL PRB (%)"] >= prb_threshold).sum())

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
# TAB 2: SITE-LEVEL KPI MONITOR (RAN LIVE MONITOR STYLE)
# =========================================================
with tab_site:
    # --- 1. SITE SELECTOR BAR ---
    site_options = ["ALL SITES (Aggregate Terfilter)"] + sorted(
        (site_summary["Site ID"] + " | " + site_summary["Site ID Opsel"] + " - " + site_summary["Site Name"]).tolist()
    )
    sel_col1, sel_col2 = st.columns([2, 1])
    with sel_col1:
        selected_site_label = st.selectbox(
            "🎯 Pilih Site Level Drill-Down (atau tampilkan agregat seluruh site terfilter):",
            site_options,
            index=0,
        )
    with sel_col2:
        trend_metric = st.selectbox(
            "📊 Pilih Metrik Grafik Tren Harian:",
            [
                "Availability (%)",
                "Accessibility (%)",
                "Retainability (%)",
                "Traffic/Payload (MB)",
                "User Throughput DL (Mbps)",
                "DL PRB Utilization (%)",
                "Good CQI (%)",
                "Average Active User",
            ],
            index=0,
        )

    if selected_site_label == "ALL SITES (Aggregate Terfilter)":
        site_df = filtered_df.copy()
        scope_title = f"Agregat {filtered_df['Site ID'].nunique()} Site Terfilter"
    else:
        chosen_site_id = selected_site_label.split(" | ")[0].strip()
        site_df = filtered_df[filtered_df["Site ID"] == chosen_site_id].copy()
        meta_row = site_summary[site_summary["Site ID"] == chosen_site_id].iloc[0]
        scope_title = (
            f"{meta_row['Site ID']} ({meta_row['Site ID Opsel']}) — {meta_row['Site Name']} | "
            f"{meta_row['Kab/Kota']}, {meta_row['Provinsi']} | {meta_row['Satellite/MW Brand']} ({meta_row['Status']})"
        )

    st.info(f"**Scope Aktif:** {scope_title}")

    # --- 2. TOP 9 COMPACT RAN KPI SCOREBOARD CARDS ---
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

    k1, k2, k3, k4, k5, k6, k7, k8, k9 = st.columns(9)
    k1.metric("4G AVAIL", f"{s_avail:.2f}%")
    k2.metric("ACCESS SR", f"{s_access:.2f}%")
    k3.metric("RETAIN SR", f"{s_retain:.2f}%")
    k4.metric("PAYLOAD", f"{s_payload_gb:,.1f} GB")
    k5.metric("DL USER THP", f"{s_dl_thp:.2f} Mbps")
    k6.metric("DL PRB UTIL", f"{s_dl_prb:.1f}%")
    k7.metric("GOOD CQI", f"{s_cqi:.1f}%")
    k8.metric("AVG USERS", f"{s_users:.1f}")
    k9.metric("SLA ALERT", f"{below_sla_count} Site")

    st.markdown("")

    # --- 3. MIDDLE ROW: DAILY KPI TREND & TRAFFIC/USER DYNAMICS ---
    m_left, m_right = st.columns(2)

    with m_left:
        st.markdown(f"**📈 Daily KPI Trend — {trend_metric}**")
        if trend_metric == "Availability (%)":
            daily_kpi = (
                site_df.groupby("Date_Parsed", as_index=False)
                .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                .sort_values("Date_Parsed")
            )
            daily_kpi["Val"] = (daily_kpi["Num"] / daily_kpi["Den"] * 100).round(2)
        elif trend_metric == "Traffic/Payload (MB)":
            daily_kpi = (
                site_df.groupby("Date_Parsed", as_index=False)[trend_metric]
                .sum()
                .rename(columns={trend_metric: "Val"})
                .sort_values("Date_Parsed")
            )
        else:
            daily_kpi = (
                site_df.groupby("Date_Parsed", as_index=False)[trend_metric]
                .mean()
                .rename(columns={trend_metric: "Val"})
                .sort_values("Date_Parsed")
            )

        fig_daily = px.line(
            daily_kpi,
            x="Date_Parsed",
            y="Val",
            markers=True,
            color_discrete_sequence=["#4E79A7"],
        )
        if trend_metric == "Availability (%)":
            fig_daily.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759")
        fig_daily.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=15, b=10),
            xaxis_title="",
            yaxis_title=trend_metric,
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_daily, use_container_width=True)

    with m_right:
        st.markdown("**📊 Daily Payload (DL vs UL) & Active Users**")
        daily_traf = (
            site_df.groupby("Date_Parsed", as_index=False)
            .agg(
                DL_GB=("Payload DL (MB)", lambda x: x.sum() / 1024),
                UL_GB=("Payload UL (MB)", lambda x: x.sum() / 1024),
                Active_Users=("Average Active User", "mean"),
            )
            .sort_values("Date_Parsed")
        )

        fig_traf = go.Figure()
        fig_traf.add_trace(
            go.Bar(
                x=daily_traf["Date_Parsed"],
                y=daily_traf["DL_GB"],
                name="Payload DL (GB)",
                marker_color="#4E79A7",
            )
        )
        fig_traf.add_trace(
            go.Bar(
                x=daily_traf["Date_Parsed"],
                y=daily_traf["UL_GB"],
                name="Payload UL (GB)",
                marker_color="#A0CBE8",
            )
        )
        fig_traf.add_trace(
            go.Scatter(
                x=daily_traf["Date_Parsed"],
                y=daily_traf["Active_Users"],
                name="Avg Active User",
                yaxis="y2",
                mode="lines",
                line=dict(color="#F28E2B", width=2.5),
            )
        )
        fig_traf.update_layout(
            barmode="stack",
            height=300,
            margin=dict(l=10, r=10, t=15, b=10),
            xaxis_title="",
            yaxis=dict(title="Payload (GB)"),
            yaxis2=dict(title="Avg Users", overlaying="y", side="right", showgrid=False),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_traf, use_container_width=True)

    st.divider()

    # --- 4. TOP SITES RANKING & SATELLITE BRAND DISTRIBUTION ---
    r_left, r_right = st.columns([1.45, 1])

    with r_left:
        top_head1, top_head2 = st.columns([2, 1])
        with top_head1:
            st.markdown("**🏆 Top 15 Sites Ranking**")
        with top_head2:
            rank_by = st.selectbox(
                "Urutkan Top Site berdasarkan:",
                ["Payload (GB)", "DL PRB (%)", "DL Thp (Mbps)", "Avg Users", "Good CQI (%)"],
                label_visibility="collapsed",
            )

        top_sites = site_summary.nlargest(15, rank_by).copy()
        top_sites["Label"] = top_sites["Site ID"] + " (" + top_sites["Site Name"].str[:14] + ")"

        fig_top = px.bar(
            top_sites,
            x="Label",
            y=rank_by,
            text=rank_by,
            color_discrete_sequence=["#4E79A7"],
        )
        fig_top.update_traces(texttemplate="%{text:.1f}", textposition="outside")
        fig_top.update_layout(
            height=330,
            margin=dict(l=10, r=10, t=25, b=10),
            xaxis_title="",
            yaxis_title=rank_by,
            xaxis_tickangle=-35,
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_top, use_container_width=True)

    with r_right:
        st.markdown("**🛰️ Distribusi Payload & Availability per Satellite/MW Brand**")
        sat_summary = (
            filtered_df.groupby("Satellite/MW Brand", as_index=False)
            .agg(
                Total_Site=("Site ID", "nunique"),
                Payload_GB=("Traffic/Payload (MB)", lambda x: x.sum() / 1024),
                Num=("Availability Num", "sum"),
                Den=("Availability Denum", "sum"),
            )
        )
        sat_summary["Availability (%)"] = (sat_summary["Num"] / sat_summary["Den"] * 100).round(2)

        fig_sat = px.treemap(
            sat_summary,
            path=["Satellite/MW Brand"],
            values="Payload_GB",
            color="Availability (%)",
            color_continuous_scale=["#E15759", "#F1CE63", "#59A14F"],
            range_color=[90, 100],
            hover_data={"Total_Site": True, "Payload_GB": ":,.1f", "Availability (%)": ":.2f"},
        )
        fig_sat.update_layout(height=330, margin=dict(l=10, r=10, t=25, b=10))
        st.plotly_chart(fig_sat, use_container_width=True)

    st.divider()

    # --- 5. BOTTOM DUAL WATCHLIST TABLES (WORST AVAILABILITY & HIGH PRB) ---
    w_left, w_right = st.columns(2)

    with w_left:
        h1, h2 = st.columns([3, 1])
        with h1:
            st.markdown(f"**🚨 Worst Availability Sites (`< {sla_threshold:.1f}% SLA`: {below_sla_count} Site)**")
        with h2:
            worst_avail_df = site_summary.sort_values("Availability (%)", ascending=True).copy()
            st.download_button(
                "⬇️ CSV",
                data=worst_avail_df.to_csv(index=False).encode("utf-8"),
                file_name="worst_availability_sites.csv",
                mime="text/csv",
                key="dl_worst_avail",
            )

        st.dataframe(
            worst_avail_df[
                ["Site ID", "Site Name", "Kab/Kota", "Availability (%)", "Payload (GB)", "DL Thp (Mbps)"]
            ].head(20),
            use_container_width=True,
            height=380,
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
            st.markdown(f"**🔥 High DL PRB Utilization Sites (`>= {prb_threshold:.0f}%`: {high_prb_count} Site)**")
        with h4:
            high_prb_df = site_summary.sort_values("DL PRB (%)", ascending=False).copy()
            st.download_button(
                "⬇️ CSV",
                data=high_prb_df.to_csv(index=False).encode("utf-8"),
                file_name="high_prb_sites.csv",
                mime="text/csv",
                key="dl_high_prb",
            )

        st.dataframe(
            high_prb_df[
                ["Site ID", "Site Name", "DL PRB (%)", "Avg Users", "DL Thp (Mbps)", "Availability (%)"]
            ].head(20),
            use_container_width=True,
            height=380,
            hide_index=True,
            column_config={
                "DL PRB (%)": st.column_config.ProgressColumn(
                    "DL PRB (%)", format="%.2f%%", min_value=0, max_value=100
                ),
            },
        )