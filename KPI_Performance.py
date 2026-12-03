import base64
import gc
import glob
import html
import math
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
    page_title="MSS PT. Alita Praya Mitra | SLA & KPI Monitor",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2.75rem;
        padding-bottom: 0.75rem;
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
        padding: 7px 9px;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetricValue"] { font-size: 1.10rem; line-height: 1.15; }
    div[data-testid="stMetricLabel"] { font-size: 0.67rem; font-weight: 700; color: #475569; }
    div[data-testid="stMetricDelta"] { font-size: 0.68rem; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.38rem; }

    /* Compact Download Button under Scoreboards */
    div[data-testid="stDownloadButton"] > button {
        padding: 0.22rem 0.6rem;
        font-size: 0.73rem;
        font-weight: 600;
        border-radius: 6px;
        border: 1px solid #CBD5E1;
        background-color: #FFFFFF;
        color: #1E293B;
        width: 100%;
    }
    div[data-testid="stDownloadButton"] > button:hover {
        border-color: #1B3281;
        color: #1B3281;
        background-color: #F1F5F9;
    }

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
        font-size: 0.84rem;
        font-weight: 700;
        color: #1B3281;
        margin-top: 3px;
    }
    .collab-meta {
        font-size: 0.75rem;
        color: #475569;
        margin-top: 3px;
    }

    /* Executive RCA Summary Callout */
    .rca-exec-box {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #1B3281;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 0.83rem;
        line-height: 1.5;
        color: #1E293B;
    }
    .rca-exec-box ul {
        margin: 6px 0 2px 18px;
        padding: 0;
    }
    .rca-exec-box li {
        margin-bottom: 5px;
    }

    .badge-crit {
        display: inline-block;
        background: #FEE2E2;
        color: #B91C1C;
        font-weight: 700;
        font-size: 0.72rem;
        padding: 2px 8px;
        border-radius: 12px;
        border: 1px solid #FCA5A5;
    }
    .badge-warn {
        display: inline-block;
        background: #FEF3C7;
        color: #B45309;
        font-weight: 700;
        font-size: 0.72rem;
        padding: 2px 8px;
        border-radius: 12px;
        border: 1px solid #FCD34D;
    }
    .badge-ok {
        display: inline-block;
        background: #DCFCE7;
        color: #15803D;
        font-weight: 700;
        font-size: 0.72rem;
        padding: 2px 8px;
        border-radius: 12px;
        border: 1px solid #86EFAC;
    }

    /* Compact High-Density HTML Tables */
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
            <div class="collab-subtitle">Kemitraan Operasional MSS PT. Alita Praya Mitra</div>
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
                        ignoreElements: function(el) {{
                            return el && el.getAttribute && el.getAttribute('data-testid') === 'stDownloadButton';
                        }},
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
# 3. KALIMANTAN GEO COORDINATES, TA BUCKETS & RF GEOMETRY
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

TA_BIN_META = [
    (0, "Idx-0 (0–156m)", 0.08),
    (1, "Idx-1 (156–390m)", 0.27),
    (2, "Idx-2 (390–780m)", 0.59),
    (3, "Idx-3 (0.78–1.4km)", 1.09),
    (4, "Idx-4 (1.4–2.5km)", 1.95),
    (5, "Idx-5 (2.5–3.9km)", 3.20),
    (6, "Idx-6 (3.9–5.5km)", 4.70),
    (7, "Idx-7 (5.5–7.8km)", 6.65),
    (8, "Idx-8 (7.8–11.7km)", 9.75),
    (9, "Idx-9 (11.7–19.5km)", 15.60),
    (10, "Idx-10 (19.5–35.1km)", 27.30),
    (11, "Idx-11 (>35.1km)", 38.00),
]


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
    w_per = dt_series.dt.to_period("W-SAT")
    w_start = w_per.dt.start_time
    w_end = w_per.dt.end_time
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


def parse_slash_floats(val, default_val: float = 0.0) -> list[float]:
    if pd.isna(val):
        return [default_val]
    parts = [p.strip() for p in str(val).split("/") if p.strip() not in ("", "-", "nan", "None")]
    out = []
    for p in parts:
        try:
            out.append(float(p))
        except ValueError:
            pass
    return out if out else [default_val]


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def initial_bearing_deg(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def angular_diff_deg(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def destination_point(lat: float, lon: float, bearing_deg: float, dist_km: float):
    r = 6371.0
    ang = dist_km / r
    brng = math.radians(bearing_deg)
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)

    lat2 = math.asin(
        math.sin(lat1) * math.cos(ang) + math.cos(lat1) * math.sin(ang) * math.cos(brng)
    )
    lon2 = lon1 + math.atan2(
        math.sin(brng) * math.sin(ang) * math.cos(lat1),
        math.cos(ang) - math.sin(lat1) * math.sin(lat2),
    )
    return math.degrees(lat2), math.degrees(lon2)


def build_sector_wedge_coords(lat: float, lon: float, azimuth: float, h_beam: float, radius_km: float, steps: int = 24):
    half_bw = max(min(h_beam / 2.0, 175.0), 5.0)
    start_b = azimuth - half_bw
    end_b = azimuth + half_bw
    lats = [lat]
    lons = [lon]
    for i in range(steps + 1):
        b = start_b + (end_b - start_b) * (i / steps)
        pt_lat, pt_lon = destination_point(lat, lon, b, radius_km)
        lats.append(pt_lat)
        lons.append(pt_lon)
    lats.append(lat)
    lons.append(lon)
    return lats, lons


# ---------------------------------------------------------
# 4. MEMORY-OPTIMIZED DATA LOADERS (KPI + LAZY TA + ENGPAR)
# ---------------------------------------------------------
DATA_FOLDER = "Data_KPI"
CACHE_VERSION = "v26_opt"

NEEDED_KPI_COLS = [
    "Local Date", "Site ID", "Site ID Opsel", "Site Name",
    "Satellite/MW Brand", "Provinsi", "Kab/Kota",
    "Status", "Status Kahar",
    "Availability (%)", "Availability Num", "Availability Denum",
    "Accessibility (%)", "RRC Setup SR Num", "RRC Setup SR Denum",
    "ERAB Setup SR Num", "ERAB Setup SR Denum",
    "S1 Signaling SR Num", "S1 Signaling SR Denum",
    "Retainability (%)", "Retainability Num", "Retainability Denum",
    "Traffic/Payload (MB)",
    "User Throughput DL (Mbps)", "Cell Throughput DL (Mbps)",
    "DL PRB Utilization (%)", "UL PRB Utilization (%)",
    "Average CQI", "Avg CQI", "CQI", "Good CQI (%)",
    "Max Active User",
]

CAT_COLS = [
    "Site ID", "Site ID Opsel", "Site Name",
    "Satellite/MW Brand", "Provinsi", "Kab/Kota",
    "Status", "Status Kahar", "Month_Label", "Week_Short", "Week_Label",
]


def _get_folder_signature(files: list[str]) -> tuple:
    return tuple((f, round(os.path.getmtime(f), 1)) for f in files)


@st.cache_data(show_spinner=False, max_entries=1)
def load_all_kpi_data_cached(file_sig: tuple, version: str) -> pd.DataFrame:
    if not file_sig:
        return pd.DataFrame()

    dfs = []
    for filepath, _ in file_sig:
        df = pd.read_csv(
            filepath,
            sep=None,
            engine="python",
            usecols=lambda c: c.strip() in NEEDED_KPI_COLS,
        )
        df.columns = [c.strip() for c in df.columns]
        dfs.append(df)

    full_df = pd.concat(dfs, ignore_index=True)
    del dfs
    gc.collect()

    full_df["Date_Parsed"] = pd.to_datetime(full_df["Local Date"], errors="coerce")
    full_df.drop(columns=["Local Date"], inplace=True, errors="ignore")

    full_df["Year"] = full_df["Date_Parsed"].dt.year.astype("int16")
    full_df["Month_Period"] = full_df["Date_Parsed"].dt.to_period("M")
    full_df["Month_Label"] = full_df["Date_Parsed"].dt.strftime("%b %Y")

    w_per, _, w_code, w_label = build_sun_sat_week_cols(full_df["Date_Parsed"])
    full_df["Week_Period"] = w_per
    full_df["Week_Short"] = w_code
    full_df["Week_Label"] = w_label

    skip_num = set(CAT_COLS) | {"Date_Parsed", "Year", "Month_Period", "Week_Period"}
    for col in full_df.columns:
        if col not in skip_num:
            full_df[col] = pd.to_numeric(full_df[col], errors="coerce").astype("float32")

    avg_cqi_col = next(
        (c for c in ["Average CQI", "Avg CQI", "CQI"] if c in full_df.columns and full_df[c].notna().any()),
        None,
    )
    full_df["Raw_Avg_CQI"] = (
        full_df[avg_cqi_col].astype("float32")
        if avg_cqi_col
        else pd.Series(float("nan"), index=full_df.index, dtype="float32")
    )
    for extra_cqi in ["Average CQI", "Avg CQI", "CQI"]:
        if extra_cqi in full_df.columns:
            full_df.drop(columns=[extra_cqi], inplace=True)

    if "Good CQI (%)" not in full_df.columns:
        full_df["Good CQI (%)"] = pd.Series(float("nan"), index=full_df.index, dtype="float32")

    for c in CAT_COLS:
        if c in full_df.columns:
            full_df[c] = full_df[c].astype("category")

    gc.collect()
    return full_df


def discover_ta_files() -> list[str]:
    candidates = []
    for pattern in ["Data_TA/*.csv", "TA/*.csv", "ta/*.csv", "*TA*.csv", "*/*.csv"]:
        for f in glob.glob(pattern):
            norm = f.replace("\\", "/")
            if norm.startswith("Data_KPI/"):
                continue
            if "ta" in os.path.basename(norm).lower() or norm.startswith(("Data_TA/", "TA/", "ta/")):
                if norm not in candidates:
                    candidates.append(norm)
    return sorted(candidates)


@st.cache_data(show_spinner=False, max_entries=6)
def load_ta_for_site_and_range(site_id: str, start_d, end_d, file_sig: tuple, version: str) -> pd.DataFrame:
    """Lazy-load TA rows strictly for 1 site & date range so TA CSVs never bloat global RAM."""
    if not file_sig or not site_id:
        return pd.DataFrame()

    needed_ta_cols = {"Local Date", "ID Site", "Site ID"}
    for idx in range(12):
        needed_ta_cols.add(f"Timing Advance Index-{idx}")
        needed_ta_cols.add(f"Timing Advance Index-{idx} Num")
        needed_ta_cols.add(f"Timing Advance Index-{idx} Denum")

    matched_chunks = []
    for filepath, _ in file_sig:
        try:
            for chunk in pd.read_csv(
                filepath,
                sep=None,
                engine="python",
                usecols=lambda c: c.strip() in needed_ta_cols,
                chunksize=50000,
            ):
                chunk.columns = [c.strip() for c in chunk.columns]
                sid_col = "ID Site" if "ID Site" in chunk.columns else ("Site ID" if "Site ID" in chunk.columns else None)
                if not sid_col:
                    continue
                sub = chunk[chunk[sid_col].astype(str).str.strip() == site_id].copy()
                if sub.empty:
                    continue
                sub["Date_Parsed"] = pd.to_datetime(sub["Local Date"], errors="coerce")
                sub = sub[(sub["Date_Parsed"].dt.date >= start_d) & (sub["Date_Parsed"].dt.date <= end_d)]
                if not sub.empty:
                    for idx in range(12):
                        for suffix in ["", " Num", " Denum"]:
                            col = f"Timing Advance Index-{idx}{suffix}"
                            if col in sub.columns:
                                sub[col] = pd.to_numeric(sub[col], errors="coerce").astype("float32")
                    matched_chunks.append(sub)
        except Exception:
            continue

    if not matched_chunks:
        return pd.DataFrame()
    return pd.concat(matched_chunks, ignore_index=True)


def discover_engpar_file() -> str | None:
    patterns = [
        "Engpar/*.xlsx", "Engpar/*.xls", "Engpar/*.csv",
        "Data_Engpar/*.xlsx", "Data_Engpar/*.csv",
        "engpar/*.xlsx", "engpar/*.csv",
        "*Engpar*.xlsx", "*Engpar*.csv",
        "*/*.xlsx",
    ]
    for pat in patterns:
        matches = sorted(glob.glob(pat))
        for m in matches:
            if not os.path.basename(m).startswith("~$"):
                return m
    return None


@st.cache_data(show_spinner=False, max_entries=1)
def load_engpar_data(filepath: str | None, mtime: float, version: str) -> pd.DataFrame:
    if not filepath or not os.path.exists(filepath):
        return pd.DataFrame()
    try:
        if filepath.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(filepath, engine="openpyxl")
        else:
            df = pd.read_csv(filepath, sep=None, engine="python")
    except Exception:
        return pd.DataFrame()

    df.columns = [str(c).strip() for c in df.columns]
    if "Site ID" not in df.columns:
        return pd.DataFrame()

    df["Site ID"] = df["Site ID"].astype(str).str.strip()
    for num_c in ["Lat NMS", "Long NMS", "Lat OSS", "Long OSS", "Tinggi Antenna", "Horizontal Beam", "Vertical Beam"]:
        if num_c in df.columns:
            df[num_c] = pd.to_numeric(df[num_c], errors="coerce").astype("float32")

    df["Lat_Final"] = df["Lat OSS"].fillna(df["Lat NMS"]) if "Lat OSS" in df.columns else df.get("Lat NMS", float("nan"))
    df["Long_Final"] = df["Long OSS"].fillna(df["Long NMS"]) if "Long OSS" in df.columns else df.get("Long NMS", float("nan"))
    return df.drop_duplicates(subset=["Site ID"])


# ---------------------------------------------------------
# 5. LOAD DATASETS & GLOBAL SIDEBAR FILTERS
# ---------------------------------------------------------
kpi_files = sorted(glob.glob(os.path.join(DATA_FOLDER, "*.csv")))
ta_files = discover_ta_files()
ta_file_sig = _get_folder_signature(ta_files)

with st.spinner("Memuat dataset KPI & Engpar..."):
    raw_df = load_all_kpi_data_cached(_get_folder_signature(kpi_files), CACHE_VERSION)
    engpar_path = discover_engpar_file()
    engpar_df = load_engpar_data(
        engpar_path,
        os.path.getmtime(engpar_path) if engpar_path else 0.0,
        CACHE_VERSION,
    )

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
all_month_labels = month_map["Month_Label"].astype(str).tolist()
selected_months = st.sidebar.multiselect("Bulan", all_month_labels, default=all_month_labels)

provinces = sorted(df_year["Provinsi"].dropna().astype(str).unique().tolist())
selected_provs = st.sidebar.multiselect("Provinsi", provinces, default=provinces)

avail_kabs = sorted(
    df_year[df_year["Provinsi"].astype(str).isin(selected_provs)]["Kab/Kota"].dropna().astype(str).unique().tolist()
)
selected_kabs = st.sidebar.multiselect("Kab/Kota (Opsional)", avail_kabs, default=[])

statuses = sorted(df_year["Status"].dropna().astype(str).unique().tolist())
selected_status = st.sidebar.multiselect("Status BAPL", statuses, default=statuses)

kahar_list = sorted(df_year["Status Kahar"].dropna().astype(str).unique().tolist())
selected_kahar = st.sidebar.multiselect("Status Kahar", kahar_list, default=kahar_list)

st.sidebar.divider()
sla_threshold = st.sidebar.slider("Baseline / Target SLA (%)", 90.0, 99.5, 95.0, 0.5)

mask_global = (
    df_year["Month_Label"].astype(str).isin(selected_months)
    & df_year["Provinsi"].astype(str).isin(selected_provs)
    & df_year["Status"].astype(str).isin(selected_status)
    & df_year["Status Kahar"].astype(str).isin(selected_kahar)
)
if selected_kabs:
    mask_global = mask_global & df_year["Kab/Kota"].astype(str).isin(selected_kabs)

filtered_df = df_year[mask_global]

if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter saat ini.")
    st.stop()

# ---------------------------------------------------------
# 6. SHARED HELPER FUNCTIONS & AUTOMATED RCA ENGINE
# ---------------------------------------------------------
nan_val = float("nan")


def get_valid_acc_mask(df_in: pd.DataFrame) -> pd.Series:
    """Rows where Availability > 0 and Accessibility has valid non-zero data."""
    avail_ok = df_in["Availability (%)"].fillna(0.0) > 0
    acc_ok = (df_in["Accessibility (%)"].fillna(0.0) > 0) | (df_in["RRC Setup SR Denum"].fillna(0.0) > 0)
    return avail_ok & acc_ok


def get_valid_ret_mask(df_in: pd.DataFrame) -> pd.Series:
    """Rows where Availability > 0 and Retainability has valid non-zero data."""
    avail_ok = df_in["Availability (%)"].fillna(0.0) > 0
    ret_ok = (df_in["Retainability (%)"].fillna(0.0) > 0) | (df_in["Retainability Denum"].fillna(0.0) > 0)
    return avail_ok & ret_ok


def compute_ta_summary_for_site(ta_df_sub: pd.DataFrame) -> dict | None:
    if ta_df_sub.empty:
        return None
    rows = []
    tot_samples = 0.0
    weighted_dist_sum = 0.0
    for idx, label, mid_km in TA_BIN_META:
        num_c = f"Timing Advance Index-{idx} Num"
        den_c = f"Timing Advance Index-{idx} Denum"
        pct_c = f"Timing Advance Index-{idx}"
        if num_c in ta_df_sub.columns and den_c in ta_df_sub.columns and ta_df_sub[den_c].sum() > 0:
            n_val = float(ta_df_sub[num_c].sum())
            d_val = float(ta_df_sub[den_c].sum())
            pct = (n_val / d_val) * 100.0
        elif pct_c in ta_df_sub.columns:
            n_val = 0.0
            pct = float(ta_df_sub[pct_c].mean())
        else:
            n_val = 0.0
            pct = 0.0
        rows.append(
            {
                "Index": idx,
                "Bucket": label,
                "Mid_Km": mid_km,
                "Samples": int(round(n_val)),
                "Share (%)": round(pct, 2),
            }
        )
        tot_samples += n_val
        weighted_dist_sum += pct * mid_km

    dist_df = pd.DataFrame(rows)
    near_pct = float(dist_df[dist_df["Index"] <= 3]["Share (%)"].sum())
    mid_pct = float(dist_df[(dist_df["Index"] >= 4) & (dist_df["Index"] <= 5)]["Share (%)"].sum())
    far_pct = float(dist_df[dist_df["Index"] >= 6]["Share (%)"].sum())
    extreme_far_pct = float(dist_df[dist_df["Index"] >= 8]["Share (%)"].sum())

    cum = 0.0
    p90_km = 0.5
    for r in rows:
        cum += r["Share (%)"]
        if cum >= 90.0:
            p90_km = r["Mid_Km"]
            break

    avg_ta_km = weighted_dist_sum / 100.0
    return {
        "df": dist_df,
        "near_pct": round(near_pct, 2),
        "mid_pct": round(mid_pct, 2),
        "far_pct": round(far_pct, 2),
        "extreme_far_pct": round(extreme_far_pct, 2),
        "p90_km": round(p90_km, 2),
        "avg_ta_km": round(avg_ta_km, 2),
        "total_samples": int(round(tot_samples)),
    }


def evaluate_rf_geometry(sel_sid: str, eng_df: pd.DataFrame) -> dict:
    """Evaluate physical overshoot & directional neighbor overlap from Engpar."""
    if eng_df.empty or sel_sid not in eng_df["Site ID"].values:
        return {"has_engpar": False}

    rec = eng_df[eng_df["Site ID"] == sel_sid].iloc[0]
    h_ant = float(rec["Tinggi Antenna"]) if pd.notna(rec.get("Tinggi Antenna")) else 30.0
    az_list = parse_slash_floats(rec.get("Azimuth", 0), 0.0)
    mt_list = parse_slash_floats(rec.get("M Tilt", 0), 0.0)
    et_list = parse_slash_floats(rec.get("E Tilt", 0), 0.0)
    vbw = float(rec.get("Vertical Beam")) if pd.notna(rec.get("Vertical Beam")) else 7.6
    hbw = float(rec.get("Horizontal Beam")) if pd.notna(rec.get("Horizontal Beam")) else 118.0
    lte_band = str(rec.get("LTE Band", "LTE 900"))

    tot_tilts = [
        (mt_list[i] if i < len(mt_list) else mt_list[0]) + (et_list[i] if i < len(et_list) else et_list[0])
        for i in range(len(az_list))
    ]
    min_tilt = min(tot_tilts) if tot_tilts else 0.0
    avg_tilt = sum(tot_tilts) / max(len(tot_tilts), 1)
    main_lobe_km = (h_ant / math.tan(math.radians(max(min_tilt, 0.2)))) / 1000.0

    nearest_nbr = None
    overlapping_nbrs = []
    if pd.notna(rec.get("Lat_Final")) and pd.notna(rec.get("Long_Final")):
        s_lat, s_lon = float(rec["Lat_Final"]), float(rec["Long_Final"])
        others = eng_df[(eng_df["Site ID"] != sel_sid) & eng_df["Lat_Final"].notna() & eng_df["Long_Final"].notna()].copy()
        if not others.empty:
            others["Dist_km"] = others.apply(
                lambda r: haversine_km(s_lat, s_lon, float(r["Lat_Final"]), float(r["Long_Final"])),
                axis=1,
            )
            others = others.sort_values("Dist_km")
            top_n = others.iloc[0]
            brng_to_nbr = initial_bearing_deg(s_lat, s_lon, float(top_n["Lat_Final"]), float(top_n["Long_Final"]))
            nearest_nbr = {
                "site_id": str(top_n["Site ID"]),
                "site_name": str(top_n["Site Name"]),
                "dist_km": round(float(top_n["Dist_km"]), 2),
                "bearing": round(brng_to_nbr, 1),
            }

            for _, nr in others[others["Dist_km"] <= 5.0].iterrows():
                d_km = float(nr["Dist_km"])
                b_to = initial_bearing_deg(s_lat, s_lon, float(nr["Lat_Final"]), float(nr["Long_Final"]))
                b_back = (b_to + 180.0) % 360.0
                target_hits = any(angular_diff_deg(az, b_to) <= (hbw / 2.0) for az in az_list)
                nbr_azs = parse_slash_floats(nr.get("Azimuth", 0), 0.0)
                nbr_hbw = float(nr["Horizontal Beam"]) if pd.notna(nr["Horizontal Beam"]) else 118.0
                nbr_hits_back = any(angular_diff_deg(naz, b_back) <= (nbr_hbw / 2.0) for naz in nbr_azs)
                if target_hits or nbr_hits_back:
                    overlapping_nbrs.append(
                        {
                            "site_id": str(nr["Site ID"]),
                            "site_name": str(nr["Site Name"]),
                            "dist_km": round(d_km, 2),
                            "target_hits": target_hits,
                            "nbr_hits_back": nbr_hits_back,
                        }
                    )

    phys_overshoot = (min_tilt == 0.0) or (
        nearest_nbr is not None and main_lobe_km > max(nearest_nbr["dist_km"] * 1.2, 2.5)
    )

    return {
        "has_engpar": True,
        "rec": rec,
        "h_ant": h_ant,
        "az_list": az_list,
        "mt_list": mt_list,
        "et_list": et_list,
        "vbw": vbw,
        "hbw": hbw,
        "lte_band": lte_band,
        "min_tilt": min_tilt,
        "avg_tilt": avg_tilt,
        "main_lobe_km": round(main_lobe_km, 2),
        "nearest_nbr": nearest_nbr,
        "overlapping_nbrs": overlapping_nbrs,
        "phys_overshoot": phys_overshoot,
    }


def build_site_summary(df_source: pd.DataFrame) -> pd.DataFrame:
    df_calc = df_source.copy()
    valid_acc = get_valid_acc_mask(df_calc)
    valid_ret = get_valid_ret_mask(df_calc)

    # Mask Accessibility & Retainability components on rows where Availability is 0 or empty
    df_calc["RRC_Num_Act"] = df_calc["RRC Setup SR Num"].where(valid_acc, nan_val)
    df_calc["RRC_Den_Act"] = df_calc["RRC Setup SR Denum"].where(valid_acc, nan_val)
    df_calc["ERAB_Num_Act"] = df_calc["ERAB Setup SR Num"].where(valid_acc, nan_val)
    df_calc["ERAB_Den_Act"] = df_calc["ERAB Setup SR Denum"].where(valid_acc, nan_val)
    df_calc["S1_Num_Act"] = df_calc["S1 Signaling SR Num"].where(valid_acc, nan_val)
    df_calc["S1_Den_Act"] = df_calc["S1 Signaling SR Denum"].where(valid_acc, nan_val)
    df_calc["Acc_Pct_Act"] = df_calc["Accessibility (%)"].where(valid_acc & (df_calc["Accessibility (%)"] > 0), nan_val)

    df_calc["Ret_Num_Act"] = df_calc["Retainability Num"].where(valid_ret, nan_val)
    df_calc["Ret_Den_Act"] = df_calc["Retainability Denum"].where(valid_ret, nan_val)
    df_calc["Ret_Pct_Act"] = df_calc["Retainability (%)"].where(valid_ret & (df_calc["Retainability (%)"] > 0), nan_val)

    for z_col in [
        "User Throughput DL (Mbps)",
        "Cell Throughput DL (Mbps)",
        "DL PRB Utilization (%)",
        "UL PRB Utilization (%)",
        "Raw_Avg_CQI",
        "Good CQI (%)",
        "Max Active User",
    ]:
        if z_col in df_calc.columns:
            df_calc[f"{z_col}_Zero"] = df_calc[z_col].fillna(0.0)

    summary = (
        df_calc.groupby(
            ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"],
            as_index=False,
            observed=True,
        )
        .agg(
            Total_Days=("Date_Parsed", "nunique"),
            Total_Rows=("Date_Parsed", "count"),
            Avail_Num=("Availability Num", "sum"),
            Avail_Denum=("Availability Denum", "sum"),
            RRC_Num=("RRC_Num_Act", "sum"),
            RRC_Den=("RRC_Den_Act", "sum"),
            ERAB_Num=("ERAB_Num_Act", "sum"),
            ERAB_Den=("ERAB_Den_Act", "sum"),
            S1_Num=("S1_Num_Act", "sum"),
            S1_Den=("S1_Den_Act", "sum"),
            Ret_Num=("Ret_Num_Act", "sum"),
            Ret_Den=("Ret_Den_Act", "sum"),
            Access_Mean=("Acc_Pct_Act", "mean"),
            Retain_Mean=("Ret_Pct_Act", "mean"),
            Payload_GB=("Traffic/Payload (MB)", lambda x: x.fillna(0.0).sum() / 1024),
            DL_Thp_Mbps=("User Throughput DL (Mbps)_Zero", "mean"),
            DL_Cell_Thp_Mbps=("Cell Throughput DL (Mbps)_Zero", "mean"),
            DL_PRB_Util=("DL PRB Utilization (%)_Zero", "mean"),
            UL_PRB_Util=("UL PRB Utilization (%)_Zero", "mean"),
            Avg_CQI=("Raw_Avg_CQI_Zero", "mean"),
            Good_CQI=("Good CQI (%)_Zero", "mean"),
            Max_Active_User=("Max Active User_Zero", "max"),
            Down_Days=("Availability (%)", lambda x: int((x.fillna(0.0) == 0).sum())),
            Flap_Days=("Availability (%)", lambda x: int(((x > 0) & (x < 95.0)).sum())),
        )
    )

    for c_str in ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"]:
        if c_str in summary.columns:
            summary[c_str] = summary[c_str].astype(str)

    summary["Availability (%)"] = pd.to_numeric(
        summary["Avail_Num"] / summary["Avail_Denum"].replace(0, nan_val) * 100, errors="coerce"
    ).fillna(0.0).round(2)

    # Accessibility & Retainability calculated strictly from valid on-air samples (NaN if no active rows)
    summary["RRC SR (%)"] = pd.to_numeric(
        summary["RRC_Num"] / summary["RRC_Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(2)
    summary["ERAB SR (%)"] = pd.to_numeric(
        summary["ERAB_Num"] / summary["ERAB_Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(2)
    summary["S1 SR (%)"] = pd.to_numeric(
        summary["S1_Num"] / summary["S1_Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(2)

    summary["RRC Fail"] = (summary["RRC_Den"] - summary["RRC_Num"]).clip(lower=0).fillna(0).astype(int)
    summary["ERAB Fail"] = (summary["ERAB_Den"] - summary["ERAB_Num"]).clip(lower=0).fillna(0).astype(int)
    summary["S1 Fail"] = (summary["S1_Den"] - summary["S1_Num"]).clip(lower=0).fillna(0).astype(int)
    summary["ERAB Drop Count"] = (summary["Ret_Den"] - summary["Ret_Num"]).clip(lower=0).fillna(0).astype(int)

    w_acc = (
        (summary["RRC_Num"] / summary["RRC_Den"].replace(0, nan_val))
        * (summary["ERAB_Num"] / summary["ERAB_Den"].replace(0, nan_val))
        * (summary["S1_Num"] / summary["S1_Den"].replace(0, nan_val))
        * 100
    )
    summary["Accessibility (%)"] = pd.to_numeric(w_acc.fillna(summary["Access_Mean"]), errors="coerce").round(2)
    summary.loc[(summary["Availability (%)"] <= 0) | (summary["Accessibility (%)"] <= 0), "Accessibility (%)"] = nan_val

    w_ret = summary["Ret_Num"] / summary["Ret_Den"].replace(0, nan_val) * 100
    summary["Retainability (%)"] = pd.to_numeric(w_ret.fillna(summary["Retain_Mean"]), errors="coerce").round(2)
    summary.loc[(summary["Availability (%)"] <= 0) | (summary["Retainability (%)"] <= 0), "Retainability (%)"] = nan_val

    summary["eRAB Drop Rate (%)"] = (100.0 - summary["Retainability (%)"]).clip(lower=0).round(2)

    summary["Payload (GB)"] = pd.to_numeric(summary["Payload_GB"], errors="coerce").fillna(0.0).round(2)
    summary["DL Thp (Mbps)"] = pd.to_numeric(summary["DL_Thp_Mbps"], errors="coerce").fillna(0.0).round(2)
    summary["DL Cell Thp (Mbps)"] = pd.to_numeric(summary["DL_Cell_Thp_Mbps"], errors="coerce").fillna(0.0).round(2)
    summary["DL PRB (%)"] = pd.to_numeric(summary["DL_PRB_Util"], errors="coerce").fillna(0.0).round(2)
    summary["UL PRB (%)"] = pd.to_numeric(summary["UL_PRB_Util"], errors="coerce").fillna(0.0).round(2)
    summary["Avg CQI"] = pd.to_numeric(summary["Avg_CQI"], errors="coerce").fillna(0.0).round(2)
    summary["Good CQI (%)"] = pd.to_numeric(summary["Good_CQI"], errors="coerce").fillna(0.0).round(2)
    summary["Max Active User"] = pd.to_numeric(summary["Max_Active_User"], errors="coerce").fillna(0).round(0)
    summary["Prov"] = summary["Provinsi"].map(lambda p: PROV_SHORT.get(p, p))
    summary["Label"] = summary["Site ID"] + " (" + summary["Site Name"].str[:14] + ")"
    return summary


def diagnose_site_rca(row, eng_df: pd.DataFrame) -> pd.Series:
    sid = str(row["Site ID"])
    rf_geo = evaluate_rf_geometry(sid, eng_df)
    has_phys_overshoot = rf_geo.get("phys_overshoot", False)
    has_nbr_overlap = len(rf_geo.get("overlapping_nbrs", [])) > 0

    av = row["Availability (%)"] if pd.notna(row["Availability (%)"]) else 0.0
    acc = row["Accessibility (%)"] if pd.notna(row["Accessibility (%)"]) else nan_val
    ret = row["Retainability (%)"] if pd.notna(row["Retainability (%)"]) else nan_val

    rrc = row["RRC SR (%)"] if pd.notna(row["RRC SR (%)"]) else 100.0
    erab = row["ERAB SR (%)"] if pd.notna(row["ERAB SR (%)"]) else 100.0
    s1 = row["S1 SR (%)"] if pd.notna(row["S1 SR (%)"]) else 100.0

    dl_prb = row["DL PRB (%)"] if pd.notna(row["DL PRB (%)"]) else 0.0
    ul_prb = row["UL PRB (%)"] if pd.notna(row["UL PRB (%)"]) else 0.0
    good_cqi = row["Good CQI (%)"] if pd.notna(row["Good CQI (%)"]) else 100.0
    users = row["Max Active User"] if pd.notna(row["Max Active User"]) else 0.0
    down_d = int(row["Down_Days"])
    flap_d = int(row["Flap_Days"])
    tot_d = max(int(row["Total_Days"]), 1)

    comp_map = {"RRC Setup SR": rrc, "E-RAB Setup SR": erab, "S1 Signaling SR": s1}
    weakest_acc_comp = min(comp_map, key=comp_map.get)
    weakest_acc_val = comp_map[weakest_acc_comp]

    if pd.isna(acc) or av <= 0:
        acc_rca = "Excluded (Full Sitedown / No Active Data)"
        acc_action = "Pulihkan Availability site terlebih dahulu sebelum evaluasi Accessibility"
    elif acc >= 95.0:
        acc_rca = "Normal (>= 95%)"
        acc_action = (
            "Normal (>=95%), namun disarankan RET down-tilt 1°–2° untuk cegah overshoot ke neighbor"
            if has_phys_overshoot
            else "Maintain parameter & monitoring"
        )
    else:
        if weakest_acc_comp == "S1 Signaling SR" or (s1 < 98.0 and s1 <= erab):
            acc_rca = "Satellite / S1 Backhaul Instability (Jitter / Packet Loss)"
            acc_action = "Cek latency/packet loss VSAT & S1-MME link stability"
        elif dl_prb >= 70.0 or users >= 60:
            acc_rca = f"Traffic & PRB Congestion ({weakest_acc_comp} Drop)"
            acc_action = "Optimasi admission control, load balancing & cek kapasitas PRB"
        elif has_phys_overshoot or has_nbr_overlap or good_cqi < 75.0 or ul_prb >= 50.0:
            acc_rca = f"Overshoot / Surrounding Overlap ({weakest_acc_comp} = {weakest_acc_val:.2f}%)"
            acc_action = (
                "Prioritas: Adjust RET down-tilt 1°–3° untuk batasi spillover ke surrounding site; "
                "sekunder: audit timer T300/T302 FiberHome"
            )
        elif av < 98.0:
            acc_rca = f"Cell Availability Flap / Node Reset ({weakest_acc_comp} Drop)"
            acc_action = "Cek alarm power/solar & log reboot eNodeB saat jam drop"
        else:
            acc_rca = f"RRC / Radio Setup Failure ({weakest_acc_comp} = {weakest_acc_val:.2f}%)"
            acc_action = (
                "Prioritas: Evaluasi RET down-tilt (cegah sporadic distant UE capture) & "
                "audit timer T300/T302 / trace cause code FiberHome"
            )

    if pd.isna(ret) or av <= 0:
        ret_rca = "Excluded (Full Sitedown / No Active Data)"
        ret_action = "Pulihkan Availability site terlebih dahulu sebelum evaluasi Retainability"
    elif ret >= 95.0:
        ret_rca = "Normal (>= 95%)"
        ret_action = "Maintain parameter & monitoring"
    else:
        if s1 < 98.5:
            ret_rca = "Satellite / S1 Link Drop (Transport Release)"
            ret_action = "Periksa link satelit (rain fade / modem reset) & S1 path"
        elif has_phys_overshoot or has_nbr_overlap or good_cqi < 75.0 or ul_prb >= 50.0:
            ret_rca = "Radio Link Failure (Overshoot / Surrounding Overlap / Poor CQI)"
            ret_action = "Prioritas: Adjust RET down-tilt (G-Net Tilt) & cek handover margin ke neighbor; sekunder: RLF timer T310/N310"
        elif dl_prb >= 70.0 or users >= 60:
            ret_rca = "High Load / Resource Pre-emption Drop"
            ret_action = "Evaluasi QoS pre-emption & kapasitas user aktif"
        elif av < 98.0 and (down_d > 0 or flap_d > 0):
            ret_rca = "Abrupt Cell Outage / Power Reset (Session Terputus)"
            ret_action = "Investigasi kestabilan power supply / rectifier / VSAT modem"
        else:
            ret_rca = f"Abnormal Radio Release (eRAB Drop {100-ret:.2f}%)"
            ret_action = "Cek top release cause counter (Radio vs Transport vs OM) & evaluasi RET tilt"

    if av == 0:
        avail_rca = f"Full Sitedown ({down_d}/{tot_d} Hari Down Total)"
        avail_action = "Prioritas dispatch FLM: cek power/solar, baterai & perangkat modem/RRU"
    elif av < 95.0:
        if down_d > 0:
            avail_rca = f"Partial Outage ({down_d} Hari Down + {flap_d} Hari Flap)"
            avail_action = "Investigasi historis outage & kestabilan sistem daya/transmisi"
        else:
            avail_rca = f"Intermittent Flap ({flap_d} Hari < 95%, Tanpa Full Down)"
            avail_action = "Cek fluktuasi link satelit / transmisi MW & tegangan baterai malam hari"
    else:
        avail_rca = "Normal (>= 95%)"
        avail_action = "Normal"

    return pd.Series(
        {
            "Weakest Acc Comp": weakest_acc_comp,
            "Accessibility RCA": acc_rca,
            "Accessibility Action": acc_action,
            "Retainability RCA": ret_rca,
            "Retainability Action": ret_action,
            "Availability RCA": avail_rca,
            "Availability Action": avail_action,
        }
    )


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
for col_m in site_meta_df.columns:
    site_meta_df[col_m] = site_meta_df[col_m].astype(str)

# ---------------------------------------------------------
# 7. MAIN NAVIGATION TABS
# ---------------------------------------------------------
tab_prov, tab_site, tab_analisa = st.tabs(
    ["🗺️ Dashboard Provinsi & SLA", "📡 Site-Level KPI Monitor", "🧠 Analisa KPI & Root Cause"]
)

# =========================================================
# TAB 1: DASHBOARD PROVINSI & SLA
# =========================================================
with tab_prov:
    avail_months_sorted = (
        filtered_df[["Month_Period", "Month_Label"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Month_Period", ascending=False)
    )
    month_list_desc = avail_months_sorted["Month_Label"].astype(str).tolist()

    avail_weeks_sorted = (
        filtered_df[["Week_Period", "Week_Label", "Week_Short"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Week_Period", ascending=False)
    )
    week_list_desc = avail_weeks_sorted["Week_Label"].astype(str).tolist()

    min_d_prov = filtered_df["Date_Parsed"].min().date()
    max_d_prov = filtered_df["Date_Parsed"].max().date()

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
            focus_df = filtered_df[filtered_df["Month_Label"].astype(str) == focus_month].copy()
            focus_badge_label = focus_month
            file_tag = focus_month.replace(" ", "_")

            curr_idx = month_list_desc.index(focus_month)
            prev_month_label = month_list_desc[curr_idx + 1] if curr_idx + 1 < len(month_list_desc) else None
            if prev_month_label:
                prev_df = filtered_df[filtered_df["Month_Label"].astype(str) == prev_month_label].copy()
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

            focus_df = filtered_df[filtered_df["Week_Label"].astype(str).isin(selected_weeks)].copy()
            selected_week_periods = sorted(
                avail_weeks_sorted[avail_weeks_sorted["Week_Label"].astype(str).isin(selected_weeks)]["Week_Period"].tolist()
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

    st.markdown('<div id="report-capture-start"></div>', unsafe_allow_html=True)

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

    # Exclude sites with Availability == 0 or empty/0 Accessibility & Retainability
    df_sitedown_contrib = focus_site_sum[focus_site_sum["Availability (%)"] == 0].sort_values(
        ["Down_Days", "Site ID"], ascending=[False, True]
    )
    df_avail_contrib = focus_site_sum[focus_site_sum["Availability (%)"] < sla_threshold].sort_values(
        "Availability (%)", ascending=True
    )
    df_access_contrib = focus_site_sum[
        (focus_site_sum["Availability (%)"] > 0)
        & (focus_site_sum["Accessibility (%)"].notna())
        & (focus_site_sum["Accessibility (%)"] > 0)
        & (focus_site_sum["Accessibility (%)"] < sla_threshold)
    ].sort_values("Accessibility (%)", ascending=True)
    df_retain_contrib = focus_site_sum[
        (focus_site_sum["Availability (%)"] > 0)
        & (focus_site_sum["Retainability (%)"].notna())
        & (focus_site_sum["Retainability (%)"] > 0)
        & (focus_site_sum["Retainability (%)"] < sla_threshold)
    ].sort_values("Retainability (%)", ascending=True)

    sitedown_curr = len(df_sitedown_contrib)
    avail_breach_curr = len(df_avail_contrib)
    access_breach_curr = len(df_access_contrib)
    retain_breach_curr = len(df_retain_contrib)

    if prev_compare_label and not prev_df.empty:
        prev_site_sum = build_site_summary(prev_df)

        sitedown_prev = int((prev_site_sum["Availability (%)"] == 0).sum())
        avail_breach_prev = int((prev_site_sum["Availability (%)"] < sla_threshold).sum())
        access_breach_prev = int(
            (
                (prev_site_sum["Availability (%)"] > 0)
                & (prev_site_sum["Accessibility (%)"].notna())
                & (prev_site_sum["Accessibility (%)"] > 0)
                & (prev_site_sum["Accessibility (%)"] < sla_threshold)
            ).sum()
        )
        retain_breach_prev = int(
            (
                (prev_site_sum["Availability (%)"] > 0)
                & (prev_site_sum["Retainability (%)"].notna())
                & (prev_site_sum["Retainability (%)"] > 0)
                & (prev_site_sum["Retainability (%)"] < sla_threshold)
            ).sum()
        )

        down_delta_str, down_delta_col = format_period_delta(sitedown_curr, sitedown_prev, prev_compare_label)
        avail_delta_str, avail_delta_col = format_period_delta(avail_breach_curr, avail_breach_prev, prev_compare_label)
        access_delta_str, access_delta_col = format_period_delta(access_breach_curr, access_breach_prev, prev_compare_label)
        retain_delta_str, retain_delta_col = format_period_delta(retain_breach_curr, retain_breach_prev, prev_compare_label)
    else:
        down_delta_str, down_delta_col = "Periode awal data", "off"
        avail_delta_str, avail_delta_col = f"dari {len(focus_site_sum)} site aktif", "off"
        access_delta_str, access_delta_col = f"dari {len(focus_site_sum)} site aktif", "off"
        retain_delta_str, retain_delta_col = f"dari {len(focus_site_sum)} site aktif", "off"

    export_base_cols = [
        "Provinsi", "Kab/Kota", "Site ID", "Site ID Opsel", "Site Name",
        "Status", "Satellite/MW Brand", "Total_Days", "Down_Days",
        "Availability (%)", "Accessibility (%)", "RRC SR (%)", "ERAB SR (%)", "S1 SR (%)",
        "Retainability (%)", "eRAB Drop Rate (%)", "Payload (GB)", "DL PRB (%)", "Good CQI (%)", "Max Active User",
    ]

    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        st.metric(
            label=f"🔴 Sitedown (Full Period) — {focus_badge_label}",
            value=f"{sitedown_curr} Site",
            delta=down_delta_str,
            delta_color=down_delta_col,
        )
        st.download_button(
            f"📥 Download Site List ({sitedown_curr})",
            data=df_sitedown_contrib[export_base_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"sitedown_sites_{file_tag}.csv",
            mime="text/csv",
            disabled=(sitedown_curr == 0),
            key="dl_sc_sitedown",
        )
    with sc2:
        st.metric(
            label=f"⚠️ SLA Availability < {sla_threshold:.0f}% — {focus_badge_label}",
            value=f"{avail_breach_curr} Site",
            delta=avail_delta_str,
            delta_color=avail_delta_col,
        )
        st.download_button(
            f"📥 Download Site List ({avail_breach_curr})",
            data=df_avail_contrib[export_base_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"sla_avail_breach_{file_tag}.csv",
            mime="text/csv",
            disabled=(avail_breach_curr == 0),
            key="dl_sc_avail",
        )
    with sc3:
        st.metric(
            label=f"📶 SLA Accessibility < {sla_threshold:.0f}% — {focus_badge_label}",
            value=f"{access_breach_curr} Site",
            delta=access_delta_str,
            delta_color=access_delta_col,
        )
        st.download_button(
            f"📥 Download Site List ({access_breach_curr})",
            data=df_access_contrib[export_base_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"sla_access_breach_{file_tag}.csv",
            mime="text/csv",
            disabled=(access_breach_curr == 0),
            key="dl_sc_access",
        )
    with sc4:
        st.metric(
            label=f"🔗 SLA Retainability < {sla_threshold:.0f}% — {focus_badge_label}",
            value=f"{retain_breach_curr} Site",
            delta=retain_delta_str,
            delta_color=retain_delta_col,
        )
        st.download_button(
            f"📥 Download Site List ({retain_breach_curr})",
            data=df_retain_contrib[export_base_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"sla_retain_breach_{file_tag}.csv",
            mime="text/csv",
            disabled=(retain_breach_curr == 0),
            key="dl_sc_retain",
        )

    col_p_left, col_p_mid, col_p_right = st.columns([1.05, 1.15, 1.30])

    with col_p_left:
        with st.container(border=True):
            bar_source_df = daily_scope_df if not daily_scope_df.empty else filtered_df
            if period_mode == "Monthly":
                st.markdown("<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>📊 Availability — Monthly</div>", unsafe_allow_html=True)
                p_bar = (
                    bar_source_df.groupby(["Month_Period", "Month_Label"], as_index=False, observed=True)
                    .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                    .sort_values("Month_Period")
                )
                p_bar["X_Lbl"] = p_bar["Month_Period"].dt.strftime("%b")
            else:
                st.markdown("<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>📊 Availability — Weekly (Min–Sab)</div>", unsafe_allow_html=True)
                p_bar = (
                    bar_source_df.groupby(["Week_Period", "Week_Short"], as_index=False, observed=True)
                    .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                    .sort_values("Week_Period")
                )
                p_bar["X_Lbl"] = p_bar["Week_Short"].astype(str)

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

    with col_p_mid:
        with st.container(border=True):
            st.markdown(
                f"<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>🗺️ Availability {map_granularity} — {focus_badge_label}</div>",
                unsafe_allow_html=True,
            )

            if map_granularity == "Provinsi":
                map_df = (
                    focus_df.groupby("Provinsi", as_index=False, observed=True)
                    .agg(
                        Total_Site=("Site ID", "nunique"),
                        Num=("Availability Num", "sum"),
                        Den=("Availability Denum", "sum"),
                    )
                )
                map_df["Provinsi"] = map_df["Provinsi"].astype(str)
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
                    focus_df.groupby(["Provinsi", "Kab/Kota"], as_index=False, observed=True)
                    .agg(
                        Total_Site=("Site ID", "nunique"),
                        Num=("Availability Num", "sum"),
                        Den=("Availability Denum", "sum"),
                    )
                )
                map_df["Provinsi"] = map_df["Provinsi"].astype(str)
                map_df["Kab/Kota"] = map_df["Kab/Kota"].astype(str)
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
                focus_df.groupby("Provinsi", as_index=False, observed=True)
                .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
            )
            prov_rank["Provinsi"] = prov_rank["Provinsi"].astype(str)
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

    with col_p_right:
        with st.container(border=True):
            worst_avail_tab1 = df_avail_contrib.copy()
            wa_h1, wa_h2 = st.columns([3.6, 1])
            with wa_h1:
                st.markdown(
                    f"<div style='font-size:0.82rem;font-weight:700;padding-top:3px;'>🚨 Worst Availability — {focus_badge_label} (< {sla_threshold:.0f}% SLA: {len(worst_avail_tab1)} Site)</div>",
                    unsafe_allow_html=True,
                )
            with wa_h2:
                st.download_button(
                    "CSV",
                    data=worst_avail_tab1[export_base_cols].to_csv(index=False).encode("utf-8"),
                    file_name=f"worst_availability_{file_tag}.csv",
                    mime="text/csv",
                    key="dl_tab1_worst_avail",
                )
            st.markdown(render_worst_avail_html(worst_avail_tab1, height_px=448), unsafe_allow_html=True)

    prov_daily = (
        daily_scope_df.groupby(["Date_Parsed", "Provinsi"], as_index=False, observed=True)
        .agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
        .sort_values("Date_Parsed")
    )
    prov_daily["Provinsi"] = prov_daily["Provinsi"].astype(str)
    prov_daily["Avail (%)"] = pd.to_numeric(
        prov_daily["Num"] / prov_daily["Den"].replace(0, nan_val) * 100, errors="coerce"
    ).round(3)

    alita_daily = (
        daily_scope_df.groupby("Date_Parsed", as_index=False, observed=True)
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

    st.markdown('<div id="report-capture-end"></div>', unsafe_allow_html=True)


# =========================================================
# TAB 2: SITE-LEVEL KPI MONITOR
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
            site_df = date_filtered_df[date_filtered_df["Site ID"].astype(str) == chosen_site_id].copy()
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

    st.markdown('<div id="site-capture-start"></div>', unsafe_allow_html=True)

    st.markdown(
        render_collab_banner("SITE-LEVEL KPI PERFORMANCE MONITOR — PAKET 6", site_banner_meta),
        unsafe_allow_html=True,
    )

    st.info(f"**Scope Grafik KPI:** {scope_title}")

    # Scoreboard calculations: Accessibility & Retainability exclude empty/0 rows (only rows where Availability > 0)
    s_avail = (site_df["Availability Num"].sum() / max(site_df["Availability Denum"].sum(), 1)) * 100

    acc_active_df = site_df[get_valid_acc_mask(site_df)]
    if not acc_active_df.empty and acc_active_df["RRC Setup SR Denum"].sum() > 0:
        s_rrc = acc_active_df["RRC Setup SR Num"].sum() / max(acc_active_df["RRC Setup SR Denum"].sum(), 1)
        s_erab = acc_active_df["ERAB Setup SR Num"].sum() / max(acc_active_df["ERAB Setup SR Denum"].sum(), 1)
        s_s1 = acc_active_df["S1 Signaling SR Num"].sum() / max(acc_active_df["S1 Signaling SR Denum"].sum(), 1)
        s_access = (s_rrc * s_erab * s_s1) * 100
        acc_card_str = f"{s_access:.2f}%"
    elif not acc_active_df.empty and acc_active_df["Accessibility (%)"].notna().any():
        acc_card_str = f"{acc_active_df['Accessibility (%)'].mean():.2f}%"
    else:
        acc_card_str = "N/A"

    ret_active_df = site_df[get_valid_ret_mask(site_df)]
    if not ret_active_df.empty and ret_active_df["Retainability Denum"].sum() > 0:
        s_retain = (ret_active_df["Retainability Num"].sum() / max(ret_active_df["Retainability Denum"].sum(), 1)) * 100
        ret_card_str = f"{s_retain:.2f}%"
    elif not ret_active_df.empty and ret_active_df["Retainability (%)"].notna().any():
        ret_card_str = f"{ret_active_df['Retainability (%)'].mean():.2f}%"
    else:
        ret_card_str = "N/A"

    s_payload_gb = site_df["Traffic/Payload (MB)"].fillna(0.0).sum() / 1024
    s_dl_usr_thp = site_df["User Throughput DL (Mbps)"].fillna(0.0).mean()
    s_dl_cell_thp = site_df["Cell Throughput DL (Mbps)"].fillna(0.0).mean()
    s_dl_prb = site_df["DL PRB Utilization (%)"].fillna(0.0).mean()
    s_max_users = site_df["Max Active User"].fillna(0).max()

    if site_df["Raw_Avg_CQI"].notna().any():
        cqi_card_label = "Avg CQI (Score)"
        s_cqi_val = site_df["Raw_Avg_CQI"].fillna(0.0).mean()
        cqi_card_str = f"{s_cqi_val:.2f}"
    else:
        cqi_card_label = "Good CQI (%)"
        s_cqi_val = site_df["Good CQI (%)"].fillna(0.0).mean()
        cqi_card_str = f"{s_cqi_val:.1f}%"

    k1, k2, k3, k4, k5, k6, k7, k8, k9 = st.columns(9)
    k1.metric("Availability (%)", f"{s_avail:.2f}%")
    k2.metric("Accessibility (%)", acc_card_str)
    k3.metric("Retainability (%)", ret_card_str)
    k4.metric("Total Payload (GB)", f"{s_payload_gb:,.1f} GB")
    k5.metric("DL User Thp (Mbps)", f"{s_dl_usr_thp:.2f} Mbps")
    k6.metric("DL Cell Thp (Mbps)", f"{s_dl_cell_thp:.2f} Mbps")
    k7.metric("DL PRB Util (%)", f"{s_dl_prb:.1f}%")
    k8.metric(cqi_card_label, cqi_card_str)
    k9.metric("Max Active User (User)", f"{int(s_max_users):,}")

    st.markdown("")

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

    valid_acc_chart = get_valid_acc_mask(site_df)
    valid_ret_chart = get_valid_ret_mask(site_df)

    site_df["RRC_Num_Chart"] = site_df["RRC Setup SR Num"].where(valid_acc_chart, nan_val)
    site_df["RRC_Den_Chart"] = site_df["RRC Setup SR Denum"].where(valid_acc_chart, nan_val)
    site_df["ERAB_Num_Chart"] = site_df["ERAB Setup SR Num"].where(valid_acc_chart, nan_val)
    site_df["ERAB_Den_Chart"] = site_df["ERAB Setup SR Denum"].where(valid_acc_chart, nan_val)
    site_df["S1_Num_Chart"] = site_df["S1 Signaling SR Num"].where(valid_acc_chart, nan_val)
    site_df["S1_Den_Chart"] = site_df["S1 Signaling SR Denum"].where(valid_acc_chart, nan_val)

    site_df["Ret_Num_Chart"] = site_df["Retainability Num"].where(valid_ret_chart, nan_val)
    site_df["Ret_Den_Chart"] = site_df["Retainability Denum"].where(valid_ret_chart, nan_val)

    site_df["Max_User_Zero"] = site_df["Max Active User"].fillna(0)
    site_df["DL_PRB_Zero"] = site_df["DL PRB Utilization (%)"].fillna(0.0)
    site_df["UL_PRB_Zero"] = site_df["UL PRB Utilization (%)"].fillna(0.0)
    site_df["Cell_DL_Zero"] = site_df["Cell Throughput DL (Mbps)"].fillna(0.0)
    site_df["User_DL_Zero"] = site_df["User Throughput DL (Mbps)"].fillna(0.0)

    ts_df = (
        site_df.groupby(["Time_Sort", "Time_Label"], as_index=False, observed=True)
        .agg(
            Avail_Num=("Availability Num", "sum"),
            Avail_Den=("Availability Denum", "sum"),
            RRC_Num=("RRC_Num_Chart", "sum"),
            RRC_Den=("RRC_Den_Chart", "sum"),
            ERAB_Num=("ERAB_Num_Chart", "sum"),
            ERAB_Den=("ERAB_Den_Chart", "sum"),
            S1_Num=("S1_Num_Chart", "sum"),
            S1_Den=("S1_Den_Chart", "sum"),
            Ret_Num=("Ret_Num_Chart", "sum"),
            Ret_Den=("Ret_Den_Chart", "sum"),
            Max_Active_User=("Max_User_Zero", "max"),
            Total_Payload_GB=("Traffic/Payload (MB)", lambda x: x.fillna(0.0).sum() / 1024),
            DL_PRB=("DL_PRB_Zero", "mean"),
            Cell_DL_Thp=("Cell_DL_Zero", "mean"),
            User_DL_Thp=("User_DL_Zero", "mean"),
            UL_PRB=("UL_PRB_Zero", "mean"),
        )
        .sort_values("Time_Sort")
    )

    ts_df["Availability (%)"] = pd.to_numeric(
        ts_df["Avail_Num"] / ts_df["Avail_Den"].replace(0, nan_val) * 100, errors="coerce"
    ).fillna(0.0).round(2)

    rrc_t = ts_df["RRC_Num"] / ts_df["RRC_Den"].replace(0, nan_val)
    erab_t = ts_df["ERAB_Num"] / ts_df["ERAB_Den"].replace(0, nan_val)
    s1_t = ts_df["S1_Num"] / ts_df["S1_Den"].replace(0, nan_val)
    ts_df["Accessibility (%)"] = pd.to_numeric(
        rrc_t * erab_t * s1_t * 100, errors="coerce"
    ).fillna(0.0).round(3)

    ts_df["Retainability (%)"] = pd.to_numeric(
        ts_df["Ret_Num"] / ts_df["Ret_Den"].replace(0, nan_val) * 100, errors="coerce"
    ).fillna(0.0).round(3)

    ts_df["Max_Active_User"] = pd.to_numeric(ts_df["Max_Active_User"], errors="coerce").fillna(0)
    ts_df["Total Payload (GB)"] = pd.to_numeric(ts_df["Total_Payload_GB"], errors="coerce").fillna(0.0).round(2)
    ts_df["DL PRB (%)"] = pd.to_numeric(ts_df["DL_PRB"], errors="coerce").fillna(0.0).round(2)
    ts_df["UL PRB (%)"] = pd.to_numeric(ts_df["UL_PRB"], errors="coerce").fillna(0.0).round(2)
    ts_df["Cell_DL_Thp_Plot"] = pd.to_numeric(ts_df["Cell_DL_Thp"], errors="coerce").fillna(0.0).round(2)
    ts_df["User_DL_Thp_Plot"] = pd.to_numeric(ts_df["User_DL_Thp"], errors="coerce").fillna(0.0).round(2)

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
                    connectgaps=True,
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
        render_kpi_chart(ts_df, "Cell_DL_Thp_Plot", f"Avg of Cell DL Thp (Mbps) - {chart_suffix}", "line", y_fmt=".2f")
    with r3c2:
        render_kpi_chart(ts_df, "User_DL_Thp_Plot", f"Avg of User DL Thp (Mbps) - {chart_suffix}", "line", y_fmt=".2f")
    with r3c3:
        render_kpi_chart(ts_df, "UL PRB (%)", f"Avg of UL PRB Utilization (%) - {chart_suffix}", "line", y_fmt=".2f")

    st.markdown('<div id="site-capture-end"></div>', unsafe_allow_html=True)

    st.divider()

    st.subheader("🏅 Site Performance Ranking (Top 10 & Worst 10)")

    rk_ctrl1, rk_ctrl2, rk_ctrl3 = st.columns([1.2, 1, 1.4])

    cqi_rank_col = "Avg CQI" if HAS_TRUE_AVG_CQI else "Good CQI (%)"
    rank_metric_options = [
        "Payload (GB)",
        "DL PRB (%)",
        "DL Thp (Mbps)",
        "DL Cell Thp (Mbps)",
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


# =========================================================
# TAB 3: ANALISA KPI, TIMING ADVANCE & G-NET TILT COVERAGE SIMULATOR
# =========================================================
with tab_analisa:
    an_months_sorted = (
        filtered_df[["Month_Period", "Month_Label"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Month_Period", ascending=False)
    )
    an_month_list = an_months_sorted["Month_Label"].astype(str).tolist()

    an_weeks_sorted = (
        filtered_df[["Week_Period", "Week_Label"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Week_Period", ascending=False)
    )
    an_week_list = an_weeks_sorted["Week_Label"].astype(str).tolist()

    min_d_an = filtered_df["Date_Parsed"].min().date()
    max_d_an = filtered_df["Date_Parsed"].max().date()

    with st.container(border=True):
        ac1, ac2, ac3, ac4, ac5 = st.columns([0.85, 1.25, 1.05, 1.45, 0.72])
        with ac1:
            an_mode = st.radio(
                "⏱️ Mode Periode:",
                ["Monthly", "Weekly", "Custom Date"],
                horizontal=True,
                key="an_period_mode",
            )

        if an_mode == "Monthly":
            with ac2:
                an_sel_month = st.selectbox("📅 Bulan Analisa:", an_month_list, index=0, key="an_month_sel")
            an_df = filtered_df[filtered_df["Month_Label"].astype(str) == an_sel_month].copy()
            an_period_lbl = an_sel_month
        elif an_mode == "Weekly":
            with ac2:
                an_sel_weeks = st.multiselect(
                    "📅 Pilih Week:",
                    an_week_list,
                    default=[an_week_list[0]] if an_week_list else [],
                    key="an_week_sel",
                )
            if not an_sel_weeks:
                st.info("Pilih minimal 1 minggu untuk dianalisa.")
                st.stop()
            an_df = filtered_df[filtered_df["Week_Label"].astype(str).isin(an_sel_weeks)].copy()
            an_period_lbl = ", ".join(an_sel_weeks) if len(an_sel_weeks) <= 2 else f"{len(an_sel_weeks)} Weeks"
        else:
            with ac2:
                an_custom_range = st.date_input(
                    "📅 Rentang Tanggal (KPI & TA):",
                    value=(min_d_an, max_d_an),
                    min_value=min_d_an,
                    max_value=max_d_an,
                    key="an_custom_dates",
                )
            if isinstance(an_custom_range, (tuple, list)) and len(an_custom_range) == 2:
                c_s, c_e = an_custom_range[0], an_custom_range[1]
            elif isinstance(an_custom_range, (tuple, list)) and len(an_custom_range) == 1:
                c_s = c_e = an_custom_range[0]
            else:
                c_s = c_e = an_custom_range
            an_df = filtered_df[
                (filtered_df["Date_Parsed"].dt.date >= c_s)
                & (filtered_df["Date_Parsed"].dt.date <= c_e)
            ].copy()
            an_period_lbl = f"{c_s.strftime('%d %b %Y')} – {c_e.strftime('%d %b %Y')}"

        if an_df.empty:
            st.warning("Tidak ada data pada periode analisa tersebut.")
            st.stop()

        an_start_date = an_df["Date_Parsed"].min().date()
        an_end_date = an_df["Date_Parsed"].max().date()

        with ac3:
            an_category = st.selectbox(
                "📊 Filter Kategori:",
                ["All Categories", "Availability", "Accessibility", "Retainability"],
                index=0,
                key="an_category_sel",
            )

        with ac4:
            an_site_options = ["ALL SITES (Network Overview)"] + sorted(
                (site_meta_df["Site ID"] + " | " + site_meta_df["Site ID Opsel"] + " - " + site_meta_df["Site Name"]).tolist()
            )
            an_selected_site = st.selectbox(
                "🎯 Filter Site Level:",
                an_site_options,
                index=0,
                key="an_site_level_sel",
            )

        an_tag = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in an_period_lbl)
        with ac5:
            render_capture_button("KPI_RCA_Analysis", an_tag, "rca-capture-start", "rca-capture-end")

    rca_sites = build_site_summary(an_df)
    rca_diag_cols = rca_sites.apply(lambda r: diagnose_site_rca(r, engpar_df), axis=1)
    rca_sites = pd.concat([rca_sites, rca_diag_cols], axis=1)

    st.markdown('<div id="rca-capture-start"></div>', unsafe_allow_html=True)

    # =====================================================
    # MODE A: SPECIFIC SITE-LEVEL DEEP DIAGNOSTIC + TA + G-NET TILT COVERAGE
    # =====================================================
    if an_selected_site != "ALL SITES (Network Overview)":
        sel_sid = an_selected_site.split(" | ")[0].strip()
        site_row_df = rca_sites[rca_sites["Site ID"] == sel_sid]
        if site_row_df.empty:
            st.warning(f"Site `{sel_sid}` tidak memiliki record pada periode {an_period_lbl}.")
            st.stop()

        s_rec = site_row_df.iloc[0]
        s_daily_df = an_df[an_df["Site ID"].astype(str) == sel_sid].sort_values("Date_Parsed").copy()
        s_daily_df["Availability (%)"] = s_daily_df["Availability (%)"].fillna(0.0)
        s_daily_df["Accessibility (%)"] = s_daily_df["Accessibility (%)"].fillna(0.0)
        s_daily_df["Retainability (%)"] = s_daily_df["Retainability (%)"].fillna(0.0)

        s_ta_df = load_ta_for_site_and_range(sel_sid, an_start_date, an_end_date, ta_file_sig, CACHE_VERSION)
        ta_stats = compute_ta_summary_for_site(s_ta_df)
        rf_geo = evaluate_rf_geometry(sel_sid, engpar_df)
        has_engpar = rf_geo.get("has_engpar", False)

        site_rca_meta = (
            f"Site: <b>{html.escape(sel_sid)} ({html.escape(str(s_rec['Site ID Opsel']))}) — {html.escape(str(s_rec['Site Name']))}</b> &nbsp;|&nbsp; "
            f"Periode: <b>{html.escape(an_period_lbl)}</b> ({an_start_date.strftime('%d %b')} – {an_end_date.strftime('%d %b %Y')}) &nbsp;|&nbsp; "
            f"Kategori Fokus: <b>{html.escape(an_category)}</b>"
        )
        st.markdown(
            render_collab_banner(f"SITE-LEVEL DEEP ROOT CAUSE & RF COVERAGE ANALYSIS — {sel_sid}", site_rca_meta),
            unsafe_allow_html=True,
        )

        has_acc_val = pd.notna(s_rec["Accessibility (%)"]) and s_rec["Accessibility (%)"] > 0
        has_ret_val = pd.notna(s_rec["Retainability (%)"]) and s_rec["Retainability (%)"] > 0

        acc_disp = f"{s_rec['Accessibility (%)']:.2f}%" if has_acc_val else "N/A"
        acc_sub = f"RRC:{s_rec['RRC SR (%)']:.1f}% | ERAB:{s_rec['ERAB SR (%)']:.1f}%" if has_acc_val else "No active data"
        ret_disp = f"{s_rec['Retainability (%)']:.2f}%" if has_ret_val else "N/A"
        ret_sub = f"eRAB Drop: {s_rec['eRAB Drop Rate (%)']:.2f}%" if has_ret_val else "No active data"
        s1_disp = f"{s_rec['S1 SR (%)']:.2f}%" if pd.notna(s_rec["S1 SR (%)"]) and s_rec["S1 SR (%)"] > 0 else "N/A"

        # 1. KPI & RF Scorecards (100% inline with Tab 2 Scoreboard)
        m1, m2, m3, m4, m5, m6, m7, m8 = st.columns(8)
        m1.metric("Availability (%)", f"{s_rec['Availability (%)']:.2f}%", f"Down: {int(s_rec['Down_Days'])} hr | Flap: {int(s_rec['Flap_Days'])} hr", delta_color="off")
        m2.metric("Accessibility (%)", acc_disp, acc_sub, delta_color="off")
        m3.metric("Retainability (%)", ret_disp, ret_sub, delta_color="off")
        m4.metric("S1 Signaling SR (%)", s1_disp, f"S1 Fail: {int(s_rec['S1 Fail']):,}", delta_color="off")
        m5.metric("Good CQI (%)", f"{s_rec['Good CQI (%)']:.1f}%", f"DL PRB: {s_rec['DL PRB (%)']:.1f}%", delta_color="off")
        m6.metric("Max Active User", f"{int(s_rec['Max Active User']):,}", f"Payload: {s_rec['Payload (GB)']:.1f} GB", delta_color="off")
        if ta_stats:
            m7.metric("TA P90 / Far (>3.9km)", f"~{ta_stats['p90_km']:.1f} km", f"Far Share: {ta_stats['far_pct']:.1f}%", delta_color="off")
        else:
            m7.metric("TA P90 / Far", "N/A", "Data TA belum tersedia", delta_color="off")

        if has_engpar:
            eng_rec = rf_geo["rec"]
            h_ant_val = rf_geo["h_ant"]
            az_list = rf_geo["az_list"]
            mt_list = rf_geo["mt_list"]
            et_list = rf_geo["et_list"]
            vbw_val = rf_geo["vbw"]
            hbw_val = rf_geo["hbw"]
            lte_band_str = rf_geo["lte_band"]
            az_str = str(eng_rec.get("Azimuth", "-"))
            mt_str = str(eng_rec.get("M Tilt", "-"))
            et_str = str(eng_rec.get("E Tilt", "-"))
            m8.metric("Antena H / Azimuth", f"{h_ant_val:.0f}m | {az_str}°", f"M-Tilt:{mt_str}° | RET:{et_str}°", delta_color="off")
        else:
            eng_rec = None
            h_ant_val, az_list, mt_list, et_list, vbw_val, hbw_val = 30.0, [0.0], [0.0], [0.0], 7.6, 118.0
            lte_band_str = "LTE 900"
            m8.metric("Engpar RF", "N/A", "Site belum ada di Engpar", delta_color="off")

        # 2. Multi-Factor Automated Diagnostic Findings
        findings_html = []
        far_ta = ta_stats["far_pct"] if ta_stats else 0.0
        ext_ta = ta_stats["extreme_far_pct"] if ta_stats else 0.0
        nearest_nbr = rf_geo.get("nearest_nbr") if has_engpar else None
        overlapping_nbrs = rf_geo.get("overlapping_nbrs", []) if has_engpar else []

        if has_engpar and (rf_geo["phys_overshoot"] or far_ta >= 15.0 or ext_ta >= 5.0):
            ov_badge = "<span class='badge-crit'>TERDETEKSI OVERSHOOT</span>"
            nbr_cmp_txt = (
                f"Jarak Main Lobe teoritis <b>{rf_geo['main_lobe_km']:.2f} km</b> melampaui neighbor terdekat "
                f"<b>{html.escape(nearest_nbr['site_id'])} ({html.escape(nearest_nbr['site_name'])})</b> yang hanya berjarak <b>{nearest_nbr['dist_km']:.2f} km</b>. "
                if nearest_nbr
                else f"Jarak Main Lobe teoritis mencapai <b>{rf_geo['main_lobe_km']:.2f} km</b>. "
            )
            ta_note = (
                f"Meskipun sampel TA dominan berada di jarak dekat (TA P90 ~<b>{ta_stats['p90_km']:.1f} km</b>, Far >3.9km: <b>{far_ta:.1f}%</b>), "
                if (ta_stats and far_ta < 15.0)
                else f"Sebaran TA jarak jauh (>3.9 km) mencapai <b>{far_ta:.1f}%</b> (TA P90 ~<b>{ta_stats['p90_km'] if ta_stats else 0:.1f} km</b>), "
            )
            ov_desc = (
                f"Antena tinggi <b>{h_ant_val:.0f}m</b> ({html.escape(lte_band_str)}) masih menggunakan <b>M-Tilt {mt_str}° & RET {et_str}°</b> "
                f"(Min Total Tilt = <b>{rf_geo['min_tilt']:.1f}°</b>). {nbr_cmp_txt}"
                f"{ta_note}kondisi tilt 0° menyebabkan sinyal <i>spillover</i> ke area surrounding site sehingga user di sekitar neighbor sesekali ter-capture dengan UL lemah dan memicu <b>RRC/Access setup drop</b>. "
                f"<i>Prioritas Aksi: Eksekusi RET down-tilt 1°–3° (uji pada simulator G-Net Tilt di bawah).</i>"
            )
        else:
            ov_badge = "<span class='badge-ok'>NORMAL (TIDAK OVERSHOOT)</span>"
            ov_desc = (
                f"Konfigurasi tilt antena (Total Tilt rata-rata <b>{rf_geo.get('avg_tilt', 0):.1f}°</b>, tinggi <b>{h_ant_val:.0f}m</b>) "
                f"dan sebaran TA (Far >3.9 km: <b>{far_ta:.1f}%</b>) terkendali."
            )
        findings_html.append(f"<li>{ov_badge} <b>Analisa Overshoot Coverage:</b> {ov_desc}</li>")

        if has_engpar and (overlapping_nbrs or (s_rec["Good CQI (%)"] < 75.0 and s_rec["DL PRB (%)"] < 50.0)):
            ol_badge = "<span class='badge-warn'>TERDETEKSI OVERLAPPING / SURROUNDING SPILLOVER</span>"
            if overlapping_nbrs:
                ov_list_str = ", ".join(
                    [f"<b>{html.escape(n['site_id'])}</b> ({n['dist_km']:.2f} km)" for n in overlapping_nbrs[:3]]
                )
                dir_txt = f"Arah beam sektor (H-Beam <b>{hbw_val:.0f}°</b>) beririsan langsung dengan surrounding site dalam radius &lt;5 km: {ov_list_str}. "
            else:
                dir_txt = ""
            ol_desc = (
                f"{dir_txt}Good CQI tercatat <b>{s_rec['Good CQI (%)']:.1f}%</b> pada DL PRB <b>{s_rec['DL PRB (%)']:.1f}%</b>. "
                f"<i>Rekomendasi: Sesuaikan RET down-tilt agar footprint sektor berhenti sebelum titik neighbor & evaluasi azimuth jika terjadi co-coverage.</i>"
            )
        else:
            ol_badge = "<span class='badge-ok'>OVERLAPPING TERKENDALI</span>"
            nbr_txt = (
                f"Neighbor terdekat: <b>{html.escape(nearest_nbr['site_id'])}</b> ({nearest_nbr['dist_km']:.2f} km). "
                if nearest_nbr
                else ""
            )
            ol_desc = f"{nbr_txt}Isolasi beam antar sektor terjaga dengan Good CQI <b>{s_rec['Good CQI (%)']:.1f}%</b>."
        findings_html.append(f"<li>{ol_badge} <b>Analisa Overlapping & Surrounding Site:</b> {ol_desc}</li>")

        if an_category in ("All Categories", "Availability"):
            av_cls = "badge-ok" if s_rec["Availability (%)"] >= sla_threshold else ("badge-crit" if s_rec["Availability (%)"] == 0 else "badge-warn")
            power_info = f" | Power: <b>{html.escape(str(eng_rec['Tipe Power']))}</b>" if has_engpar and pd.notna(eng_rec.get("Tipe Power")) else ""
            sat_info = f" | Transmisi: <b>{html.escape(str(s_rec['Satellite/MW Brand']))}</b>"
            findings_html.append(
                f"<li><span class='{av_cls}'>AVAILABILITY: {s_rec['Availability (%)']:.2f}%</span> "
                f"<b>{html.escape(s_rec['Availability RCA'])}</b>{sat_info}{power_info}. "
                f"<i>Aksi: {html.escape(s_rec['Availability Action'])}</i></li>"
            )

        if an_category in ("All Categories", "Accessibility"):
            if has_acc_val:
                acc_cls = "badge-ok" if s_rec["Accessibility (%)"] >= sla_threshold else "badge-crit"
                findings_html.append(
                    f"<li><span class='{acc_cls}'>ACCESSIBILITY: {s_rec['Accessibility (%)']:.2f}%</span> "
                    f"Breakdown (Active Days): RRC SR=<b>{s_rec['RRC SR (%)']:.2f}%</b> ({int(s_rec['RRC Fail']):,} fail), "
                    f"E-RAB SR=<b>{s_rec['ERAB SR (%)']:.2f}%</b> ({int(s_rec['ERAB Fail']):,} fail), "
                    f"S1 SR=<b>{s_rec['S1 SR (%)']:.2f}%</b> ({int(s_rec['S1 Fail']):,} fail). "
                    f"Root Cause: <b>{html.escape(s_rec['Accessibility RCA'])}</b>. "
                    f"<i>Aksi: {html.escape(s_rec['Accessibility Action'])}</i></li>"
                )
            else:
                findings_html.append(
                    f"<li><span class='badge-warn'>ACCESSIBILITY: N/A (EXCLUDED)</span> "
                    f"<b>{html.escape(s_rec['Accessibility RCA'])}</b>. "
                    f"<i>Aksi: {html.escape(s_rec['Accessibility Action'])}</i></li>"
                )

        if an_category in ("All Categories", "Retainability"):
            if has_ret_val:
                ret_cls = "badge-ok" if s_rec["Retainability (%)"] >= sla_threshold else "badge-crit"
                findings_html.append(
                    f"<li><span class='{ret_cls}'>RETAINABILITY: {s_rec['Retainability (%)']:.2f}%</span> "
                    f"eRAB Drop Rate (Active Days)=<b>{s_rec['eRAB Drop Rate (%)']:.2f}%</b> ({int(s_rec['ERAB Drop Count']):,} abnormal releases). "
                    f"Root Cause: <b>{html.escape(s_rec['Retainability RCA'])}</b>. "
                    f"<i>Aksi: {html.escape(s_rec['Retainability Action'])}</i></li>"
                )
            else:
                findings_html.append(
                    f"<li><span class='badge-warn'>RETAINABILITY: N/A (EXCLUDED)</span> "
                    f"<b>{html.escape(s_rec['Retainability RCA'])}</b>. "
                    f"<i>Aksi: {html.escape(s_rec['Retainability Action'])}</i></li>"
                )

        st.markdown(
            f"<div class='rca-exec-box'><b>🔬 Diagnosa Teknis Site {html.escape(sel_sid)} ({html.escape(str(s_rec['Site Name']))}):</b><ul>{''.join(findings_html)}</ul></div>",
            unsafe_allow_html=True,
        )

        st.markdown("")

        # 3. ROW 2: TIMING ADVANCE CHART (LEFT) + DAILY KPI TREND FOR THIS SITE (RIGHT)
        ta_col, kpi_tr_col = st.columns([1.15, 1.15])

        with ta_col:
            with st.container(border=True):
                st.markdown(
                    f"<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>📶 Timing Advance (TA) Distribution — {sel_sid} ({an_start_date.strftime('%d %b')} – {an_end_date.strftime('%d %b %Y')})</div>",
                    unsafe_allow_html=True,
                )
                if ta_stats:
                    ta_plot_df = ta_stats["df"].copy()
                    ta_plot_df["Zone"] = ta_plot_df["Index"].apply(
                        lambda i: "Near (0–1.4km)" if i <= 3 else ("Mid (1.4–3.9km)" if i <= 5 else "Far / Overshoot (>3.9km)")
                    )
                    fig_ta = px.bar(
                        ta_plot_df,
                        x="Bucket",
                        y="Share (%)",
                        text="Share (%)",
                        color="Zone",
                        color_discrete_map={
                            "Near (0–1.4km)": "#59A14F",
                            "Mid (1.4–3.9km)": "#4E79A7",
                            "Far / Overshoot (>3.9km)": "#E15759",
                        },
                        hover_data={"Samples": ":,", "Mid_Km": ":.2f"},
                    )
                    fig_ta.update_traces(texttemplate="%{text:.1f}%", textposition="outside", textfont_size=8.5)
                    fig_ta.update_layout(
                        height=285,
                        margin=dict(l=8, r=8, t=24, b=8),
                        xaxis=dict(title="", tickangle=-40, tickfont=dict(size=8.5)),
                        yaxis=dict(title="UE Share (%)", tickfont=dict(size=9), range=[0, max(float(ta_plot_df["Share (%)"].max()) * 1.18, 10)]),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)),
                        plot_bgcolor="white",
                    )
                    st.plotly_chart(fig_ta, use_container_width=True)
                    st.caption(
                        f"Near (Idx 0–3): **{ta_stats['near_pct']:.1f}%** | Mid (Idx 4–5): **{ta_stats['mid_pct']:.1f}%** | "
                        f"Far/Overshoot (Idx 6–11): **{ta_stats['far_pct']:.1f}%** | Total Samples: **{ta_stats['total_samples']:,}**"
                    )
                else:
                    st.info(
                        f"Data Timing Advance (TA) untuk site **{sel_sid}** pada rentang tanggal **{an_start_date} – {an_end_date}** belum ditemukan di folder `Data_TA/`."
                    )

        with kpi_tr_col:
            with st.container(border=True):
                st.markdown(
                    f"<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>📈 Daily Trend Availability, Accessibility & Retainability — {sel_sid}</div>",
                    unsafe_allow_html=True,
                )
                fig_s_tr = go.Figure()
                if an_category in ("All Categories", "Availability"):
                    fig_s_tr.add_trace(
                        go.Scatter(
                            x=s_daily_df["Date_Parsed"],
                            y=s_daily_df["Availability (%)"],
                            mode="lines+markers",
                            name="Availability (%)",
                            line=dict(color="#1B3281", width=2),
                            marker=dict(size=4),
                        )
                    )
                if an_category in ("All Categories", "Accessibility"):
                    fig_s_tr.add_trace(
                        go.Scatter(
                            x=s_daily_df["Date_Parsed"],
                            y=s_daily_df["Accessibility (%)"],
                            mode="lines+markers",
                            name="Accessibility (%)",
                            line=dict(color="#F28E2B", width=2),
                            marker=dict(size=4),
                        )
                    )
                if an_category in ("All Categories", "Retainability"):
                    fig_s_tr.add_trace(
                        go.Scatter(
                            x=s_daily_df["Date_Parsed"],
                            y=s_daily_df["Retainability (%)"],
                            mode="lines+markers",
                            name="Retainability (%)",
                            line=dict(color="#59A14F", width=2),
                            marker=dict(size=4),
                        )
                    )
                fig_s_tr.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.2)
                fig_s_tr.update_layout(
                    height=285,
                    margin=dict(l=8, r=8, t=24, b=8),
                    xaxis=dict(title="", tickfont=dict(size=8.5)),
                    yaxis=dict(title="%", tickfont=dict(size=9), range=[max(0, min(85, float(s_daily_df[["Availability (%)", "Accessibility (%)", "Retainability (%)"]].min().min()) - 2)), 100.5]),
                    legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)),
                    plot_bgcolor="white",
                )
                st.plotly_chart(fig_s_tr, use_container_width=True)
                cap_rrc = f"{s_rec['RRC SR (%)']:.2f}%" if pd.notna(s_rec["RRC SR (%)"]) else "N/A"
                cap_erab = f"{s_rec['ERAB SR (%)']:.2f}%" if pd.notna(s_rec["ERAB SR (%)"]) else "N/A"
                cap_s1 = f"{s_rec['S1 SR (%)']:.2f}%" if pd.notna(s_rec["S1 SR (%)"]) else "N/A"
                cap_drop = f"{s_rec['eRAB Drop Rate (%)']:.2f}%" if pd.notna(s_rec["eRAB Drop Rate (%)"]) else "N/A"
                st.caption(
                    f"RRC SR: **{cap_rrc}** | E-RAB SR: **{cap_erab}** | "
                    f"S1 SR: **{cap_s1}** | eRAB Drop Rate: **{cap_drop}**"
                )

        # 4. ROW 3: G-NET TILT (GOYKOV SOLUTIONS) COVERAGE & VERTICAL TILT SIMULATOR
        st.markdown("### 📡 Coverage Footprint & Vertical Tilt Profile (G-Net Tilt View)")
        if has_engpar:
            with st.container(border=True):
                sim1, sim2, sim3, sim4 = st.columns([1.1, 1.0, 1.0, 1.3])
                sector_choices = [f"Sector {i+1} (Az: {az_list[i]:.0f}°)" for i in range(len(az_list))]
                with sim1:
                    sel_sec_idx = st.selectbox(
                        "🧭 Pilih Sektor (Vertical Profile):",
                        range(len(az_list)),
                        format_func=lambda i: sector_choices[i],
                        key=f"gnet_sec_{sel_sid}",
                    )
                cur_m_tilt = mt_list[sel_sec_idx] if sel_sec_idx < len(mt_list) else mt_list[0]
                cur_e_tilt = et_list[sel_sec_idx] if sel_sec_idx < len(et_list) else et_list[0]
                with sim2:
                    sim_m_tilt = st.slider(
                        "🔧 Mechanical Tilt (°):",
                        min_value=0.0,
                        max_value=15.0,
                        value=float(min(max(cur_m_tilt, 0.0), 15.0)),
                        step=0.5,
                        key=f"gnet_mt_{sel_sid}_{sel_sec_idx}",
                    )
                with sim3:
                    sim_e_tilt = st.slider(
                        "⚡ Electrical Tilt / RET (°):",
                        min_value=0.0,
                        max_value=15.0,
                        value=float(min(max(cur_e_tilt, 0.0), 15.0)),
                        step=0.5,
                        key=f"gnet_et_{sel_sid}_{sel_sec_idx}",
                    )
                tot_sim_tilt = sim_m_tilt + sim_e_tilt
                upper_3db_ang = tot_sim_tilt - (vbw_val / 2.0)
                lower_3db_ang = tot_sim_tilt + (vbw_val / 2.0)

                main_dist_m = h_ant_val / math.tan(math.radians(max(tot_sim_tilt, 0.2)))
                lower_dist_m = h_ant_val / math.tan(math.radians(max(lower_3db_ang, 0.5)))
                if upper_3db_ang > 0.25:
                    upper_dist_m = min(h_ant_val / math.tan(math.radians(upper_3db_ang)), 10000.0)
                    upper_label_txt = f"{upper_dist_m:,.0f} m ({upper_dist_m/1000:.2f} km)"
                else:
                    upper_dist_m = 10000.0
                    upper_label_txt = "Horizon / Overshoot (>10 km)"

                with sim4:
                    st.markdown(
                        f"<div style='font-size:0.78rem;line-height:1.4;padding-top:4px;'>"
                        f"<b>Total Tilt:</b> {tot_sim_tilt:.1f}° (M:{sim_m_tilt:.1f}° + RET:{sim_e_tilt:.1f}°) | <b>V-Beam:</b> {vbw_val:.1f}°<br>"
                        f"<b>Upper 3dB:</b> {upper_label_txt}<br>"
                        f"<b>Main Lobe:</b> {main_dist_m:,.0f} m ({main_dist_m/1000:.2f} km) | <b>Lower 3dB:</b> {lower_dist_m:,.0f} m"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

            g_left, g_right = st.columns([1.15, 1.15])

            # LEFT: G-Net Tilt Side-View Vertical Radiation Beam Profile
            with g_left:
                with st.container(border=True):
                    st.markdown(
                        f"<div style='font-size:0.83rem;font-weight:700;margin-bottom:2px;'>📐 G-Net Tilt Vertical Beam Profile — Sector {sel_sec_idx+1} (Az {az_list[sel_sec_idx]:.0f}°)</div>",
                        unsafe_allow_html=True,
                    )
                    nbr_m = (nearest_nbr["dist_km"] * 1000.0) if nearest_nbr else 1500.0
                    ta_p90_m = (ta_stats["p90_km"] * 1000.0) if ta_stats else 800.0
                    max_x_m = min(max(main_dist_m * 1.15, nbr_m * 1.4, ta_p90_m * 1.4, 1500.0), 10000.0)

                    fig_gnet = go.Figure()
                    fig_gnet.add_trace(
                        go.Scatter(
                            x=[0, 0],
                            y=[0, h_ant_val],
                            mode="lines+markers",
                            name=f"Tower ({h_ant_val:.0f}m)",
                            line=dict(color="#0F172A", width=4),
                            marker=dict(size=7, color="#F37021"),
                        )
                    )
                    fig_gnet.add_trace(
                        go.Scatter(
                            x=[0, lower_dist_m, upper_dist_m, 0],
                            y=[
                                h_ant_val,
                                0,
                                0 if upper_3db_ang > 0.25 else max(0, h_ant_val - upper_dist_m * math.tan(math.radians(upper_3db_ang))),
                                h_ant_val,
                            ],
                            fill="toself",
                            fillcolor="rgba(243, 112, 33, 0.16)",
                            line=dict(color="rgba(243, 112, 33, 0)"),
                            name="3dB Vertical Beamwidth",
                        )
                    )
                    y_up_end = 0.0 if upper_3db_ang > 0.25 else max(0.0, h_ant_val - max_x_m * math.tan(math.radians(upper_3db_ang)))
                    x_up_end = upper_dist_m if upper_3db_ang > 0.25 else max_x_m
                    fig_gnet.add_trace(
                        go.Scatter(
                            x=[0, x_up_end],
                            y=[h_ant_val, y_up_end],
                            mode="lines",
                            name=f"Upper 3dB ({upper_3db_ang:.1f}°)",
                            line=dict(color="#E15759", width=1.6, dash="dash"),
                        )
                    )
                    fig_gnet.add_trace(
                        go.Scatter(
                            x=[0, main_dist_m],
                            y=[h_ant_val, 0],
                            mode="lines+markers",
                            name=f"Main Lobe ({tot_sim_tilt:.1f}° → {main_dist_m:.0f}m)",
                            line=dict(color="#1B3281", width=2.4),
                            marker=dict(size=6, color="#1B3281"),
                        )
                    )
                    fig_gnet.add_trace(
                        go.Scatter(
                            x=[0, lower_dist_m],
                            y=[h_ant_val, 0],
                            mode="lines",
                            name=f"Lower 3dB ({lower_3db_ang:.1f}° → {lower_dist_m:.0f}m)",
                            line=dict(color="#59A14F", width=1.6, dash="dot"),
                        )
                    )
                    if ta_stats:
                        fig_gnet.add_vline(
                            x=min(ta_p90_m, max_x_m),
                            line_dash="dashdot",
                            line_color="#7C3AED",
                            line_width=1.4,
                            annotation_text=f"TA P90 (~{ta_stats['p90_km']:.1f}km)",
                            annotation_position="top left",
                            annotation_font=dict(size=9, color="#7C3AED"),
                        )
                    if nearest_nbr and nbr_m <= max_x_m:
                        fig_gnet.add_vline(
                            x=nbr_m,
                            line_dash="dash",
                            line_color="#D97706",
                            line_width=1.5,
                            annotation_text=f"Neighbor {nearest_nbr['site_id']} ({nearest_nbr['dist_km']:.2f}km)",
                            annotation_position="bottom right",
                            annotation_font=dict(size=9, color="#B45309"),
                        )

                    fig_gnet.update_layout(
                        height=320,
                        margin=dict(l=10, r=10, t=24, b=10),
                        xaxis=dict(title="Jarak Horizontal dari Tower (Meter)", range=[-max_x_m * 0.03, max_x_m], gridcolor="#F1F5F9"),
                        yaxis=dict(title="Tinggi Antena (m)", range=[-2, h_ant_val * 1.25], gridcolor="#F1F5F9"),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=8)),
                        plot_bgcolor="white",
                    )
                    st.plotly_chart(fig_gnet, use_container_width=True)

            # RIGHT: Top-View Map Sector Footprint & Neighbor Site Overlapping View
            with g_right:
                with st.container(border=True):
                    st.markdown(
                        f"<div style='font-size:0.83rem;font-weight:700;margin-bottom:2px;'>🗺️ Top-View RF Sector Footprint & Neighbor Overlap ({sel_sid})</div>",
                        unsafe_allow_html=True,
                    )
                    if pd.notna(eng_rec["Lat_Final"]) and pd.notna(eng_rec["Long_Final"]):
                        c_lat, c_lon = float(eng_rec["Lat_Final"]), float(eng_rec["Long_Final"])
                        sector_colors = ["#F37021", "#1B3281", "#59A14F", "#E15759"]
                        fig_cov = go.Figure()

                        nbr_sub = engpar_df[
                            (engpar_df["Site ID"] != sel_sid)
                            & engpar_df["Lat_Final"].notna()
                            & engpar_df["Long_Final"].notna()
                        ].copy()
                        if not nbr_sub.empty:
                            nbr_sub["Dist_km"] = nbr_sub.apply(
                                lambda r: haversine_km(c_lat, c_lon, float(r["Lat_Final"]), float(r["Long_Final"])),
                                axis=1,
                            )
                            near_nbrs = nbr_sub[nbr_sub["Dist_km"] <= 25.0]
                            if not near_nbrs.empty:
                                fig_cov.add_trace(
                                    go.Scattermap(
                                        lat=near_nbrs["Lat_Final"],
                                        lon=near_nbrs["Long_Final"],
                                        mode="markers+text",
                                        marker=dict(size=9, color="#64748B"),
                                        text=near_nbrs["Site ID"],
                                        textposition="top center",
                                        textfont=dict(size=8.5, color="#334155"),
                                        name="Neighbor Sites (<=25km)",
                                        hovertext=near_nbrs["Site ID"] + " - " + near_nbrs["Site Name"] + " (" + near_nbrs["Dist_km"].round(2).astype(str) + " km)",
                                    )
                                )

                        for idx_s, az_deg in enumerate(az_list):
                            mt_s = sim_m_tilt if idx_s == sel_sec_idx else (mt_list[idx_s] if idx_s < len(mt_list) else mt_list[0])
                            et_s = sim_e_tilt if idx_s == sel_sec_idx else (et_list[idx_s] if idx_s < len(et_list) else et_list[0])
                            tot_t_s = max(mt_s + et_s, 0.5)
                            cov_rad_km = min(max((h_ant_val / math.tan(math.radians(tot_t_s))) / 1000.0 * 1.6, 0.6), 12.0)
                            w_lats, w_lons = build_sector_wedge_coords(c_lat, c_lon, az_deg, hbw_val, cov_rad_km)
                            scol = sector_colors[idx_s % len(sector_colors)]
                            fig_cov.add_trace(
                                go.Scattermap(
                                    lat=w_lats,
                                    lon=w_lons,
                                    mode="lines",
                                    fill="toself",
                                    fillcolor="rgba(243, 112, 33, 0.24)" if idx_s == 0 else "rgba(27, 50, 129, 0.22)",
                                    line=dict(color=scol, width=2),
                                    name=f"Sec {idx_s+1}: Az {az_deg:.0f}° (Tilt {tot_t_s:.1f}°, ~{cov_rad_km:.2f}km)",
                                )
                            )

                        fig_cov.add_trace(
                            go.Scattermap(
                                lat=[c_lat],
                                lon=[c_lon],
                                mode="markers+text",
                                marker=dict(size=12, color="#E15759"),
                                text=[f"{sel_sid} ({s_rec['Site Name']})"],
                                textposition="bottom center",
                                textfont=dict(size=9.5, color="#0F172A"),
                                name=f"Target Site ({sel_sid})",
                            )
                        )

                        fig_cov.update_layout(
                            height=320,
                            margin=dict(l=0, r=0, t=0, b=0),
                            map=dict(
                                style="carto-positron",
                                center=dict(lat=c_lat, lon=c_lon),
                                zoom=12.2,
                            ),
                            legend=dict(
                                orientation="h",
                                yanchor="bottom",
                                y=0.01,
                                xanchor="left",
                                x=0.01,
                                bgcolor="rgba(255,255,255,0.92)",
                                bordercolor="#CBD5E1",
                                borderwidth=1,
                                font=dict(size=8),
                            ),
                        )
                        st.plotly_chart(fig_cov, use_container_width=True)
                    else:
                        st.info("Koordinat Lat/Long untuk site ini belum terisi di file Engpar.")
        else:
            st.info(
                "File Engineering Parameter (`Engpar alita Cell.xlsx`) belum terbaca. "
                "Pastikan file Excel Engpar sudah di-upload ke repository GitHub dan `openpyxl` ada di `requirements.txt`."
            )

    # =====================================================
    # MODE B: ALL SITES NETWORK-WIDE ROOT CAUSE OVERVIEW
    # =====================================================
    else:
        net_avail = (an_df["Availability Num"].sum() / max(an_df["Availability Denum"].sum(), 1)) * 100

        # Exclude rows where Availability == 0 or empty for Accessibility & Retainability
        an_acc_active = an_df[get_valid_acc_mask(an_df)]
        net_rrc = (an_acc_active["RRC Setup SR Num"].sum() / max(an_acc_active["RRC Setup SR Denum"].sum(), 1)) * 100
        net_erab = (an_acc_active["ERAB Setup SR Num"].sum() / max(an_acc_active["ERAB Setup SR Denum"].sum(), 1)) * 100
        net_s1 = (an_acc_active["S1 Signaling SR Num"].sum() / max(an_acc_active["S1 Signaling SR Denum"].sum(), 1)) * 100
        net_acc = (net_rrc / 100.0) * (net_erab / 100.0) * (net_s1 / 100.0) * 100.0

        an_ret_active = an_df[get_valid_ret_mask(an_df)]
        net_ret = (an_ret_active["Retainability Num"].sum() / max(an_ret_active["Retainability Denum"].sum(), 1)) * 100
        net_erab_drop = max(0.0, 100.0 - net_ret)

        tot_rrc_fail = int(rca_sites["RRC Fail"].sum())
        tot_erab_fail = int(rca_sites["ERAB Fail"].sum())
        tot_s1_fail = int(rca_sites["S1 Fail"].sum())
        tot_erab_drop_cnt = int(rca_sites["ERAB Drop Count"].sum())

        # Exact same filter as Tab 1 Scoreboards (inline site counts)
        acc_bad_df = rca_sites[
            (rca_sites["Availability (%)"] > 0)
            & (rca_sites["Accessibility (%)"].notna())
            & (rca_sites["Accessibility (%)"] > 0)
            & (rca_sites["Accessibility (%)"] < sla_threshold)
        ].sort_values("Accessibility (%)", ascending=True)
        ret_bad_df = rca_sites[
            (rca_sites["Availability (%)"] > 0)
            & (rca_sites["Retainability (%)"].notna())
            & (rca_sites["Retainability (%)"] > 0)
            & (rca_sites["Retainability (%)"] < sla_threshold)
        ].sort_values("Retainability (%)", ascending=True)
        av_bad_df = rca_sites[rca_sites["Availability (%)"] < sla_threshold].sort_values("Availability (%)", ascending=True)

        rca_meta_html = (
            f"Periode Analisa: <b>{html.escape(an_period_lbl)}</b> &nbsp;|&nbsp; "
            f"Kategori: <b>{html.escape(an_category)}</b> &nbsp;|&nbsp; "
            f"Total Site: <b>{len(rca_sites)} Site</b> &nbsp;|&nbsp; "
            f"Baseline SLA: <b>{sla_threshold:.1f}%</b>"
        )
        st.markdown(
            render_collab_banner("AUTOMATED KPI DIAGNOSTIC & ROOT CAUSE ANALYSIS", rca_meta_html),
            unsafe_allow_html=True,
        )

        fail_dict = {"RRC Setup": tot_rrc_fail, "E-RAB Setup": tot_erab_fail, "S1 Signaling": tot_s1_fail}
        top_acc_fail_stage = max(fail_dict, key=fail_dict.get)
        top_acc_fail_val = fail_dict[top_acc_fail_stage]

        top_acc_reason = (
            acc_bad_df["Accessibility RCA"].value_counts().index[0]
            if not acc_bad_df.empty
            else "Seluruh site aktif memenuhi target SLA Accessibility"
        )
        top_ret_reason = (
            ret_bad_df["Retainability RCA"].value_counts().index[0]
            if not ret_bad_df.empty
            else "Seluruh site aktif memenuhi target SLA Retainability"
        )
        top_av_reason = (
            av_bad_df["Availability RCA"].value_counts().index[0]
            if not av_bad_df.empty
            else "Seluruh site memenuhi target SLA Availability"
        )

        st.markdown(
            f"""
            <div class="rca-exec-box">
                <b>🤖 Executive Automated Diagnosis — {html.escape(an_period_lbl)}</b> (Exclude baris/hari Availability 0/kosong untuk Accessibility & Retainability; pilih <b>Filter Site Level</b> di atas untuk bedah Overshoot, Overlapping, TA & G-Net Tilt per site):
                <ul>
                    <li><b>Availability ({net_avail:.2f}% | {len(av_bad_df)} site &lt; {sla_threshold:.0f}%):</b>
                        Terdiri dari <b>{int((rca_sites['Availability (%)'] == 0).sum())} site full down</b> dan
                        <b>{int(((rca_sites['Availability (%)'] > 0) & (rca_sites['Availability (%)'] < sla_threshold)).sum())} site intermittent flap</b>.
                        Pola dominan: <b>{html.escape(top_av_reason)}</b>.
                    </li>
                    <li><b>Accessibility ({net_acc:.2f}% | {len(acc_bad_df)} site &lt; {sla_threshold:.0f}%):</b>
                        Kontributor kegagalan terbesar berasal dari fase <b>{top_acc_fail_stage}</b> ({top_acc_fail_val:,} failed attempts;
                        RRC SR={net_rrc:.2f}%, E-RAB SR={net_erab:.2f}%, S1 SR={net_s1:.2f}%).
                        Dominasi root cause site bermasalah: <b>{html.escape(top_acc_reason)}</b>.
                    </li>
                    <li><b>Retainability ({net_ret:.2f}% | eRAB Drop Rate {net_erab_drop:.2f}% | {len(ret_bad_df)} site &lt; {sla_threshold:.0f}%):</b>
                        Tercatat <b>{tot_erab_drop_cnt:,} abnormal session releases</b>.
                        Dominasi root cause session drop: <b>{html.escape(top_ret_reason)}</b>.
                    </li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("")

        # CATEGORY 1: AVAILABILITY
        if an_category in ("All Categories", "Availability"):
            st.markdown("### 1️⃣ Deep Analisa Availability (Full Sitedown vs Intermittent Flap & Transmisi)")
            v_c1, v_c2 = st.columns([1.05, 1.25])

            with v_c1:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🛰️ Availability per Jenis Transmisi / Satelit</div>", unsafe_allow_html=True)
                    tx_df = (
                        an_df.groupby("Satellite/MW Brand", as_index=False, observed=True)
                        .agg(
                            Total_Site=("Site ID", "nunique"),
                            Num=("Availability Num", "sum"),
                            Den=("Availability Denum", "sum"),
                        )
                    )
                    tx_df["Satellite/MW Brand"] = tx_df["Satellite/MW Brand"].astype(str)
                    tx_df["Availability (%)"] = pd.to_numeric(
                        tx_df["Num"] / tx_df["Den"].replace(0, nan_val) * 100, errors="coerce"
                    ).round(2)
                    tx_df = tx_df.sort_values("Availability (%)", ascending=True)

                    fig_tx = px.bar(
                        tx_df,
                        x="Availability (%)",
                        y="Satellite/MW Brand",
                        orientation="h",
                        text="Availability (%)",
                        color_discrete_sequence=["#4E79A7"],
                        hover_data={"Total_Site": True},
                    )
                    fig_tx.update_traces(texttemplate=" %{text:.2f}%", textposition="outside", cliponaxis=False)
                    fig_tx.add_vline(x=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
                    min_tx = float(tx_df["Availability (%)"].min()) if not tx_df.empty else 85.0
                    fig_tx.update_layout(
                        height=250,
                        margin=dict(l=5, r=48, t=20, b=10),
                        xaxis=dict(range=[max(70.0, min_tx - 3.0), 100.5], title=""),
                        yaxis=dict(title=""),
                        plot_bgcolor="white",
                    )
                    st.plotly_chart(fig_tx, use_container_width=True)

            with v_c2:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.83rem;font-weight:700;'>📉 Klasifikasi Pola Outage Site (< SLA)</div>", unsafe_allow_html=True)
                    if av_bad_df.empty:
                        st.success(f"Seluruh site memenuhi target SLA Availability >= {sla_threshold:.0f}%.")
                    else:
                        av_cat = pd.DataFrame(
                            {
                                "Kategori Outage": [
                                    "Full Sitedown (0% Sepanjang Periode)",
                                    "Partial Outage (Ada Hari Full Down + Flap)",
                                    "Intermittent Flap (< 95% Tanpa Full Down)",
                                ],
                                "Jumlah Site": [
                                    int((av_bad_df["Availability (%)"] == 0).sum()),
                                    int(((av_bad_df["Availability (%)"] > 0) & (av_bad_df["Down_Days"] > 0)).sum()),
                                    int(((av_bad_df["Availability (%)"] > 0) & (av_bad_df["Down_Days"] == 0)).sum()),
                                ],
                            }
                        )
                        fig_av_cat = px.bar(
                            av_cat,
                            x="Kategori Outage",
                            y="Jumlah Site",
                            text="Jumlah Site",
                            color="Kategori Outage",
                            color_discrete_sequence=["#E15759", "#F28E2B", "#4E79A7"],
                        )
                        fig_av_cat.update_traces(textposition="outside")
                        fig_av_cat.update_layout(
                            height=250,
                            margin=dict(l=10, r=10, t=20, b=10),
                            showlegend=False,
                            xaxis_title="",
                            yaxis_title="Site",
                            plot_bgcolor="white",
                        )
                        st.plotly_chart(fig_av_cat, use_container_width=True)

            if not av_bad_df.empty:
                st.markdown(f"**📋 Daftar Site Availability < {sla_threshold:.0f}% & Klasifikasi Outage ({len(av_bad_df)} Site):**")
                av_show_cols = [
                    "Prov", "Kab/Kota", "Site ID", "Site Name", "Status", "Satellite/MW Brand",
                    "Total_Days", "Down_Days", "Flap_Days", "Availability (%)",
                    "Availability RCA", "Availability Action",
                ]
                st.dataframe(av_bad_df[av_show_cols], use_container_width=True, hide_index=True)

        # CATEGORY 2: ACCESSIBILITY
        if an_category in ("All Categories", "Accessibility"):
            st.markdown("### 2️⃣ Deep Analisa Accessibility (RRC Setup vs E-RAB Setup vs S1 Signaling)")
            a_c1, a_c2, a_c3 = st.columns([1.05, 1.15, 1.15])

            with a_c1:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.83rem;font-weight:700;'>📊 Kontribusi Failed Attempts per Fase</div>", unsafe_allow_html=True)
                    acc_stage_df = pd.DataFrame(
                        {
                            "Fase": ["RRC Setup", "E-RAB Setup", "S1 Signaling"],
                            "Success Rate (%)": [round(net_rrc, 2), round(net_erab, 2), round(net_s1, 2)],
                            "Failed Attempts": [tot_rrc_fail, tot_erab_fail, tot_s1_fail],
                        }
                    )
                    fig_acc_fail = px.bar(
                        acc_stage_df,
                        x="Fase",
                        y="Failed Attempts",
                        text="Failed Attempts",
                        color="Fase",
                        color_discrete_sequence=["#4E79A7", "#F28E2B", "#E15759"],
                        hover_data={"Success Rate (%)": ":.2f"},
                    )
                    fig_acc_fail.update_traces(texttemplate="%{text:,}", textposition="outside")
                    fig_acc_fail.update_layout(
                        height=265,
                        margin=dict(l=10, r=10, t=22, b=10),
                        showlegend=False,
                        xaxis_title="",
                        yaxis_title="Jumlah Gagal (Attempts)",
                        plot_bgcolor="white",
                    )
                    st.plotly_chart(fig_acc_fail, use_container_width=True)

            with a_c2:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🧭 Distribusi Root Cause Accessibility (< SLA)</div>", unsafe_allow_html=True)
                    if acc_bad_df.empty:
                        st.success(f"Tidak ada site aktif dengan Accessibility < {sla_threshold:.0f}% pada periode ini.")
                    else:
                        acc_rca_cnt = acc_bad_df["Accessibility RCA"].value_counts().reset_index()
                        acc_rca_cnt.columns = ["Root Cause", "Jumlah Site"]
                        fig_acc_rca = px.bar(
                            acc_rca_cnt.sort_values("Jumlah Site", ascending=True),
                            x="Jumlah Site",
                            y="Root Cause",
                            orientation="h",
                            text="Jumlah Site",
                            color_discrete_sequence=["#1B3281"],
                        )
                        fig_acc_rca.update_traces(textposition="outside", cliponaxis=False)
                        fig_acc_rca.update_layout(
                            height=265,
                            margin=dict(l=5, r=30, t=22, b=10),
                            xaxis_title="Site",
                            yaxis_title="",
                            plot_bgcolor="white",
                        )
                        st.plotly_chart(fig_acc_rca, use_container_width=True)

            with a_c3:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🔬 Korelasi Accessibility vs RF Quality (Good CQI) & Load</div>", unsafe_allow_html=True)
                    scat_acc = rca_sites[
                        (rca_sites["Availability (%)"] > 0)
                        & (rca_sites["Accessibility (%)"].notna())
                        & (rca_sites["Accessibility (%)"] > 0)
                    ].dropna(subset=["Good CQI (%)"]).copy()
                    if not scat_acc.empty:
                        fig_scat_acc = px.scatter(
                            scat_acc,
                            x="Good CQI (%)",
                            y="Accessibility (%)",
                            size="DL PRB (%)",
                            color="Prov",
                            hover_name="Site ID",
                            hover_data=["Site Name", "RRC SR (%)", "ERAB SR (%)", "S1 SR (%)", "DL PRB (%)"],
                        )
                        fig_scat_acc.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
                        fig_scat_acc.add_vline(x=75.0, line_dash="dot", line_color="#64748B", line_width=1.0)
                        fig_scat_acc.update_layout(
                            height=265,
                            margin=dict(l=10, r=10, t=22, b=10),
                            legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)),
                            plot_bgcolor="white",
                        )
                        st.plotly_chart(fig_scat_acc, use_container_width=True)

            if not acc_bad_df.empty:
                st.markdown(f"**📋 Daftar Site Accessibility < {sla_threshold:.0f}% & Diagnosa Otomatis ({len(acc_bad_df)} Site):**")
                acc_show_cols = [
                    "Prov", "Site ID", "Site Name", "Satellite/MW Brand",
                    "Accessibility (%)", "RRC SR (%)", "ERAB SR (%)", "S1 SR (%)",
                    "DL PRB (%)", "Good CQI (%)", "Availability (%)",
                    "Accessibility RCA", "Accessibility Action",
                ]
                st.dataframe(acc_bad_df[acc_show_cols], use_container_width=True, hide_index=True)

        # CATEGORY 3: RETAINABILITY
        if an_category in ("All Categories", "Retainability"):
            st.markdown("### 3️⃣ Deep Analisa Retainability & eRAB Drop Rate")
            r_c1, r_c2 = st.columns([1.05, 1.25])

            with r_c1:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🧭 Distribusi Root Cause Session Drop (< SLA)</div>", unsafe_allow_html=True)
                    if ret_bad_df.empty:
                        st.success(f"Tidak ada site aktif dengan Retainability < {sla_threshold:.0f}% pada periode ini.")
                    else:
                        ret_rca_cnt = ret_bad_df["Retainability RCA"].value_counts().reset_index()
                        ret_rca_cnt.columns = ["Root Cause", "Jumlah Site"]
                        fig_ret_rca = px.bar(
                            ret_rca_cnt.sort_values("Jumlah Site", ascending=True),
                            x="Jumlah Site",
                            y="Root Cause",
                            orientation="h",
                            text="Jumlah Site",
                            color_discrete_sequence=["#E15759"],
                        )
                        fig_ret_rca.update_traces(textposition="outside", cliponaxis=False)
                        fig_ret_rca.update_layout(
                            height=255,
                            margin=dict(l=5, r=30, t=20, b=10),
                            xaxis_title="Site",
                            yaxis_title="",
                            plot_bgcolor="white",
                        )
                        st.plotly_chart(fig_ret_rca, use_container_width=True)

            with r_c2:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🔬 Korelasi eRAB Drop Rate (%) vs Radio Quality & Availability</div>", unsafe_allow_html=True)
                    scat_ret = rca_sites[
                        (rca_sites["Availability (%)"] > 0)
                        & (rca_sites["Retainability (%)"].notna())
                        & (rca_sites["Retainability (%)"] > 0)
                    ].dropna(subset=["eRAB Drop Rate (%)", "Good CQI (%)"]).copy()
                    if not scat_ret.empty:
                        fig_scat_ret = px.scatter(
                            scat_ret,
                            x="Good CQI (%)",
                            y="eRAB Drop Rate (%)",
                            size="ERAB Drop Count",
                            color="Prov",
                            hover_name="Site ID",
                            hover_data=["Site Name", "Retainability (%)", "Availability (%)", "UL PRB (%)", "DL PRB (%)"],
                        )
                        fig_scat_ret.add_hline(y=100.0 - sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
                        fig_scat_ret.update_layout(
                            height=255,
                            margin=dict(l=10, r=10, t=20, b=10),
                            legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)),
                            plot_bgcolor="white",
                        )
                        st.plotly_chart(fig_scat_ret, use_container_width=True)

            if not ret_bad_df.empty:
                st.markdown(f"**📋 Daftar Site Retainability < {sla_threshold:.0f}% & Diagnosa Otomatis ({len(ret_bad_df)} Site):**")
                ret_show_cols = [
                    "Prov", "Site ID", "Site Name", "Satellite/MW Brand",
                    "Retainability (%)", "eRAB Drop Rate (%)", "ERAB Drop Count",
                    "Availability (%)", "S1 SR (%)", "Good CQI (%)", "UL PRB (%)",
                    "Retainability RCA", "Retainability Action",
                ]
                st.dataframe(ret_bad_df[ret_show_cols], use_container_width=True, hide_index=True)

    # CAPTURE END ANCHOR (TAB 3)
    st.markdown('<div id="rca-capture-end"></div>', unsafe_allow_html=True)

    st.divider()
    st.download_button(
        f"📥 Download Full Automated RCA Report ({len(rca_sites)} Site — {an_period_lbl})",
        data=rca_sites.to_csv(index=False).encode("utf-8"),
        file_name=f"Full_KPI_RCA_Report_{an_tag}.csv",
        mime="text/csv",
        key="dl_full_rca_report",
    )
