import base64
import glob
import html
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------
# 1. PAGE CONFIG & SINGLE-VIEW COMPACT STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="BAKTI Komdigi × PT Alita Praya Mitra | SLA & KPI Monitor",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2.75rem;
        padding-bottom: 0.5rem;
        padding-left: 1.1rem;
        padding-right: 1.1rem;
        max-width: 100%;
    }
    div[data-testid="stTabs"] button[role="tab"] {
        padding-top: 6px;
        padding-bottom: 6px;
        font-weight: 600;
        font-size: 0.86rem;
    }
    div[data-testid="stMetric"],
    div[data-testid="metric-container"] {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        padding: 8px 11px;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetricValue"] { font-size: 1.26rem; line-height: 1.15; }
    div[data-testid="stMetricLabel"] { font-size: 0.73rem; font-weight: 700; color: #475569; }
    div[data-testid="stMetricDelta"] { font-size: 0.69rem; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.38rem; }

    /* Capture-Ready Official Collaboration Header Banner */
    .collab-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: linear-gradient(90deg, #FFFFFF 0%, #F8FAFC 50%, #FFFFFF 100%);
        border: 1px solid #CBD5E1;
        border-left: 5px solid #F37021;
        border-right: 5px solid #1B3281;
        border-radius: 10px;
        padding: 10px 20px;
        margin-top: 2px;
        margin-bottom: 4px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .collab-logo-box {
        display: flex;
        align-items: center;
        min-width: 175px;
    }
    .collab-logo-box.right {
        justify-content: flex-end;
    }
    .collab-center {
        text-align: center;
        flex: 1;
        padding: 0 14px;
    }
    .collab-title {
        font-size: 1.38rem;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: 0.4px;
        line-height: 1.15;
        margin: 0;
    }
    .collab-subtitle {
        font-size: 0.82rem;
        font-weight: 600;
        color: #1B3281;
        margin-top: 3px;
    }
    .collab-meta {
        font-size: 0.75rem;
        color: #475569;
        margin-top: 3px;
    }

    /* Compact High-Density HTML Tables for 1-View SLA Monitoring */
    .sla-tbl-wrap {
        width: 100%;
        overflow-y: auto;
        overflow-x: hidden;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        background: #FFFFFF;
    }
    .sla-tbl {
        width: 100%;
        border-collapse: collapse;
        font-size: 11px;
        line-height: 1.25;
        color: #1E293B;
        table-layout: fixed;
    }
    .sla-tbl thead th {
        position: sticky;
        top: 0;
        background-color: #F1F5F9;
        color: #334155;
        font-weight: 700;
        text-align: left;
        padding: 4px 6px;
        border-bottom: 1px solid #CBD5E1;
        z-index: 2;
        white-space: nowrap;
    }
    .sla-tbl tbody td {
        padding: 3.5px 6px;
        border-bottom: 1px solid #F1F5F9;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .sla-tbl tbody tr:hover {
        background-color: #F8FAFC;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# 2. OFFICIAL BRAND LOGOS & FULL-HEIGHT REPORT CAPTURE
# ---------------------------------------------------------
def get_alita_logo_html() -> str:
    for path in ["alita2.png", "logo_alita.png", "assets/alita2.png", "assets/logo_alita.png"]:
        if os.path.exists(path):
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            return f"<img src='data:image/png;base64,{b64}' style='height:44px;object-fit:contain;' alt='PT Alita Praya Mitra'/>"

    return """
    <div style="display:flex;flex-direction:column;align-items:flex-start;">
        <svg width="132" height="40" viewBox="0 0 264 80" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 26H46C55.9 26 62 31.8 62 41.5V76H24C12.5 76 6 70.2 6 60.5C6 51.2 12.8 45.8 24.5 45.8H48V42C48 37.8 45.2 35.8 40 35.8H12V26ZM48 54.5H26.5C21.2 54.5 18.8 56.6 18.8 60.4C18.8 64.2 21.4 66.2 26.8 66.2H48V54.5Z" fill="#58595B"/>
            <rect x="75" y="4" width="14" height="72" fill="#58595B"/>
            <polygon points="103,4 119,4 119,20" fill="#F37021"/>
            <polygon points="105,36 119,23 119,76 105,76" fill="#58595B"/>
            <path d="M142 11H156V26H172V36H156V59.5C156 64.2 158.4 66 163.5 66H172V76H160.5C148.2 76 142 70.4 142 58.8V36H131V26H142V11Z" fill="#58595B"/>
            <path d="M188 26H222C231.9 26 238 31.8 238 41.5V76H200C188.5 76 182 70.2 182 60.5C182 51.2 188.8 45.8 200.5 45.8H224V42C224 37.8 221.2 35.8 216 35.8H188V26ZM224 54.5H202.5C197.2 54.5 194.8 56.6 194.8 60.4C194.8 64.2 197.4 66.2 202.8 66.2H224V54.5Z" fill="#58595B"/>
        </svg>
    </div>
    """


def get_bakti_logo_html() -> str:
    for path in ["logo_bakti.png", "bakti_komdigi.png", "assets/logo_bakti.png"]:
        if os.path.exists(path):
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            return f"<img src='data:image/png;base64,{b64}' style='height:48px;object-fit:contain;' alt='BAKTI Komdigi'/>"

    return """
    <div style="display:flex;align-items:center;">
        <svg width="138" height="48" viewBox="0 0 276 96" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M98 28A14 14 0 0 1 112 14" stroke="#1B3281" stroke-width="4.2" fill="none"/>
            <path d="M76 28A22 22 0 0 1 120 28" stroke="#C82027" stroke-width="4.2" fill="none"/>
            <path d="M98 6A28 28 0 0 1 126 28" stroke="#1B3281" stroke-width="4.2" fill="none"/>
            <path d="M18 28H46C55.5 28 61 32.5 61 39.5C61 44.2 58.2 47.4 53.5 48.8C59.2 50.2 62.5 54 62.5 59.5C62.5 67.2 56.2 72 46.2 72H18V28ZM31 45H43.5C47.5 45 49.8 43.3 49.8 40.3C49.8 37.3 47.5 35.8 43.5 35.8H31V45ZM31 63.8H44.5C48.8 63.8 51.2 62 51.2 58.8C51.2 55.6 48.6 53.8 44.2 53.8H31V63.8Z" fill="#1B3281"/>
            <polygon points="98,27 123,72 110,72 98,49 86,72 73,72" fill="#C82027"/>
            <polygon points="134,28 147,28 147,47 167,28 182,28 160,48 184,72 168,72 147,51 147,72 134,72" fill="#1B3281"/>
            <polygon points="184,28 228,28 228,37.5 212.5,37.5 212.5,72 199.5,72 199.5,37.5 184,37.5" fill="#1B3281"/>
            <rect x="238" y="28" width="13" height="44" fill="#1B3281"/>
            <text x="135" y="92" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="22.5" font-weight="500" letter-spacing="5.5" fill="#1B3281">KOMDIGI</text>
        </svg>
    </div>
    """


def render_collab_banner(title_text: str, meta_html: str) -> str:
    alita_logo_html = get_alita_logo_html()
    bakti_logo_html = get_bakti_logo_html()
    return f"""
    <div class="collab-banner">
        <div class="collab-logo-box">{alita_logo_html}</div>
        <div class="collab-center">
            <div class="collab-title">{html.escape(title_text)}</div>
            <div class="collab-subtitle">Kemitraan Operasional PT Alita Praya Mitra &amp; BAKTI Komdigi RI</div>
            <div class="collab-meta">{meta_html}</div>
        </div>
        <div class="collab-logo-box right">{bakti_logo_html}</div>
    </div>
    """


def render_capture_button(
    filename_prefix: str,
    filename_tag: str,
    start_id: str,
    end_id: str,
):
    safe_prefix = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in filename_prefix)
    safe_tag = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in filename_tag)
    components.html(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            body {{
                margin: 0;
                padding: 0;
                display: flex;
                align-items: flex-end;
                justify-content: flex-end;
                height: 62px;
                background: transparent;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            }}
            #cap-btn {{
                background: linear-gradient(135deg, #1B3281 0%, #2B4C9B 100%);
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                padding: 9px 14px;
                font-size: 12.5px;
                font-weight: 700;
                cursor: pointer;
                display: inline-flex;
                align-items: center;
                gap: 6px;
                box-shadow: 0 2px 5px rgba(27, 50, 129, 0.25);
                transition: all 0.15s ease;
                white-space: nowrap;
            }}
            #cap-btn:hover {{
                background: linear-gradient(135deg, #142663 0%, #1B3281 100%);
                transform: translateY(-1px);
            }}
            #cap-btn:disabled {{
                opacity: 0.7;
                cursor: wait;
            }}
        </style>
        </head>
        <body>
            <button id="cap-btn" onclick="captureReport()">📸 Capture Report</button>
            <script>
            // Ensure WebGL map canvas keeps its drawing buffer for crisp PNG export
            (function() {{
                try {{
                    const pWin = window.parent;
                    if (!pWin.__webglBufferPatched && pWin.HTMLCanvasElement) {{
                        const origGetContext = pWin.HTMLCanvasElement.prototype.getContext;
                        pWin.HTMLCanvasElement.prototype.getContext = function(type, attrs) {{
                            if (type === 'webgl' || type === 'webgl2' || type === 'experimental-webgl') {{
                                attrs = Object.assign({{}}, attrs || {{}}, {{ preserveDrawingBuffer: true }});
                            }}
                            return origGetContext.call(this, type, attrs);
                        }};
                        pWin.__webglBufferPatched = true;
                    }}
                }} catch (e) {{}}
            }})();

            function loadHtml2Canvas(pDoc) {{
                return new Promise((resolve, reject) => {{
                    if (window.parent.html2canvas) {{
                        resolve(window.parent.html2canvas);
                        return;
                    }}
                    const script = pDoc.createElement('script');
                    script.src = 'https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js';
                    script.onload = () => resolve(window.parent.html2canvas);
                    script.onerror = reject;
                    pDoc.head.appendChild(script);
                }});
            }}

            async function captureReport() {{
                const btn = document.getElementById('cap-btn');
                const origText = btn.innerHTML;
                btn.disabled = true;
                btn.innerHTML = '⏳ Rendering...';

                try {{
                    const pDoc = window.parent.document;
                    const h2c = await loadHtml2Canvas(pDoc);

                    const startEl = pDoc.getElementById('{start_id}');
                    const endEl = pDoc.getElementById('{end_id}');

                    if (!startEl || !endEl) {{
                        alert('Area report belum siap, silakan coba lagi.');
                        return;
                    }}

                    const mainContainer =
                        pDoc.querySelector('[data-testid="stMainBlockContainer"]') ||
                        pDoc.querySelector('.block-container') ||
                        pDoc.body;

                    const cRect = mainContainer.getBoundingClientRect();
                    const sRect = startEl.getBoundingClientRect();
                    const eRect = endEl.getBoundingClientRect();

                    const relX = Math.max(0, sRect.left - cRect.left - 6);
                    const relY = Math.max(0, sRect.top - cRect.top - 4);
                    const cropW = Math.min(mainContainer.scrollWidth - relX, sRect.width + 12);
                    const cropH = Math.max(200, (eRect.bottom - sRect.top) + 12);

                    const canvas = await h2c(mainContainer, {{
                        scale: 2,
                        useCORS: true,
                        allowTaint: true,
                        backgroundColor: '#FFFFFF',
                        x: relX,
                        y: relY,
                        width: cropW,
                        height: cropH,
                        scrollX: 0,
                        scrollY: 0,
                        windowWidth: pDoc.documentElement.scrollWidth,
                        windowHeight: mainContainer.scrollHeight + 400,
                        onclone: function(clonedDoc) {{
                            const selectors = [
                                'html', 'body', '#root',
                                '[data-testid="stApp"]',
                                '[data-testid="stAppViewContainer"]',
                                'section[data-testid="stMain"]',
                                '[data-testid="stMainBlockContainer"]',
                                '.main', '.block-container'
                            ];
                            selectors.forEach(sel => {{
                                clonedDoc.querySelectorAll(sel).forEach(el => {{
                                    el.style.overflow = 'visible';
                                    el.style.height = 'auto';
                                    el.style.maxHeight = 'none';
                                }});
                            }});
                        }}
                    }});

                    const link = pDoc.createElement('a');
                    link.download = '{safe_prefix}_{safe_tag}.png';
                    link.href = canvas.toDataURL('image/png');
                    link.click();
                }} catch (err) {{
                    console.error(err);
                    alert('Gagal melakukan capture otomatis: ' + err.message);
                }} finally {{
                    btn.disabled = false;
                    btn.innerHTML = origText;
                }}
            }}
            </script>
        </body>
        </html>
        """,
        height=64,
    )


# ---------------------------------------------------------
# 3. KALIMANTAN GEO COORDINATES & SHORT LABELS
# ---------------------------------------------------------
PROV_COORDS = {
    "KALIMANTAN BARAT": (-0.2787, 111.4753),
    "KALIMANTAN TENGAH": (-1.6815, 113.3824),
    "KALIMANTAN TIMUR": (0.5387, 116.4194),
    "KALIMANTAN UTARA": (3.0731, 116.0414),
}

PROV_SHORT = {
    "KALIMANTAN BARAT": "KALBAR",
    "KALIMANTAN TENGAH": "KALTENG",
    "KALIMANTAN TIMUR": "KALTIM",
    "KALIMANTAN UTARA": "KALTARA",
}

KAB_COORDS = {
    "SAMBAS": (1.3625, 109.2832),
    "BENGKAYANG": (0.8221, 109.4777),
    "LANDAK": (0.4237, 109.7592),
    "MEMPAWAH": (0.2500, 109.1667),
    "SANGGAU": (0.1194, 110.5889),
    "KETAPANG": (-1.8500, 110.5000),
    "SINTANG": (0.0681, 111.4981),
    "KAPUAS HULU": (0.8167, 112.9333),
    "SEKADAU": (0.0349, 110.9507),
    "MELAWI": (-0.3361, 111.6981),
    "KAYONG UTARA": (-1.1333, 110.1000),
    "KUBU RAYA": (-0.2500, 109.4000),
    "KOTA PONTIANAK": (-0.0263, 109.3425),
    "KOTA SINGKAWANG": (0.9092, 108.9847),
    "KOTAWARINGIN BARAT": (-2.4000, 111.7333),
    "KOTAWARINGIN TIMUR": (-2.0833, 112.7500),
    "KAPUAS": (-1.8000, 114.3833),
    "BARITO SELATAN": (-1.8667, 114.7333),
    "BARITO UTARA": (-0.9833, 115.1000),
    "SUKAMARA": (-2.6250, 111.2361),
    "LAMANDAU": (-1.8383, 111.2869),
    "SERUYAN": (-2.3333, 112.2500),
    "KATINGAN": (-1.8333, 113.4000),
    "PULANG PISAU": (-3.1167, 114.0000),
    "GUNUNG MAS": (-1.0500, 113.5000),
    "BARITO TIMUR": (-1.9333, 115.1000),
    "MURUNG RAYA": (-0.1500, 114.2667),
    "KOTA PALANGKA RAYA": (-2.2136, 113.9108),
    "PASER": (-1.8667, 116.0333),
    "KUTAI BARAT": (-0.2333, 115.6667),
    "KUTAI KARTANEGARA": (-0.4402, 116.9814),
    "KUTAI TIMUR": (0.8500, 117.5000),
    "BERAU": (2.0000, 117.3000),
    "PENAJAM PASER UTARA": (-1.2500, 116.6667),
    "MAHAKAM ULU": (0.7500, 115.1500),
    "KOTA BALIKPAPAN": (-1.2379, 116.8529),
    "KOTA SAMARINDA": (-0.5022, 117.1536),
    "KOTA BONTANG": (0.1333, 117.5000),
    "MALINAU": (3.5833, 116.6333),
    "BULUNGAN": (2.9000, 117.1667),
    "TANA TIDUNG": (3.5500, 116.9000),
    "NUNUKAN": (4.1333, 117.6500),
    "KOTA TARAKAN": (3.3274, 117.5785),
}

PROV_COLORS = {
    "KALIMANTAN BARAT": "#59A14F",
    "KALIMANTAN TENGAH": "#F28E2B",
    "KALIMANTAN TIMUR": "#4E79A7",
    "KALIMANTAN UTARA": "#E15759",
}


def resolve_kab_coord(kab_name: str, prov_name: str):
    if not isinstance(kab_name, str):
        return PROV_COORDS.get(prov_name, (0.0, 114.0))
    clean = kab_name.upper().replace("KABUPATEN ", "").replace("KAB. ", "").strip()
    if clean in KAB_COORDS:
        return KAB_COORDS[clean]
    for k, v in KAB_COORDS.items():
        if k in clean or clean in k:
            return v
    return PROV_COORDS.get(prov_name, (0.0, 114.0))


def build_sun_sat_week_cols(dt_series: pd.Series):
    """Sunday - Saturday weekly period builder."""
    w_per = dt_series.dt.to_period("W-SAT")
    w_start = w_per.dt.start_time  # Sunday
    w_end = w_per.dt.end_time      # Saturday
    w_code = (w_start + pd.Timedelta(days=1)).dt.strftime("W%V")
    w_year = (w_start + pd.Timedelta(days=1)).dt.strftime("%G")
    w_label = (
        w_year
        + "-"
        + w_code
        + " ("
        + w_start.dt.strftime("%d %b")
        + "–"
        + w_end.dt.strftime("%d %b)")
    )
    return w_per, w_start, w_code, w_label


# ---------------------------------------------------------
# 4. DATA LOADER (CACHED PER FILE)
# ---------------------------------------------------------
DATA_FOLDER = "Data_KPI"
CACHE_VERSION = "v18"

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
    "Average CQI", "Avg CQI", "CQI", "Good CQI (%)",
    "Average Active User", "Max Active User",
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

    w_per, _, w_code, w_label = build_sun_sat_week_cols(df["Date_Parsed"])
    df["Week_Period"] = w_per
    df["Week_Short"] = w_code
    df["Week_Label"] = w_label

    text_cols = {
        "Local Date", "Site ID", "Site ID Opsel", "Site Name",
        "Transmission Type", "Satellite/MW Brand", "Provinsi", "Kab/Kota",
        "Status", "Status Kahar", "Date_Parsed", "Year",
        "Month_Period", "Month_Label", "Week_Period", "Week_Short", "Week_Label",
    }
    for col in df.columns:
        if col not in text_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Separate true Average CQI from Good CQI (%) so fallback works cleanly
    avg_cqi_col = next(
        (c for c in ["Average CQI", "Avg CQI", "CQI"] if c in df.columns and df[c].notna().any()),
        None,
    )
    df["Raw_Avg_CQI"] = df[avg_cqi_col] if avg_cqi_col else float("nan")
    if "Good CQI (%)" not in df.columns:
        df["Good CQI (%)"] = float("nan")

    return df


def load_all_data(data_folder: str = DATA_FOLDER) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(data_folder, "*.csv")))
    if not files:
        return pd.DataFrame()
    dfs = [load_single_csv(f, os.path.getmtime(f), CACHE_VERSION) for f in files]
    return pd.concat(dfs, ignore_index=True)


# ---------------------------------------------------------
# 5. LOAD DATA & GLOBAL SIDEBAR FILTERS
# ---------------------------------------------------------
with st.spinner("Memuat dataset KPI harian..."):
    raw_df = load_all_data(DATA_FOLDER)

if raw_df.empty:
    st.error(f"Folder `{DATA_FOLDER}/` kosong atau belum terbaca.")
    st.stop()

HAS_TRUE_AVG_CQI = bool(raw_df["Raw_Avg_CQI"].notna().any())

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
# 6. SHARED HELPER FUNCTIONS
# ---------------------------------------------------------
nan_val = float("nan")


def build_site_summary(df_source: pd.DataFrame) -> pd.DataFrame:
    summary = (
        df_source.groupby(
            ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"],
            as_index=False,
        )
        .agg(
            Avail_Num=("Availability Num", "sum"),
            Avail_Denum=("Availability Denum", "sum"),
            RRC_Num=("RRC Setup SR Num", "sum"),
            RRC_Den=("RRC Setup SR Denum", "sum"),
            ERAB_Num=("ERAB Setup SR Num", "sum"),
            ERAB_Den=("ERAB Setup SR Denum", "sum"),
            S1_Num=("S1 Signaling SR Num", "sum"),
            S1_Den=("S1 Signaling SR Denum", "sum"),
            Ret_Num=("Retainability Num", "sum"),
            Ret_Den=("Retainability Denum", "sum"),
            Access_Mean=("Accessibility (%)", "mean"),
            Retain_Mean=("Retainability (%)", "mean"),
            Payload_GB=("Traffic/Payload (MB)", lambda x: x.sum() / 1024),
            DL_Thp_Mbps=("User Throughput DL (Mbps)", "mean"),
            DL_PRB_Util=("DL PRB Utilization (%)", "mean"),
            Avg_CQI=("Raw_Avg_CQI", "mean"),
            Good_CQI=("Good CQI (%)", "mean"),
            Max_Active_User=("Max Active User", "max"),
            Down_Days=("Availability (%)", lambda x: int((x == 0).sum())),
        )
    )

    summary["Availability (%)"] = pd.to_numeric(
        summary["Avail_Num"] / summary["Avail_Denum"].replace(0, nan_val) * 100, errors="coerce"
    ).round(2)

    w_acc = (
        (summary["RRC_Num"] / summary["RRC_Den"].replace(0, nan_val))
        * (summary["ERAB_Num"] / summary["ERAB_Den"].replace(0, nan_val))
        * (summary["S1_Num"] / summary["S1_Den"].replace(0, nan_val))
        * 100
    )
    summary["Accessibility (%)"] = pd.to_numeric(w_acc.fillna(summary["Access_Mean"]), errors="coerce").round(2)

    w_ret = summary["Ret_Num"] / summary["Ret_Den"].replace(0, nan_val) * 100
    summary["Retainability (%)"] = pd.to_numeric(w_ret.fillna(summary["Retain_Mean"]), errors="coerce").round(2)

    summary["Payload (GB)"] = pd.to_numeric(summary["Payload_GB"], errors="coerce").round(2)
    summary["DL Thp (Mbps)"] = pd.to_numeric(summary["DL_Thp_Mbps"], errors="coerce").round(2)
    summary["DL PRB (%)"] = pd.to_numeric(summary["DL_PRB_Util"], errors="coerce").round(2)
    summary["Avg CQI"] = pd.to_numeric(summary["Avg_CQI"], errors="coerce").round(2)
    summary["Good CQI (%)"] = pd.to_numeric(summary["Good_CQI"], errors="coerce").round(2)
    summary["Max Active User"] = pd.to_numeric(summary["Max_Active_User"], errors="coerce").round(0)
    summary["Prov"] = summary["Provinsi"].map(lambda p: PROV_SHORT.get(p, p))
    summary["Label"] = summary["Site ID"] + " (" + summary["Site Name"].str[:14] + ")"
    return summary


def format_period_delta(curr_val: int, prev_val: int, prev_label: str):
    diff = curr_val - prev_val
    if diff == 0:
        return f"0 vs {prev_label} ({prev_val} site)", "off"
    return f"{diff:+d} vs {prev_label} ({prev_val} site)", "inverse"


def render_worst_avail_html(df_rows: pd.DataFrame, height_px: int = 445) -> str:
    if df_rows.empty:
        return (
            f"<div class='sla-tbl-wrap' style='height:{height_px}px;display:flex;align-items:center;"
            f"justify-content:center;color:#64748B;font-size:11px;'>Tidak ada site di bawah threshold SLA</div>"
        )
    rows_html = []
    for _, r in df_rows.iterrows():
        prov = html.escape(str(r["Prov"]))
        sid = html.escape(str(r["Site ID"]))
        sname = html.escape(str(r["Site Name"]))
        av = float(r["Availability (%)"]) if pd.notna(r["Availability (%)"]) else 0.0
        av_clamped = min(max(av, 0.0), 100.0)
        fill_w = round(44.0 * (av_clamped / 100.0), 1)
        bar_color = "#E15759" if av < 80.0 else "#4E79A7"
        fill_svg = (
            f"<rect x='0' y='0' width='{fill_w}' height='6' rx='3' fill='{bar_color}'/>"
            if fill_w > 0
            else ""
        )
        bar_svg = (
            f"<svg width='44' height='6' viewBox='0 0 44 6' style='vertical-align:middle;margin-right:6px;'>"
            f"<rect x='0' y='0' width='44' height='6' rx='3' fill='#E2E8F0'/>"
            f"{fill_svg}</svg>"
        )
        rows_html.append(
            f"<tr>"
            f"<td style='width:15%;font-weight:600;color:#475569;'>{prov}</td>"
            f"<td style='width:20%;font-family:monospace;'>{sid}</td>"
            f"<td style='width:37%;' title='{sname}'>{sname}</td>"
            f"<td style='width:28%;text-align:right;'>"
            f"{bar_svg}<b>{av:.2f}%</b>"
            f"</td>"
            f"</tr>"
        )
    return (
        f"<div class='sla-tbl-wrap' style='height:{height_px}px;'>"
        f"<table class='sla-tbl'>"
        f"<thead><tr>"
        f"<th style='width:15%;'>Prov</th>"
        f"<th style='width:20%;'>Site ID</th>"
        f"<th style='width:37%;'>Site Name</th>"
        f"<th style='width:28%;text-align:right;'>Avail (%)</th>"
        f"</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody>"
        f"</table></div>"
    )


def render_history_down_html(df_rows: pd.DataFrame, height_px: int = 212) -> str:
    if df_rows.empty:
        return (
            f"<div class='sla-tbl-wrap' style='height:{height_px}px;display:flex;align-items:center;"
            f"justify-content:center;color:#64748B;font-size:11px;'>Tidak ada site mengalami down pada periode ini</div>"
        )
    rows_html = []
    for _, r in df_rows.iterrows():
        prov = html.escape(str(r["Prov"]))
        sid = html.escape(str(r["Site ID"]))
        sname = html.escape(str(r["Site Name"]))
        dd = int(r["Down_Days"])
        av = float(r["Availability (%)"]) if pd.notna(r["Availability (%)"]) else 0.0
        rows_html.append(
            f"<tr>"
            f"<td style='width:15%;font-weight:600;color:#475569;'>{prov}</td>"
            f"<td style='width:20%;font-family:monospace;'>{sid}</td>"
            f"<td style='width:35%;' title='{sname}'>{sname}</td>"
            f"<td style='width:15%;text-align:right;color:#E15759;font-weight:700;'>{dd} hr</td>"
            f"<td style='width:15%;text-align:right;'>{av:.1f}%</td>"
            f"</tr>"
        )
    return (
        f"<div class='sla-tbl-wrap' style='height:{height_px}px;'>"
        f"<table class='sla-tbl'>"
        f"<thead><tr>"
        f"<th style='width:15%;'>Prov</th>"
        f"<th style='width:20%;'>Site ID</th>"
        f"<th style='width:35%;'>Site Name</th>"
        f"<th style='width:15%;text-align:right;'>Down</th>"
        f"<th style='width:15%;text-align:right;'>Avail</th>"
        f"</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody>"
        f"</table></div>"
    )


site_meta_df = (
    filtered_df[
        ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"]
    ]
    .drop_duplicates(subset=["Site ID"])
    .copy()
)

# ---------------------------------------------------------
# 7. MAIN NAVIGATION TABS (2 STREAMLINED TABS)
# ---------------------------------------------------------
tab_prov, tab_site = st.tabs(
    ["🗺️ Dashboard Provinsi & SLA", "📡 Site-Level KPI Monitor"]
)

# =========================================================
# TAB 1: DASHBOARD PROVINSI & SLA (FILTER ABOVE HEADER FOR CLEAN CAPTURE)
# =========================================================
with tab_prov:
    avail_months_sorted = (
        filtered_df[["Month_Period", "Month_Label"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Month_Period", ascending=False)
    )
    month_list_desc = avail_months_sorted["Month_Label"].tolist()

    avail_weeks_sorted = (
        filtered_df[["Week_Period", "Week_Label", "Week_Short"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Week_Period", ascending=False)
    )
    week_list_desc = avail_weeks_sorted["Week_Label"].tolist()

    min_d_prov = filtered_df["Date_Parsed"].min().date()
    max_d_prov = filtered_df["Date_Parsed"].max().date()

    # TOP ROW (ABOVE HEADER): Compact Filter Controls + 1-Click Full-Height Capture Button
    with st.container(border=True):
        f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns([0.80, 1.45, 1.10, 0.85, 0.72])
        with f_col1:
            period_mode = st.radio(
                "⏱️ Mode Periode:",
                ["Monthly", "Weekly"],
                horizontal=True,
                key="prov_period_mode",
            )

        if period_mode == "Monthly":
            with f_col2:
                focus_month = st.selectbox(
                    "📅 Bulan Fokus:",
                    month_list_desc,
                    index=0,
                    key="prov_focus_month",
                )
            focus_df = filtered_df[filtered_df["Month_Label"] == focus_month].copy()
            focus_badge_label = focus_month
            file_tag = focus_month.replace(" ", "_")

            curr_idx = month_list_desc.index(focus_month)
            prev_month_label = month_list_desc[curr_idx + 1] if curr_idx + 1 < len(month_list_desc) else None
            if prev_month_label:
                prev_df = filtered_df[filtered_df["Month_Label"] == prev_month_label].copy()
                prev_compare_label = prev_month_label
            else:
                prev_df = pd.DataFrame()
                prev_compare_label = None
        else:
            with f_col2:
                selected_weeks = st.multiselect(
                    "📅 Pilih Week (Min–Sab, Multi-Select):",
                    week_list_desc,
                    default=[week_list_desc[0]] if week_list_desc else [],
                    key="prov_focus_weeks",
                )
            if not selected_weeks:
                st.info("Pilih minimal 1 minggu pada dropdown **Pilih Week (Min–Sab, Multi-Select)** di atas.")
                st.stop()

            focus_df = filtered_df[filtered_df["Week_Label"].isin(selected_weeks)].copy()
            selected_week_periods = sorted(
                avail_weeks_sorted[avail_weeks_sorted["Week_Label"].isin(selected_weeks)]["Week_Period"].tolist()
            )
            short_names = [
                str((wp.start_time + pd.Timedelta(days=1)).strftime("W%V")) for wp in selected_week_periods
            ]
            if len(short_names) == 1:
                focus_badge_label = selected_weeks[0]
            elif len(short_names) <= 3:
                focus_badge_label = ", ".join(short_names)
            else:
                focus_badge_label = f"{len(short_names)} Weeks ({short_names[0]}..{short_names[-1]})"
            file_tag = "_".join(short_names)

            all_weeks_asc = avail_weeks_sorted.sort_values("Week_Period", ascending=True)["Week_Period"].tolist()
            earliest_wp = selected_week_periods[0]
            n_sel = len(selected_week_periods)
            if earliest_wp in all_weeks_asc:
                e_idx = all_weeks_asc.index(earliest_wp)
                prev_wps = all_weeks_asc[max(0, e_idx - n_sel):e_idx]
            else:
                prev_wps = []

            if prev_wps:
                prev_df = filtered_df[filtered_df["Week_Period"].isin(prev_wps)].copy()
                prev_shorts = [
                    str((wp.start_time + pd.Timedelta(days=1)).strftime("W%V")) for wp in prev_wps
                ]
                prev_compare_label = prev_shorts[0] if len(prev_shorts) == 1 else f"{len(prev_shorts)} wk prev"
            else:
                prev_df = pd.DataFrame()
                prev_compare_label = None

        with f_col3:
            trend_date_range = st.date_input(
                "📈 Rentang Tren (Bar & Line):",
                value=(min_d_prov, max_d_prov),
                min_value=min_d_prov,
                max_value=max_d_prov,
                key="prov_trend_dates",
            )
        with f_col4:
            map_granularity = st.radio(
                "🗺️ Level Map:",
                ["Provinsi", "Kab/Kota"],
                horizontal=True,
                key="prov_map_level",
            )
        with f_col5:
            render_capture_button("SLA_KPI_Report", file_tag, "report-capture-start", "report-capture-end")

    # Resolve shared date range for Bar Chart & Bottom Line Charts
    if isinstance(trend_date_range, (tuple, list)) and len(trend_date_range) == 2:
        t_start, t_end = trend_date_range[0], trend_date_range[1]
    elif isinstance(trend_date_range, (tuple, list)) and len(trend_date_range) == 1:
        t_start = t_end = trend_date_range[0]
    else:
        t_start = t_end = trend_date_range

    daily_scope_df = filtered_df[
        (filtered_df["Date_Parsed"].dt.date >= t_start)
        & (filtered_df["Date_Parsed"].dt.date <= t_end)
    ].copy()

    # CAPTURE START ANCHOR (TAB 1)
    st.markdown('<div id="report-capture-start"></div>', unsafe_allow_html=True)

    # OFFICIAL COLLABORATION HEADER BANNER (ALITA × BAKTI KOMDIGI)
    active_sites_focus = focus_df["Site ID"].nunique()
    prov_meta_html = (
        f"Periode Laporan: <b>{html.escape(focus_badge_label)}</b> &nbsp;|&nbsp; "
        f"Total Site Aktif: <b>{active_sites_focus} Site</b>"
    )
    st.markdown(
        render_collab_banner("DASHBOARD MONITORING SLA & KPI NETWORK — PAKET 6", prov_meta_html),
        unsafe_allow_html=True,
    )

    focus_site_sum = build_site_summary(focus_df)

    sitedown_curr = int((focus_site_sum["Availability (%)"] == 0).sum())
    avail_breach_curr = int((focus_site_sum["Availability (%)"] < sla_threshold).sum())
    access_breach_curr = int((focus_site_sum["Accessibility (%)"] < sla_threshold).sum())
    retain_breach_curr = int((focus_site_sum["Retainability (%)"] < sla_threshold).sum())

    if prev_compare_label and not prev_df.empty:
        prev_site_sum = build_site_summary(prev_df)

        sitedown_prev = int((prev_site_sum["Availability (%)"] == 0).sum())
        avail_breach_prev = int((prev_site_sum["Availability (%)"] < sla_threshold).sum())
        access_breach_prev = int((prev_site_sum["Accessibility (%)"] < sla_threshold).sum())
        retain_breach_prev = int((prev_site_sum["Retainability (%)"] < sla_threshold).sum())

        down_delta_str, down_delta_col = format_period_delta(sitedown_curr, sitedown_prev, prev_compare_label)
        avail_delta_str, avail_delta_col = format_period_delta(avail_breach_curr, avail_breach_prev, prev_compare_label)
        access_delta_str, access_delta_col = format_period_delta(access_breach_curr, access_breach_prev, prev_compare_label)
        retain_delta_str, retain_delta_col = format_period_delta(retain_breach_curr, retain_breach_prev, prev_compare_label)
    else:
        down_delta_str, down_delta_col = "Periode awal data", "off"
        avail_delta_str, avail_delta_col = f"dari {len(focus_site_sum)} site aktif", "off"
        access_delta_str, access_delta_col = f"dari {len(focus_site_sum)} site aktif", "off"
        retain_delta_str, retain_delta_col = f"dari {len(focus_site_sum)} site aktif", "off"

    # 4 Equal SLA Scoreboards Across Full Width
    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        st.metric(
            label=f"🔴 Sitedown (Full Period) — {focus_badge_label}",
            value=f"{sitedown_curr} Site",
            delta=down_delta_str,
            delta_color=down_delta_col,
        )
    with sc2:
        st.metric(
            label=f"⚠️ SLA Availability < {sla_threshold:.0f}% — {focus_badge_label}",
            value=f"{avail_breach_curr} Site",
            delta=avail_delta_str,
            delta_color=avail_delta_col,
        )
    with sc3:
        st.metric(
            label=f"📶 SLA Accessibility < {sla_threshold:.0f}% — {focus_badge_label}",
            value=f"{access_breach_curr} Site",
            delta=access_delta_str,
            delta_color=access_delta_col,
        )
    with sc4:
        st.metric(
            label=f"🔗 SLA Retainability < {sla_threshold:.0f}% — {focus_badge_label}",
            value=f"{retain_breach_curr} Site",
            delta=retain_delta_str,
            delta_color=retain_delta_col,
        )

    # Symmetric 3-Column Core Body
    col_p_left, col_p_mid, col_p_right = st.columns([1.05, 1.15, 1.30])

    # LEFT COLUMN: Flexible Availability Bar (Follows Rentang Tren) + History Site Down
    with col_p_left:
        with st.container(border=True):
            bar_source_df = daily_scope_df if not daily_scope_df.empty else filtered_df
            if period_mode == "Monthly":
                st.markdown("<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>📊 Availability — Monthly</div>", unsafe_allow_html=True)
                p_bar = (
                    bar_source_df.groupby(["Month_Period", "Month_Label"], as_index=False)
                    .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                    .sort_values("Month_Period")
                )
                p_bar["X_Lbl"] = p_bar["Month_Period"].dt.strftime("%b")
            else:
                st.markdown("<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>📊 Availability — Weekly (Min–Sab)</div>", unsafe_allow_html=True)
                p_bar = (
                    bar_source_df.groupby(["Week_Period", "Week_Short"], as_index=False)
                    .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                    .sort_values("Week_Period")
                )
                p_bar["X_Lbl"] = p_bar["Week_Short"]

            p_bar["Avail (%)"] = pd.to_numeric(
                p_bar["Num"] / p_bar["Den"].replace(0, nan_val) * 100, errors="coerce"
            ).round(2)

            fig_all_p = px.bar(
                p_bar,
                x="X_Lbl",
                y="Avail (%)",
                text="Avail (%)" if len(p_bar) <= 18 else None,
                color_discrete_sequence=["#4E79A7"],
            )
            if len(p_bar) <= 18:
                fig_all_p.update_traces(texttemplate="%{text:.2f}", textposition="outside", textfont_size=8)
            fig_all_p.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
            min_bar_v = float(p_bar["Avail (%)"].min()) if not p_bar.empty else 90.0
            fig_all_p.update_layout(
                height=190,
                margin=dict(l=5, r=5, t=12, b=5),
                xaxis=dict(title="", tickfont=dict(size=8.5), tickangle=-45 if len(p_bar) > 14 else 0),
                yaxis=dict(
                    title="",
                    tickfont=dict(size=9),
                    range=[max(85, min_bar_v - 1.5), 100.8],
                ),
                plot_bgcolor="white",
            )
            st.plotly_chart(fig_all_p, use_container_width=True)

        with st.container(border=True):
            hist_down_sites = focus_site_sum[focus_site_sum["Down_Days"] > 0].sort_values(
                ["Down_Days", "Availability (%)"], ascending=[False, True]
            ).copy()

            hd_c1, hd_c2 = st.columns([3.5, 1])
            with hd_c1:
                st.markdown(
                    f"<div style='font-size:0.82rem;font-weight:700;padding-top:3px;'>📜 History Site Down — {focus_badge_label} ({len(hist_down_sites)} Site)</div>",
                    unsafe_allow_html=True,
                )
            with hd_c2:
                st.download_button(
                    "CSV",
                    data=hist_down_sites[["Provinsi", "Site ID", "Site Name", "Down_Days", "Availability (%)"]].to_csv(index=False).encode("utf-8"),
                    file_name=f"history_sitedown_{file_tag}.csv",
                    mime="text/csv",
                    key="dl_tab1_hist_sitedown",
                )

            st.markdown(render_history_down_html(hist_down_sites, height_px=212), unsafe_allow_html=True)

    # CENTER COLUMN: Map (284px) + Availability Ranking Provinsi (118px)
    with col_p_mid:
        with st.container(border=True):
            st.markdown(
                f"<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>🗺️ Availability {map_granularity} — {focus_badge_label}</div>",
                unsafe_allow_html=True,
            )

            if map_granularity == "Provinsi":
                map_df = (
                    focus_df.groupby("Provinsi", as_index=False)
                    .agg(
                        Total_Site=("Site ID", "nunique"),
                        Num=("Availability Num", "sum"),
                        Den=("Availability Denum", "sum"),
                    )
                )
                map_df["Availability (%)"] = pd.to_numeric(
                    map_df["Num"] / map_df["Den"].replace(0, nan_val) * 100, errors="coerce"
                ).round(3)
                map_df["lat"] = map_df["Provinsi"].map(lambda p: PROV_COORDS.get(p, (0.0, 114.0))[0])
                map_df["lon"] = map_df["Provinsi"].map(lambda p: PROV_COORDS.get(p, (0.0, 114.0))[1])
                map_df["Region_Label"] = (
                    map_df["Provinsi"].map(lambda p: PROV_SHORT.get(p, p))
                    + " ("
                    + map_df["Total_Site"].astype(str)
                    + " | "
                    + map_df["Availability (%)"].round(2).astype(str)
                    + "%)"
                )
                hover_name_col = "Provinsi"
                marker_size_max = 36
                show_text_labels = True
            else:
                map_df = (
                    focus_df.groupby(["Provinsi", "Kab/Kota"], as_index=False)
                    .agg(
                        Total_Site=("Site ID", "nunique"),
                        Num=("Availability Num", "sum"),
                        Den=("Availability Denum", "sum"),
                    )
                )
                map_df["Availability (%)"] = pd.to_numeric(
                    map_df["Num"] / map_df["Den"].replace(0, nan_val) * 100, errors="coerce"
                ).round(3)
                coords = map_df.apply(lambda r: resolve_kab_coord(r["Kab/Kota"], r["Provinsi"]), axis=1)
                map_df["lat"] = [c[0] for c in coords]
                map_df["lon"] = [c[1] for c in coords]
                map_df["Region_Label"] = map_df["Kab/Kota"]
                hover_name_col = "Kab/Kota"
                marker_size_max = 22
                show_text_labels = False

            map_df["Availability Status"] = map_df["Availability (%)"].apply(
                lambda v: f"Good (>= {sla_threshold:.0f}%)"
                if pd.notna(v) and v >= sla_threshold
                else f"Warning (< {sla_threshold:.0f}%)"
            )

            color_status_map = {
                f"Good (>= {sla_threshold:.0f}%)": "#59A14F",
                f"Warning (< {sla_threshold:.0f}%)": "#E15759",
            }

            map_kwargs = dict(
                data_frame=map_df,
                lat="lat",
                lon="lon",
                size="Total_Site",
                size_max=marker_size_max,
                color="Availability Status",
                color_discrete_map=color_status_map,
                hover_name=hover_name_col,
                hover_data={
                    "Total_Site": True,
                    "Availability (%)": ":.3f",
                    "lat": False,
                    "lon": False,
                    "Availability Status": False,
                },
                text="Region_Label" if show_text_labels else None,
                zoom=4.05,
                center={"lat": 0.45, "lon": 113.85},
            )

            if hasattr(px, "scatter_map"):
                fig_map = px.scatter_map(**map_kwargs, map_style="carto-positron")
            else:
                fig_map = px.scatter_mapbox(**map_kwargs, mapbox_style="carto-positron")

            if show_text_labels:
                fig_map.update_traces(
                    textposition="top center",
                    textfont=dict(size=9.5, color="#0F172A"),
                )
            fig_map.update_layout(
                height=284,
                margin=dict(l=0, r=0, t=0, b=0),
                legend=dict(
                    title="SLA Status",
                    orientation="h",
                    yanchor="bottom",
                    y=0.01,
                    xanchor="left",
                    x=0.01,
                    bgcolor="rgba(255,255,255,0.92)",
                    bordercolor="#CBD5E1",
                    borderwidth=1,
                    font=dict(size=8.5),
                ),
            )
            st.plotly_chart(fig_map, use_container_width=True)

        with st.container(border=True):
            st.markdown(
                f"<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>🏆 Availability Ranking Provinsi — {focus_badge_label}</div>",
                unsafe_allow_html=True,
            )
            prov_rank = (
                focus_df.groupby("Provinsi", as_index=False)
                .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
            )
            prov_rank["Avail (%)"] = pd.to_numeric(
                prov_rank["Num"] / prov_rank["Den"].replace(0, nan_val) * 100, errors="coerce"
            ).round(3)
            prov_rank["Prov"] = prov_rank["Provinsi"].map(lambda p: PROV_SHORT.get(p, p))
            prov_rank = prov_rank.sort_values("Avail (%)", ascending=True)

            min_prank = float(prov_rank["Avail (%)"].min()) if not prov_rank.empty else 90.0
            fig_prank = px.bar(
                prov_rank,
                x="Avail (%)",
                y="Prov",
                orientation="h",
                text="Avail (%)",
                color_discrete_sequence=["#4E79A7"],
            )
            fig_prank.update_traces(
                texttemplate=" %{text:.3f}%",
                textposition="outside",
                cliponaxis=False,
                textfont=dict(size=9.5, color="#1E293B"),
            )
            fig_prank.update_layout(
                height=118,
                margin=dict(l=4, r=55, t=4, b=4),
                xaxis=dict(
                    title="",
                    range=[max(85.0, min_prank - 1.5), 100.3],
                    showgrid=False,
                    showticklabels=False,
                ),
                yaxis=dict(title="", tickfont=dict(size=9.5, color="#334155")),
                plot_bgcolor="white",
            )
            st.plotly_chart(fig_prank, use_container_width=True)

    # RIGHT COLUMN: Full-Height Worst Availability (< 95% SLA)
    with col_p_right:
        with st.container(border=True):
            worst_avail_tab1 = focus_site_sum[focus_site_sum["Availability (%)"] < sla_threshold].sort_values(
                "Availability (%)", ascending=True
            )
            wa_h1, wa_h2 = st.columns([3.6, 1])
            with wa_h1:
                st.markdown(
                    f"<div style='font-size:0.82rem;font-weight:700;padding-top:3px;'>🚨 Worst Availability — {focus_badge_label} (< {sla_threshold:.0f}% SLA: {len(worst_avail_tab1)} Site)</div>",
                    unsafe_allow_html=True,
                )
            with wa_h2:
                st.download_button(
                    "CSV",
                    data=worst_avail_tab1.to_csv(index=False).encode("utf-8"),
                    file_name=f"worst_availability_{file_tag}.csv",
                    mime="text/csv",
                    key="dl_tab1_worst_avail",
                )
            st.markdown(render_worst_avail_html(worst_avail_tab1, height_px=448), unsafe_allow_html=True)

    # Bottom Trend Charts (INCLUDED IN CAPTURE)
    prov_daily = (
        daily_scope_df.groupby(["Date_Parsed", "Provinsi"], as_index=False)
        .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
        .sort_values("Date_Parsed")
    )
    prov_daily["Avail (%)"] = pd.to_numeric(
        prov_daily["Num"] / prov_daily["Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(3)

    alita_daily = (
        daily_scope_df.groupby("Date_Parsed", as_index=False)
        .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
        .sort_values("Date_Parsed")
    )
    alita_daily["Avail (%)"] = pd.to_numeric(
        alita_daily["Num"] / alita_daily["Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(3)

    min_prov_v = float(prov_daily["Avail (%)"].min()) if not prov_daily.empty else 90.0
    min_alita_v = float(alita_daily["Avail (%)"].min()) if not alita_daily.empty else 90.0
    shared_y_min = max(80.0, min(sla_threshold - 1.5, min_prov_v - 0.8, min_alita_v - 0.8))

    b_left, b_right = st.columns(2)

    with b_left:
        with st.container(border=True):
            st.markdown("<div style='font-size:0.82rem;font-weight:700;'>📈 Trend Availability Provinsi</div>", unsafe_allow_html=True)
            fig_prov_line = px.line(
                prov_daily,
                x="Date_Parsed",
                y="Avail (%)",
                color="Provinsi",
                color_discrete_map=PROV_COLORS,
            )
            fig_prov_line.update_traces(line=dict(width=1.7))
            fig_prov_line.add_hline(
                y=sla_threshold,
                line_dash="dash",
                line_color="#E15759",
                line_width=1.2,
                annotation_text=f"SLA {sla_threshold:.0f}%",
                annotation_position="bottom left",
                annotation_font=dict(size=9, color="#E15759"),
            )
            fig_prov_line.update_layout(
                height=185,
                margin=dict(l=8, r=8, t=26, b=4),
                xaxis=dict(title="", tickfont=dict(size=8.5), showgrid=False),
                yaxis=dict(title="", tickfont=dict(size=8.5), range=[shared_y_min, 100.4], gridcolor="#F1F5F9"),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="left",
                    x=0,
                    title="",
                    font=dict(size=8.5),
                ),
                plot_bgcolor="white",
            )
            st.plotly_chart(fig_prov_line, use_container_width=True)

    with b_right:
        with st.container(border=True):
            st.markdown("<div style='font-size:0.82rem;font-weight:700;'>📈 Trend Availability Alita (All Selected Sites)</div>", unsafe_allow_html=True)
            fig_alita_line = go.Figure()
            fig_alita_line.add_trace(
                go.Scatter(
                    x=alita_daily["Date_Parsed"],
                    y=alita_daily["Avail (%)"],
                    mode="lines",
                    fill="tozeroy",
                    line=dict(color="#4E79A7", width=2.0),
                    fillcolor="rgba(78, 121, 167, 0.12)",
                    name="ALL SELECTED SITES",
                )
            )
            fig_alita_line.add_hline(
                y=sla_threshold,
                line_dash="dash",
                line_color="#E15759",
                line_width=1.2,
                annotation_text=f"SLA {sla_threshold:.0f}%",
                annotation_position="bottom left",
                annotation_font=dict(size=9, color="#E15759"),
            )
            fig_alita_line.update_layout(
                height=185,
                margin=dict(l=8, r=8, t=26, b=4),
                xaxis=dict(title="", tickfont=dict(size=8.5), showgrid=False),
                yaxis=dict(title="", tickfont=dict(size=8.5), range=[shared_y_min, 100.4], gridcolor="#F1F5F9"),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="left",
                    x=0,
                    title="",
                    font=dict(size=8.5),
                ),
                plot_bgcolor="white",
                showlegend=True,
            )
            st.plotly_chart(fig_alita_line, use_container_width=True)

    # CAPTURE END ANCHOR (TAB 1)
    st.markdown('<div id="report-capture-end"></div>', unsafe_allow_html=True)


# =========================================================
# TAB 2: SITE-LEVEL KPI MONITOR (HEADER BANNER + 9-GRID KPI + TOP/WORST 10)
# =========================================================
with tab_site:
    min_date_avail = filtered_df["Date_Parsed"].min().date()
    max_date_avail = filtered_df["Date_Parsed"].max().date()

    with st.container(border=True):
        ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.15, 1.70, 0.95, 0.72])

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
                (site_meta_df["Site ID"] + " | " + site_meta_df["Site ID Opsel"] + " - " + site_meta_df["Site Name"]).tolist()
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

        period_str = f"{start_d.strftime('%d %b %Y')} – {end_d.strftime('%d %b %Y')}"

        if selected_site_label == "ALL SITES (Aggregate Terfilter)":
            site_df = date_filtered_df.copy()
            chart_suffix = "ALL SITES"
            scope_title = f"Agregat {site_df['Site ID'].nunique()} Site Terfilter ({period_str})"
            site_banner_meta = (
                f"Scope: <b>ALL SITES ({site_df['Site ID'].nunique()} Site Terfilter)</b> &nbsp;|&nbsp; "
                f"Periode: <b>{html.escape(period_str)}</b>"
            )
        else:
            chosen_site_id = selected_site_label.split(" | ")[0].strip()
            site_df = date_filtered_df[date_filtered_df["Site ID"] == chosen_site_id].copy()
            chart_suffix = chosen_site_id
            meta_row = site_meta_df[site_meta_df["Site ID"] == chosen_site_id].iloc[0]
            scope_title = (
                f"{meta_row['Site ID']} ({meta_row['Site ID Opsel']}) — {meta_row['Site Name']} | "
                f"{meta_row['Kab/Kota']}, {meta_row['Provinsi']} | {meta_row['Satellite/MW Brand']} ({meta_row['Status']})"
            )
            site_banner_meta = (
                f"Site: <b>{html.escape(str(meta_row['Site ID']))} ({html.escape(str(meta_row['Site ID Opsel']))}) — "
                f"{html.escape(str(meta_row['Site Name']))}</b> &nbsp;|&nbsp; "
                f"{html.escape(str(meta_row['Kab/Kota']))}, {html.escape(str(meta_row['Provinsi']))} &nbsp;|&nbsp; "
                f"Periode: <b>{html.escape(period_str)}</b>"
            )

        with ctrl4:
            render_capture_button("Site_KPI_Report", chart_suffix, "site-capture-start", "site-capture-end")

    if site_df.empty:
        st.warning("Tidak ada data untuk site tersebut pada rentang tanggal yang dipilih.")
        st.stop()

    # CAPTURE START ANCHOR (TAB 2: OFFICIAL BANNER -> SCOPE -> 8 SCOREBOARDS -> 9 KPI CHARTS)
    st.markdown('<div id="site-capture-start"></div>', unsafe_allow_html=True)

    st.markdown(
        render_collab_banner("SITE-LEVEL KPI PERFORMANCE MONITOR — PAKET 6", site_banner_meta),
        unsafe_allow_html=True,
    )

    st.info(f"**Scope Grafik KPI:** {scope_title}")

    # --- TOP 8 COMPACT KPI SCOREBOARDS (FOLLOWING SITE & DATE FILTER, WITH CARD BORDERS) ---
    s_avail = (site_df["Availability Num"].sum() / max(site_df["Availability Denum"].sum(), 1)) * 100
    s_rrc = site_df["RRC Setup SR Num"].sum() / max(site_df["RRC Setup SR Denum"].sum(), 1)
    s_erab = site_df["ERAB Setup SR Num"].sum() / max(site_df["ERAB Setup SR Denum"].sum(), 1)
    s_s1 = site_df["S1 Signaling SR Num"].sum() / max(site_df["S1 Signaling SR Denum"].sum(), 1)
    s_access = (s_rrc * s_erab * s_s1) * 100
    s_retain = (site_df["Retainability Num"].sum() / max(site_df["Retainability Denum"].sum(), 1)) * 100
    s_payload_gb = site_df["Traffic/Payload (MB)"].sum() / 1024
    s_dl_thp = site_df["User Throughput DL (Mbps)"].mean()
    s_dl_prb = site_df["DL PRB Utilization (%)"].mean()
    s_max_users = site_df["Max Active User"].max()

    # Use true Average CQI if available in CSV, otherwise cleanly fallback to Good CQI (%)
    if site_df["Raw_Avg_CQI"].notna().any():
        cqi_card_label = "AVG CQI"
        s_cqi_val = site_df["Raw_Avg_CQI"].mean()
        cqi_card_str = f"{s_cqi_val:.2f}" if pd.notna(s_cqi_val) else "0.00"
    else:
        cqi_card_label = "GOOD CQI"
        s_cqi_val = site_df["Good CQI (%)"].mean()
        cqi_card_str = f"{s_cqi_val:.1f}%" if pd.notna(s_cqi_val) else "0.0%"

    k1, k2, k3, k4, k5, k6, k7, k8 = st.columns(8)
    k1.metric("4G AVAIL", f"{s_avail:.2f}%")
    k2.metric("ACCESS SR", f"{s_access:.2f}%")
    k3.metric("RETAIN SR", f"{s_retain:.2f}%")
    k4.metric("PAYLOAD", f"{s_payload_gb:,.1f} GB")
    k5.metric("DL USER THP", f"{s_dl_thp:.2f} Mbps" if pd.notna(s_dl_thp) else "0.00 Mbps")
    k6.metric("DL PRB UTIL", f"{s_dl_prb:.1f}%" if pd.notna(s_dl_prb) else "0.0%")
    k7.metric(cqi_card_label, cqi_card_str)
    k8.metric("MAX ACTIVE USER", f"{int(s_max_users):,}" if pd.notna(s_max_users) else "0")

    st.markdown("")

    # --- AGGREGATE BY DATE CATEGORY (DAY / WEEK [SUN-SAT] / MONTH / YEAR) ---
    if date_granularity == "Day":
        site_df["Time_Sort"] = site_df["Date_Parsed"].dt.floor("D")
        site_df["Time_Label"] = site_df["Date_Parsed"].dt.strftime("%m/%d/%Y")
    elif date_granularity == "Week":
        _, w_s, _, w_l = build_sun_sat_week_cols(site_df["Date_Parsed"])
        site_df["Time_Sort"] = w_s
        site_df["Time_Label"] = w_l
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

    # CAPTURE END ANCHOR (TAB 2)
    st.markdown('<div id="site-capture-end"></div>', unsafe_allow_html=True)

    st.divider()

    # --- INDEPENDENT TOP 10 & WORST 10 SITES RANKING ---
    st.subheader("🏅 Site Performance Ranking (Top 10 & Worst 10)")

    rk_ctrl1, rk_ctrl2, rk_ctrl3 = st.columns([1.2, 1, 1.4])

    cqi_rank_col = "Avg CQI" if HAS_TRUE_AVG_CQI else "Good CQI (%)"
    rank_metric_options = [
        "Payload (GB)",
        "DL PRB (%)",
        "DL Thp (Mbps)",
        "Max Active User",
        cqi_rank_col,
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
            index=2,
            key="rank_period_type_selector",
        )

    rank_base_df = filtered_df.copy()
    if rank_period_type == "Day":
        rank_base_df["P_Sort"] = rank_base_df["Date_Parsed"].dt.floor("D")
        rank_base_df["P_Label"] = rank_base_df["Date_Parsed"].dt.strftime("%d %b %Y")
    elif rank_period_type == "Week":
        _, w_s_rk, _, w_l_rk = build_sun_sat_week_cols(rank_base_df["Date_Parsed"])
        rank_base_df["P_Sort"] = w_s_rk
        rank_base_df["P_Label"] = w_l_rk
    elif rank_period_type == "Month":
        rank_base_df["P_Sort"] = rank_base_df["Date_Parsed"].dt.to_period("M").dt.to_timestamp()
        rank_base_df["P_Label"] = rank_base_df["Date_Parsed"].dt.strftime("%b %Y")
    else:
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

    if shared_rank_metric == "Max Active User":
        bar_text_fmt = "%{text:,.0f}"
    elif shared_rank_metric == "Avg CQI":
        bar_text_fmt = "%{text:,.2f}"
    else:
        bar_text_fmt = "%{text:,.1f}"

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
        fig_top10.update_traces(texttemplate=bar_text_fmt, textposition="outside")
        fig_top10.update_layout(
            height=380,
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_title="",
            yaxis_title=shared_rank_metric,
            xaxis_tickangle=-90,
            xaxis_tickfont=dict(size=9.5),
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
        fig_worst10.update_traces(texttemplate=bar_text_fmt, textposition="outside")
        fig_worst10.update_layout(
            height=380,
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_title="",
            yaxis_title=shared_rank_metric,
            xaxis_tickangle=-90,
            xaxis_tickfont=dict(size=9.5),
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_worst10, use_container_width=True)
