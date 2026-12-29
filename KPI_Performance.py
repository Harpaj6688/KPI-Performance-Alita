import base64
import gc
import glob
import hashlib
import hmac
import html
import io
import math
import os
import re
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


# ---------------------------------------------------------
# 1. PAGE CONFIG & COMPACT STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="MSS PT. Alita Praya Mitra | SLA & KPI Monitor",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

components.html(
    """
    <script>
    (function() {
        try {
            const doc = window.parent.document;
            let meta = doc.querySelector('meta[name="viewport"]');
            if (meta && window.parent.innerWidth < 1024) {
                meta.setAttribute('content', 'width=1280, initial-scale=0.65, maximum-scale=2.0, user-scalable=yes');
            }
        } catch (e) {}
    })();
    </script>
    """,
    height=0,
)

st.markdown(
    """
    <style>
    /* Sembunyikan sidebar sepenuhnya karena filter sudah dipindah ke atas */
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none !important;
    }
    /* Hilangkan ikon panah bawaan pada delta st.metric */
    [data-testid="stMetricDelta"] svg {
        display: none !important;
    }
    .block-container { padding: 2.2rem 1.1rem 0.75rem 1.1rem; max-width: 100%; }
    div[data-testid="stTabs"] button[role="tab"] { padding: 6px 0; font-weight: 600; font-size: 0.86rem; }
    div[data-testid="stMetric"], div[data-testid="metric-container"] {
        background-color: #F8FAFC; border: 1px solid #CBD5E1; padding: 8px 10px;
        border-radius: 8px; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        height: 96px !important; min-height: 96px !important;
        display: flex; flex-direction: column; justify-content: flex-start;
    }
    div[data-testid="stMetricValue"] { font-size: 1.08rem; line-height: 1.15; }
    div[data-testid="stMetricLabel"] { font-size: 0.65rem; font-weight: 700; color: #475569; }
    div[data-testid="stMetricDelta"] { font-size: 0.66rem; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.38rem; }
    div[data-testid="stDownloadButton"] > button {
        padding: 0.22rem 0.6rem; font-size: 0.73rem; font-weight: 600; border-radius: 6px;
        border: 1px solid #CBD5E1; background-color: #FFFFFF; color: #1E293B; width: 100%;
    }
    div[data-testid="stDownloadButton"] > button:hover {
        border-color: #1B3281; color: #1B3281; background-color: #F1F5F9;
    }
    .collab-banner {
        display: flex; align-items: center; justify-content: space-between;
        background: linear-gradient(90deg, #FFFFFF 0%, #F8FAFC 50%, #FFFFFF 100%);
        border: 1px solid #CBD5E1; border-left: 5px solid #F37021; border-right: 5px solid #1B3281;
        border-radius: 10px; padding: 10px 20px; margin: 2px 0 4px 0;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .collab-logo-box { display: flex; align-items: center; min-width: 175px; }
    .collab-logo-box.right { justify-content: flex-end; }
    .collab-center { text-align: center; flex: 1; padding: 0 14px; }
    .collab-title { font-size: 1.38rem; font-weight: 800; color: #0F172A; letter-spacing: 0.4px; line-height: 1.15; margin: 0; }
    .collab-subtitle { font-size: 0.84rem; font-weight: 700; color: #1B3281; margin-top: 3px; }
    .collab-meta { font-size: 0.75rem; color: #475569; margin-top: 3px; }
    .rca-exec-box {
        background: #F8FAFC; border: 1px solid #CBD5E1; border-left: 5px solid #1B3281;
        border-radius: 8px; padding: 12px 16px; font-size: 0.83rem; line-height: 1.5; color: #1E293B;
    }
    .rca-exec-box ul { margin: 6px 0 2px 18px; padding: 0; }
    .rca-exec-box li { margin-bottom: 5px; }
    .badge-crit, .badge-warn, .badge-ok {
        display: inline-block; font-weight: 700; font-size: 0.72rem; padding: 2px 8px; border-radius: 12px;
    }
    .badge-crit { background: #FEE2E2; color: #B91C1C; border: 1px solid #FCA5A5; }
    .badge-warn { background: #FEF3C7; color: #B45309; border: 1px solid #FCD34D; }
    .badge-ok { background: #DCFCE7; color: #15803D; border: 1px solid #86EFAC; }
    .sla-tbl-wrap {
        width: 100%; overflow-y: auto; overflow-x: hidden; border: 1px solid #E2E8F0;
        border-radius: 6px; background: #FFFFFF;
    }
    .sla-tbl { width: 100%; border-collapse: collapse; font-size: 11px; line-height: 1.25; color: #1E293B; table-layout: fixed; }
    .sla-tbl thead th {
        position: sticky; top: 0; background-color: #F1F5F9; color: #334155; font-weight: 700;
        text-align: left; padding: 4px 6px; border-bottom: 1px solid #CBD5E1; z-index: 2; white-space: nowrap;
    }
    .sla-tbl tbody td { padding: 3.5px 6px; border-bottom: 1px solid #F1F5F9; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .sla-tbl tbody tr:hover { background-color: #F8FAFC; }

    /* Blokir tampilan jika HP dalam posisi Portrait */
    #portrait-lock-overlay {
        display: none;
    }
    @media screen and (max-width: 950px) and (orientation: portrait) {
        #portrait-lock-overlay {
            display: flex !important;
            position: fixed;
            inset: 0;
            z-index: 999999;
            background: #0F172A;
            color: #FFFFFF;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 24px;
        }
        [data-testid="stAppViewContainer"] {
            overflow: hidden !important;
            height: 100vh !important;
        }
    }

    /* Paksa layout tetap Desktop Grid saat dibuka di HP Landscape */
    @media screen and (max-width: 1180px) and (orientation: landscape) {
        html, body, [data-testid="stAppViewContainer"] {
            overflow-x: auto !important;
        }
        .block-container {
            min-width: 1240px !important;
            width: 1240px !important;
            padding: 1.5rem 1rem 0.75rem 1rem !important;
        }
        div[data-testid="stHorizontalBlock"] {
            flex-wrap: nowrap !important;
        }
    }
    </style>

    <div id="portrait-lock-overlay">
        <div style="font-size: 3rem; margin-bottom: 12px;">📱🔄</div>
        <div style="font-size: 1.15rem; font-weight: 800; margin-bottom: 6px;">
            Mode Portrait Tidak Didukung
        </div>
        <div style="font-size: 0.88rem; color: #CBD5E1; max-width: 300px; line-height: 1.45;">
            Putar HP Anda ke posisi <b>Landscape (Miring)</b> untuk menampilkan Dashboard KPI versi Desktop.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# 2. CACHED LOGOS, BANNER & CAPTURE REPORT
# ---------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_brand_logos_html() -> tuple[str, str]:
    alita_html = ""
    for path in ["alita2.png", "logo_alita.png", "assets/alita2.png", "assets/logo_alita.png"]:
        if os.path.exists(path):
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            alita_html = f"<img src='data:image/png;base64,{b64}' style='height:44px;object-fit:contain;' alt='PT Alita'/>"
            break
    if not alita_html:
        alita_html = (
            '<svg width="132" height="40" viewBox="0 0 264 80" fill="none" xmlns="http://www.w3.org/2000/svg">'
            '<path d="M12 26H46C55.9 26 62 31.8 62 41.5V76H24C12.5 76 6 70.2 6 60.5C6 51.2 12.8 45.8 24.5 45.8H48V42C48 37.8 45.2 35.8 40 35.8H12V26ZM48 54.5H26.5C21.2 54.5 18.8 56.6 18.8 60.4C18.8 64.2 21.4 66.2 26.8 66.2H48V54.5Z" fill="#58595B"/>'
            '<rect x="75" y="4" width="14" height="72" fill="#58595B"/>'
            '<polygon points="103,4 119,4 119,20" fill="#F37021"/>'
            '<polygon points="105,36 119,23 119,76 105,76" fill="#58595B"/>'
            '<path d="M142 11H156V26H172V36H156V59.5C156 64.2 158.4 66 163.5 66H172V76H160.5C148.2 76 142 70.4 142 58.8V36H131V26H142V11Z" fill="#58595B"/>'
            '<path d="M188 26H222C231.9 26 238 31.8 238 41.5V76H200C188.5 76 182 70.2 182 60.5C182 51.2 188.8 45.8 200.5 45.8H224V42C224 37.8 221.2 35.8 216 35.8H188V26ZM224 54.5H202.5C197.2 54.5 194.8 56.6 194.8 60.4C194.8 64.2 197.4 66.2 202.8 66.2H224V54.5Z" fill="#58595B"/>'
            "</svg>"
        )

    bakti_html = ""
    for path in ["logo_bakti.png", "bakti_komdigi.png", "assets/logo_bakti.png"]:
        if os.path.exists(path):
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            bakti_html = f"<img src='data:image/png;base64,{b64}' style='height:48px;object-fit:contain;' alt='BAKTI'/>"
            break
    if not bakti_html:
        bakti_html = (
            '<svg width="138" height="48" viewBox="0 0 276 96" fill="none" xmlns="http://www.w3.org/2000/svg">'
            '<path d="M98 28A14 14 0 0 1 112 14" stroke="#1B3281" stroke-width="4.2" fill="none"/>'
            '<path d="M76 28A22 22 0 0 1 120 28" stroke="#C82027" stroke-width="4.2" fill="none"/>'
            '<path d="M98 6A28 28 0 0 1 126 28" stroke="#1B3281" stroke-width="4.2" fill="none"/>'
            '<path d="M18 28H46C55.5 28 61 32.5 61 39.5C61 44.2 58.2 47.4 53.5 48.8C59.2 50.2 62.5 54 62.5 59.5C62.5 67.2 56.2 72 46.2 72H18V28ZM31 45H43.5C47.5 45 49.8 43.3 49.8 40.3C49.8 37.3 47.5 35.8 43.5 35.8H31V45ZM31 63.8H44.5C48.8 63.8 51.2 62 51.2 58.8C51.2 55.6 48.6 53.8 44.2 53.8H31V63.8Z" fill="#1B3281"/>'
            '<polygon points="98,27 123,72 110,72 98,49 86,72 73,72" fill="#C82027"/>'
            '<polygon points="134,28 147,28 147,47 167,28 182,28 160,48 184,72 168,72 147,51 147,72 134,72" fill="#1B3281"/>'
            '<polygon points="184,28 228,28 228,37.5 212.5,37.5 212.5,72 199.5,72 199.5,37.5 184,37.5" fill="#1B3281"/>'
            '<rect x="238" y="28" width="13" height="44" fill="#1B3281"/>'
            '<text x="135" y="92" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="22.5" font-weight="500" letter-spacing="5.5" fill="#1B3281">KOMDIGI</text>'
            "</svg>"
        )
    return alita_html, bakti_html


def render_collab_banner(title_text: str, meta_html: str) -> str:
    alita_logo, bakti_logo = get_brand_logos_html()
    return (
        f'<div class="collab-banner">'
        f'<div class="collab-logo-box">{alita_logo}</div>'
        f'<div class="collab-center"><div class="collab-title">{html.escape(title_text)}</div>'
        f'<div class="collab-subtitle">Kemitraan Operasional MSS PT. Alita Praya Mitra</div>'
        f'<div class="collab-meta">{meta_html}</div></div>'
        f'<div class="collab-logo-box right">{bakti_logo}</div></div>'
    )


def render_capture_button(filename_prefix: str, filename_tag: str, start_id: str, end_id: str):
    safe_prefix = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in filename_prefix)
    safe_tag = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in filename_tag)
    components.html(
        f"""<!DOCTYPE html><html><head><style>
        body{{margin:0;padding:0;display:flex;align-items:flex-end;justify-content:flex-end;height:62px;background:transparent;font-family:sans-serif;}}
        #cap-btn{{background:linear-gradient(135deg,#1B3281,#2B4C9B);color:#FFF;border:none;border-radius:8px;padding:9px 14px;font-size:12.5px;font-weight:700;cursor:pointer;box-shadow:0 2px 5px rgba(27,50,129,.25);white-space:nowrap;}}
        #cap-btn:hover{{background:#142663;}} #cap-btn:disabled{{opacity:.7;cursor:wait;}}
        </style></head><body><button id="cap-btn" onclick="captureReport()">📸 Capture Report</button><script>
        (function(){{try{{const p=window.parent;if(!p.__webglBufferPatched&&p.HTMLCanvasElement){{const o=p.HTMLCanvasElement.prototype.getContext;p.HTMLCanvasElement.prototype.getContext=function(t,a){{if(t==='webgl'||t==='webgl2'||t==='experimental-webgl')a=Object.assign({{}},a||{{}},{{preserveDrawingBuffer:true}});return o.call(this,t,a);}};p.__webglBufferPatched=true;}}}}catch(e){{}}}})();
        function loadH2C(d){{return new Promise((res,rej)=>{{if(window.parent.html2canvas)return res(window.parent.html2canvas);const s=d.createElement('script');s.src='https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js';s.onload=()=>res(window.parent.html2canvas);s.onerror=rej;d.head.appendChild(s);}});}}
        async function captureReport(){{const b=document.getElementById('cap-btn'),o=b.innerHTML;b.disabled=true;b.innerHTML='⏳ Rendering...';try{{const d=window.parent.document,h2c=await loadH2C(d),s=d.getElementById('{start_id}'),e=d.getElementById('{end_id}');if(!s||!e)return alert('Area report belum siap.');const c=d.querySelector('[data-testid="stMainBlockContainer"]')||d.querySelector('.block-container')||d.body,cr=c.getBoundingClientRect(),sr=s.getBoundingClientRect(),er=e.getBoundingClientRect(),rx=Math.max(0,sr.left-cr.left-6),ry=Math.max(0,sr.top-cr.top-4),cw=Math.min(c.scrollWidth-rx,sr.width+12),ch=Math.max(200,(er.bottom-sr.top)+12);const cv=await h2c(c,{{scale:2,useCORS:true,allowTaint:true,backgroundColor:'#FFFFFF',x:rx,y:ry,width:cw,height:ch,scrollX:0,scrollY:0,windowWidth:d.documentElement.scrollWidth,windowHeight:c.scrollHeight+400,ignoreElements:el=>el&&el.getAttribute&&el.getAttribute('data-testid')==='stDownloadButton',onclone:cd=>{{['html','body','#root','[data-testid="stApp"]','[data-testid="stAppViewContainer"]','section[data-testid="stMain"]','[data-testid="stMainBlockContainer"]','.main','.block-container'].forEach(sel=>cd.querySelectorAll(sel).forEach(el=>{{el.style.overflow='visible';el.style.height='auto';el.style.maxHeight='none';}}));}}}});const a=d.createElement('a');a.download='{safe_prefix}_{safe_tag}.png';a.href=cv.toDataURL('image/png');a.click();}}catch(err){{alert('Gagal capture: '+err.message);}}finally{{b.disabled=false;b.innerHTML=o;}}}}
        </script></body></html>""",
        height=64,
    )


# ---------------------------------------------------------
# 2B. AUTHENTICATION, ROLE-BASED ACCESS & CATCHY LOGIN GATE
# ---------------------------------------------------------
USER_ACCOUNTS = {
    "harpaj": {"name": "Harpaj", "role": "Full Access", "access": "ALL", "salt": "0eea055949e39628c6f7b680b307aaf3", "hash": "6dfe2f14362e5c623279d2a7f1fb724f113fe5b5d05a05fc9d69a0e00f976250"},
    "halim": {"name": "Halim", "role": "Full Access", "access": "ALL", "salt": "e3fde83ac7e15db60fb254b3dff3f6e0", "hash": "f40ddb56d6c99ca923d4029140e35eba035afa951061ea3856ffc6d9e6a28d2e"},
    "soegi": {"name": "Soegi", "role": "Restricted Access", "access": "LIMITED", "salt": "a12e4472d417c9141d88ada4a8ac2522", "hash": "b7df981a70d11ea73f729529e783b2a5b17c4828ea67d5f684761414aba4ced9"},
    "faisal": {"name": "Faisal", "role": "Restricted Access", "access": "LIMITED", "salt": "e9b0ca20dd18894d68b20a2e29d1e5a2", "hash": "e123d0115ae8ec01adbf81762341bfc8c31c3524db977f317f2e41fcf6f6c07a"},
    "rizki": {"name": "Rizki", "role": "Full Access", "access": "ALL", "salt": "79e281a675f93a84bcd8581ca0cfdf11", "hash": "771e696bbd83c80ee39b4e1f70669b781b56395e71debc95ba112ff4169806d2"},
    "aliero": {"name": "Aliero", "role": "Full Access", "access": "ALL", "salt": "f0c8486ea40f6abdea1824923d955555", "hash": "87ec06ddead25657185917e18c6b83635914b90c04b5419ababf2273da14c81b"},
}


def _verify_login(username_input: str, password_input: str) -> dict | None:
    uname = str(username_input).strip().lower()
    rec = USER_ACCOUNTS.get(uname)
    if not rec or not password_input:
        return None
    cand_hash = hashlib.pbkdf2_hmac(
        "sha256",
        str(password_input).encode("utf-8"),
        rec["salt"].encode("utf-8"),
        120_000,
    ).hex()
    if hmac.compare_digest(cand_hash, rec["hash"]):
        return {
            "username": uname,
            "display_name": rec["name"],
            "role": rec["role"],
            "access": rec["access"],
        }
    return None


def render_login_gate() -> dict:
    if "auth_user" not in st.session_state:
        st.session_state["auth_user"] = None

    if st.session_state["auth_user"] is not None:
        return st.session_state["auth_user"]

    alita_logo, bakti_logo = get_brand_logos_html()
    st.markdown(
        """
        <style>
        .login-hero-bg {
            background: radial-gradient(circle at 10% 15%, rgba(243, 112, 33, 0.16) 0%, transparent 45%),
                        radial-gradient(circle at 90% 85%, rgba(27, 50, 129, 0.18) 0%, transparent 50%),
                        linear-gradient(135deg, #F8FAFC 0%, #EEF2FF 52%, #FFF7ED 100%);
            border: 1px solid #CBD5E1;
            border-radius: 18px;
            padding: 24px 28px 18px 28px;
            margin-top: 8px;
            margin-bottom: 14px;
            box-shadow: 0 14px 34px rgba(15, 23, 42, 0.08);
        }
        .login-brand-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 14px;
            border-bottom: 1px solid rgba(203, 213, 225, 0.85);
            margin-bottom: 14px;
        }
        .login-pill {
            display: inline-block;
            background: linear-gradient(90deg, #1B3281, #2B4C9B);
            color: #FFFFFF;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.7px;
            padding: 4px 12px;
            border-radius: 999px;
            text-transform: uppercase;
            margin-bottom: 8px;
        }
        .login-headline {
            font-size: 1.52rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.22;
            margin: 0 0 6px 0;
        }
        .login-sub {
            font-size: 0.86rem;
            color: #475569;
            line-height: 1.5;
            margin-bottom: 14px;
        }
        .login-feature-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
            margin-top: 6px;
        }
        .login-feat-card {
            background: rgba(255, 255, 255, 0.88);
            border: 1px solid #E2E8F0;
            border-left: 4px solid #F37021;
            border-radius: 10px;
            padding: 10px 12px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
        }
        .login-feat-card.blue {
            border-left-color: #1B3281;
        }
        .login-feat-title {
            font-size: 0.80rem;
            font-weight: 800;
            color: #1E293B;
            margin-bottom: 2px;
        }
        .login-feat-desc {
            font-size: 0.73rem;
            color: #64748B;
            line-height: 1.35;
        }
        .login-card-header {
            background: linear-gradient(135deg, #1B3281 0%, #0F172A 100%);
            color: #FFFFFF;
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 12px;
            border-bottom: 4px solid #F37021;
        }
        .login-card-header h3 {
            margin: 0;
            font-size: 1.12rem;
            font-weight: 800;
            color: #FFFFFF;
        }
        .login-card-header p {
            margin: 4px 0 0 0;
            font-size: 0.78rem;
            color: #CBD5E1;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([0.45, 2.5, 0.45])
    with center_col:
        st.markdown(
            f"""
            <div class="login-hero-bg">
                <div class="login-brand-bar">
                    <div>{alita_logo}</div>
                    <div style="text-align:center;">
                        <span style="font-size:0.74rem;font-weight:800;color:#475569;letter-spacing:0.6px;">
                            OPERATIONAL COMMAND CENTER • PAKET 6 KALIMANTAN
                        </span>
                    </div>
                    <div>{bakti_logo}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        info_col, form_col = st.columns([1.25, 1.0])
        with info_col:
            with st.container(border=True):
                st.markdown(
                    """
                    <div class="login-pill">📡 Managed Service &amp; SLA Portal</div>
                    <div class="login-headline">MSS PT. Alita Praya Mitra × BAKTI KOMDIGI</div>
                    <div class="login-sub">
                        Platform monitoring performa jaringan 4G LTE, evaluasi SLA regional Kalimantan,
                        analisa Root Cause &amp; RF Coverage, serta pelacakan Regional Visit Engineer On-Site (EOS).
                    </div>
                    <div class="login-feature-grid">
                        <div class="login-feat-card">
                            <div class="login-feat-title">🗺️ Provinsi &amp; SLA Monitor</div>
                            <div class="login-feat-desc">Tracking Availability, Accessibility &amp; Retainability per wilayah.</div>
                        </div>
                        <div class="login-feat-card blue">
                            <div class="login-feat-title">📡 Site-Level KPI Monitor</div>
                            <div class="login-feat-desc">Tren harian/mingguan/bulanan &amp; ranking performa per site.</div>
                        </div>
                        <div class="login-feat-card blue">
                            <div class="login-feat-title">🧠 Analisa KPI &amp; G-Net Tilt</div>
                            <div class="login-feat-desc">Automated RCA, distribusi TA &amp; simulasi beam antena.</div>
                        </div>
                        <div class="login-feat-card">
                            <div class="login-feat-title">🚐 Regional Visit EOS</div>
                            <div class="login-feat-desc">Monitoring Plan vs Actual visit &amp; evaluasi 3D post-visit.</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with form_col:
            with st.container(border=True):
                st.markdown(
                    """
                    <div class="login-card-header">
                        <h3>🔐 Sign In Dashboard</h3>
                        <p>Masukkan kredensial akun operasional Anda</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.form("mss_login_form", clear_on_submit=False):
                    u_in = st.text_input("Username", placeholder="Masukkan username...")
                    p_in = st.text_input("Password", type="password", placeholder="Masukkan password...")
                    submitted = st.form_submit_button("🚀 Masuk ke Dashboard", use_container_width=True, type="primary")
                    if submitted:
                        user_obj = _verify_login(u_in, p_in)
                        if user_obj:
                            st.session_state["auth_user"] = user_obj
                            st.rerun()
                        else:
                            st.error("Username atau password salah. Silakan periksa kembali.")
                st.caption("🔒 Protected Access • Kemitraan Operasional MSS PT. Alita Praya Mitra")

    st.stop()


CURRENT_USER = render_login_gate()


# ---------------------------------------------------------
# 3. GEO COORDINATES, TA BUCKETS & RF MATH HELPERS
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
PROV_COLORS = {
    "KALIMANTAN BARAT": "#59A14F",
    "KALIMANTAN TENGAH": "#F28E2B",
    "KALIMANTAN TIMUR": "#4E79A7",
    "KALIMANTAN UTARA": "#E15759",
}
KAB_COORDS = {
    "SAMBAS": (1.3625, 109.2832), "BENGKAYANG": (0.8221, 109.4777), "LANDAK": (0.4237, 109.7592),
    "MEMPAWAH": (0.2500, 109.1667), "SANGGAU": (0.1194, 110.5889), "KETAPANG": (-1.8500, 110.5000),
    "SINTANG": (0.0681, 111.4981), "KAPUAS HULU": (0.8167, 112.9333), "SEKADAU": (0.0349, 110.9507),
    "MELAWI": (-0.3361, 111.6981), "KAYONG UTARA": (-1.1333, 110.1000), "KUBU RAYA": (-0.2500, 109.4000),
    "KOTA PONTIANAK": (-0.0263, 109.3425), "KOTA SINGKAWANG": (0.9092, 108.9847),
    "KOTAWARINGIN BARAT": (-2.4000, 111.7333), "KOTAWARINGIN TIMUR": (-2.0833, 112.7500),
    "KAPUAS": (-1.8000, 114.3833), "BARITO SELATAN": (-1.8667, 114.7333), "BARITO UTARA": (-0.9833, 115.1000),
    "SUKAMARA": (-2.6250, 111.2361), "LAMANDAU": (-1.8383, 111.2869), "SERUYAN": (-2.3333, 112.2500),
    "KATINGAN": (-1.8333, 113.4000), "PULANG PISAU": (-3.1167, 114.0000), "GUNUNG MAS": (-1.0500, 113.5000),
    "BARITO TIMUR": (-1.9333, 115.1000), "MURUNG RAYA": (-0.1500, 114.2667), "KOTA PALANGKA RAYA": (-2.2136, 113.9108),
    "PASER": (-1.8667, 116.0333), "KUTAI BARAT": (-0.2333, 115.6667), "KUTAI KARTANEGARA": (-0.4402, 116.9814),
    "KUTAI TIMUR": (0.8500, 117.5000), "BERAU": (2.0000, 117.3000), "PENAJAM PASER UTARA": (-1.2500, 116.6667),
    "MAHAKAM ULU": (0.7500, 115.1500), "KOTA BALIKPAPAN": (-1.2379, 116.8529), "KOTA SAMARINDA": (-0.5022, 117.1536),
    "KOTA BONTANG": (0.1333, 117.5000), "MALINAU": (3.5833, 116.6333), "BULUNGAN": (2.9000, 117.1667),
    "TANA TIDUNG": (3.5500, 116.9000), "NUNUKAN": (4.1333, 117.6500), "KOTA TARAKAN": (3.3274, 117.5785),
}
TA_BIN_META = [
    (0, "Idx-0 (0–156m)", 0.08), (1, "Idx-1 (156–390m)", 0.27), (2, "Idx-2 (390–780m)", 0.59),
    (3, "Idx-3 (0.78–1.4km)", 1.09), (4, "Idx-4 (1.4–2.5km)", 1.95), (5, "Idx-5 (2.5–3.9km)", 3.20),
    (6, "Idx-6 (3.9–5.5km)", 4.70), (7, "Idx-7 (5.5–7.8km)", 6.65), (8, "Idx-8 (7.8–11.7km)", 9.75),
    (9, "Idx-9 (11.7–19.5km)", 15.60), (10, "Idx-10 (19.5–35.1km)", 27.30), (11, "Idx-11 (>35.1km)", 38.00),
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
    """Low-memory Sunday–Saturday week builder safe against NaT / Arrow <NA>."""
    dt_clean = pd.to_datetime(dt_series, errors="coerce")
    valid_mask = dt_clean.notna()

    offset = ((dt_clean.dt.weekday + 1) % 7).fillna(0).astype("int64")
    w_start = (dt_clean - pd.to_timedelta(offset, unit="D")).dt.floor("D")
    w_end = w_start + pd.Timedelta(days=6)
    mon_ref = w_start + pd.Timedelta(days=1)

    iso_cal = mon_ref.dt.isocalendar()
    iso_year = pd.to_numeric(iso_cal.year, errors="coerce").fillna(0).astype("int32")
    iso_week = pd.to_numeric(iso_cal.week, errors="coerce").fillna(0).astype("int32")

    w_sort = (iso_year * 100) + iso_week
    w_code = iso_week.map(lambda w: f"W{int(w):02d}" if w > 0 else "W00")
    w_year_str = iso_year.map(lambda y: f"{int(y):04d}" if y > 0 else "0000")

    start_str = w_start.dt.strftime("%d %b").fillna("-")
    end_str = w_end.dt.strftime("%d %b").fillna("-")
    w_label = w_year_str + "-" + w_code + " (" + start_str + "–" + end_str + ")"

    w_sort = w_sort.where(valid_mask, 0).astype("int32")
    w_start = w_start.where(valid_mask, pd.NaT)
    w_code = w_code.where(valid_mask, "-").astype(str)
    w_label = w_label.where(valid_mask, "-").astype(str)

    return w_sort, w_start, w_code, w_label


def parse_slash_floats(val, default_val: float = 0.0) -> list[float]:
    if pd.isna(val):
        return [default_val]
    out = []
    for p in str(val).split("/"):
        p = p.strip()
        if p not in ("", "-", "nan", "None"):
            try:
                out.append(float(p))
            except ValueError:
                pass
    return out if out else [default_val]


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 12742.0 * math.asin(math.sqrt(a))


def initial_bearing_deg(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def angular_diff_deg(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def build_sector_wedge_coords(lat: float, lon: float, azimuth: float, h_beam: float, radius_km: float, steps: int = 20):
    half_bw = max(min(h_beam / 2.0, 175.0), 5.0)
    ang = radius_km / 6371.0
    lat1, lon1 = math.radians(lat), math.radians(lon)
    sin_lat1, cos_lat1 = math.sin(lat1), math.cos(lat1)
    sin_ang, cos_ang = math.sin(ang), math.cos(ang)

    lats, lons = [lat], [lon]
    for i in range(steps + 1):
        brng = math.radians(azimuth - half_bw + (2 * half_bw) * (i / steps))
        lat2 = math.asin(sin_lat1 * cos_ang + cos_lat1 * sin_ang * math.cos(brng))
        lon2 = lon1 + math.atan2(math.sin(brng) * sin_ang * cos_lat1, cos_ang - sin_lat1 * math.sin(lat2))
        lats.append(math.degrees(lat2))
        lons.append(math.degrees(lon2))
    lats.append(lat)
    lons.append(lon)
    return lats, lons


# ---------------------------------------------------------
# 4. FAST C-ENGINE MEMORY-OPTIMIZED DATA LOADERS
# ---------------------------------------------------------
DATA_FOLDER = "Data_KPI"
CACHE_VERSION = "v32_vsat_dec_date_fix"

NEEDED_KPI_COLS = {
    "Local Date", "Site ID", "Site ID Opsel", "Site Name",
    "Satellite/MW Brand", "Provinsi", "Kab/Kota", "Status", "Status Kahar",
    "Availability (%)", "Availability Num", "Availability Denum",
    "Accessibility (%)", "RRC Setup SR Num", "RRC Setup SR Denum",
    "ERAB Setup SR Num", "ERAB Setup SR Denum", "S1 Signaling SR Num", "S1 Signaling SR Denum",
    "Retainability (%)", "Retainability Num", "Retainability Denum",
    "Traffic/Payload (MB)", "User Throughput DL (Mbps)", "Cell Throughput DL (Mbps)",
    "DL PRB Utilization (%)", "UL PRB Utilization (%)",
    "Average CQI", "Avg CQI", "CQI", "Good CQI (%)", "Max Active User",
}

CAT_COLS = [
    "Site ID", "Site ID Opsel", "Site Name", "Satellite/MW Brand",
    "Provinsi", "Kab/Kota", "Status", "Status Kahar",
    "Month_Label", "Week_Short", "Week_Label",
]


def _detect_sep(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        header = f.readline()
    if ";" in header and header.count(";") >= header.count(","):
        return ";"
    if "\t" in header and header.count("\t") >= header.count(","):
        return "\t"
    return ","


def _get_folder_signature(files: list[str]) -> tuple:
    return tuple((f, round(os.path.getmtime(f), 1)) for f in files)


@st.cache_data(show_spinner=False, max_entries=1)
def load_all_kpi_data_cached(file_sig: tuple, version: str) -> pd.DataFrame:
    if not file_sig:
        return pd.DataFrame()

    dfs = []
    for filepath, _ in file_sig:
        sep = _detect_sep(filepath)
        df = pd.read_csv(
            filepath,
            sep=sep,
            usecols=lambda c: c.strip() in NEEDED_KPI_COLS,
            low_memory=True,
        )
        df.columns = [c.strip() for c in df.columns]
        dfs.append(df)

    full_df = pd.concat(dfs, ignore_index=True)
    del dfs
    gc.collect()

    full_df["Date_Parsed"] = pd.to_datetime(full_df["Local Date"], errors="coerce")
    full_df.drop(columns=["Local Date"], inplace=True, errors="ignore")

    full_df["Year"] = full_df["Date_Parsed"].dt.year.fillna(0).astype("int16")
    full_df["Month_Sort"] = (full_df["Year"].astype("int32") * 100) + full_df["Date_Parsed"].dt.month.fillna(0).astype("int32")
    full_df["Month_Label"] = full_df["Date_Parsed"].dt.strftime("%b %Y")

    w_sort, _, w_code, w_label = build_sun_sat_week_cols(full_df["Date_Parsed"])
    full_df["Week_Sort"] = w_sort
    full_df["Week_Short"] = w_code
    full_df["Week_Label"] = w_label

    skip_num = set(CAT_COLS) | {"Date_Parsed", "Year", "Month_Sort", "Week_Sort"}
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
    full_df.drop(columns=[c for c in ["Average CQI", "Avg CQI", "CQI"] if c in full_df.columns], inplace=True)

    if "Good CQI (%)" not in full_df.columns:
        full_df["Good CQI (%)"] = pd.Series(float("nan"), index=full_df.index, dtype="float32")

    for c in CAT_COLS:
        if c in full_df.columns:
            full_df[c] = full_df[c].astype("category")

    gc.collect()
    return full_df


VSAT_DATA_FOLDER = "Data_VSAT"
VSAT_KPI_SPECS = [
    ("Transport Usage DL (kbps)", "Transport DL (kbps)", "Transport DL Num", "Transport DL Denum", "kbps", "line", ".2f"),
    ("Transport Usage UL (kbps)", "Transport UL (kbps)", "Transport UL Num", "Transport UL Denum", "kbps", "line", ".2f"),
    ("Signal Quality Factor (dB)", "Signal Quality Factor (dB)", "Signal Quality Factor Num", "Signal Quality Factor Denum", "dB", "line", ".2f"),
    ("Stream Error Rate (%)", "Stream Error Rate (%)", "Stream Error Rate Num", "Stream Error Rate Denum", "%", "line", ".3f"),
    ("Es/No (dB)", "Es/No (dB)", "Es/No Num", "Es/No Denum", "dB", "line", ".2f"),
    ("Ping (ms)", "Ping (ms)", "Ping Num", "Ping Denum", "ms", "line", ".2f"),
]
VSAT_CAT_COLS = [
    "ID Site", "ID Site Opsel", "Nama Site", "Provinsi", "Kab/Kota",
    "Status", "Status Kahar", "Satellite/MW Brand", "Penyedia Transmisi", "Spotbeam/POI",
    "Month_Label", "Week_Short", "Week_Label",
]


def discover_vsat_files() -> list[str]:
    files = []
    candidates = [
        BASE_DIR / "Data_VSAT" / "*.csv",
        BASE_DIR / "data_vsat" / "*.csv",
        BASE_DIR / "*VSAT*.csv",
    ]
    for pat in candidates:
        for f in glob.glob(str(pat)):
            norm = str(f).replace("\\", "/")
            if "/Data_KPI/" not in norm and not norm.startswith("Data_KPI/") and norm not in files:
                files.append(norm)
    return sorted(files)


@st.cache_data(show_spinner=False, max_entries=1)
def load_all_vsat_data_cached(file_sig: tuple, version: str) -> pd.DataFrame:
    if not file_sig:
        return pd.DataFrame()

    needed_cols = {
        "Local Date", "ID Site", "Site ID", "ID Site Opsel", "Site ID Opsel",
        "Nama Site", "Site Name", "Provinsi", "Kab/Kota", "Status", "Status Kahar",
        "Satellite/MW Brand", "Penyedia Transmisi", "Spotbeam/POI",
    }
    for _, raw_c, num_c, den_c, _, _, _ in VSAT_KPI_SPECS:
        needed_cols.update({raw_c, num_c, den_c})

    dfs = []
    for filepath, _ in file_sig:
        try:
            sep = _detect_sep(filepath)
            df = pd.read_csv(
                filepath,
                sep=sep,
                usecols=lambda c: c.strip() in needed_cols,
                low_memory=True,
            )
            df.columns = [c.strip() for c in df.columns]
            if df.empty or "Local Date" not in df.columns:
                continue
            if "ID Site" not in df.columns and "Site ID" in df.columns:
                df["ID Site"] = df["Site ID"]
            if "ID Site Opsel" not in df.columns and "Site ID Opsel" in df.columns:
                df["ID Site Opsel"] = df["Site ID Opsel"]
            if "Nama Site" not in df.columns and "Site Name" in df.columns:
                df["Nama Site"] = df["Site Name"]
            for extra_cat in ["Satellite/MW Brand", "Penyedia Transmisi", "Spotbeam/POI"]:
                if extra_cat not in df.columns:
                    df[extra_cat] = "-"
            dfs.append(df)
        except Exception as e:
            print(f"[VSAT LOAD ERROR] {filepath}: {e}")
            continue

    if not dfs:
        return pd.DataFrame()

    full_v = pd.concat(dfs, ignore_index=True)
    del dfs
    gc.collect()

    raw_dt = full_v["Local Date"].astype(str).str.strip()
    dt_parsed = pd.to_datetime(raw_dt, errors="coerce")
    for fmt in ("%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%Y-%m-%d", "%m-%d-%Y", "%d-%m-%Y"):
        still_na = dt_parsed.isna() & full_v["Local Date"].notna()
        if not still_na.any():
            break
        dt_parsed.loc[still_na] = pd.to_datetime(raw_dt[still_na], format=fmt, errors="coerce")

    full_v["Date_Parsed"] = dt_parsed
    full_v.drop(columns=["Local Date"], inplace=True, errors="ignore")
    full_v = full_v[full_v["Date_Parsed"].notna()].copy()
    if full_v.empty:
        return pd.DataFrame()

    full_v["Year"] = pd.to_numeric(full_v["Date_Parsed"].dt.year, errors="coerce").fillna(0).astype("int16")
    full_v["Month_Sort"] = (
        (full_v["Year"].astype("int32") * 100)
        + pd.to_numeric(full_v["Date_Parsed"].dt.month, errors="coerce").fillna(0).astype("int32")
    )
    full_v["Month_Label"] = full_v["Date_Parsed"].dt.strftime("%b %Y").fillna("-")

    w_sort, _, w_code, w_label = build_sun_sat_week_cols(full_v["Date_Parsed"])
    full_v["Week_Sort"] = w_sort
    full_v["Week_Short"] = w_code
    full_v["Week_Label"] = w_label

    skip_num = set(VSAT_CAT_COLS) | {"Date_Parsed", "Year", "Month_Sort", "Week_Sort"}
    for col in full_v.columns:
        if col not in skip_num:
            full_v[col] = pd.to_numeric(full_v[col], errors="coerce").astype("float32")

    for c in VSAT_CAT_COLS:
        if c in full_v.columns:
            full_v[c] = full_v[c].astype(str).replace({"nan": "-", "None": "-", "": "-"}).astype("category")

    gc.collect()
    return full_v

    full_v["Date_Parsed"] = pd.to_datetime(full_v["Local Date"], errors="coerce")
    full_v.drop(columns=["Local Date"], inplace=True, errors="ignore")
    full_v["Year"] = full_v["Date_Parsed"].dt.year.fillna(0).astype("int16")
    full_v["Month_Sort"] = (full_v["Year"].astype("int32") * 100) + full_v["Date_Parsed"].dt.month.fillna(0).astype("int32")
    full_v["Month_Label"] = full_v["Date_Parsed"].dt.strftime("%b %Y")

    w_sort, _, w_code, w_label = build_sun_sat_week_cols(full_v["Date_Parsed"])
    full_v["Week_Sort"] = w_sort
    full_v["Week_Short"] = w_code
    full_v["Week_Label"] = w_label

    skip_num = set(VSAT_CAT_COLS) | {"Date_Parsed", "Year", "Month_Sort", "Week_Sort"}
    for col in full_v.columns:
        if col not in skip_num:
            full_v[col] = pd.to_numeric(full_v[col], errors="coerce").astype("float32")

    for c in VSAT_CAT_COLS:
        if c in full_v.columns:
            full_v[c] = full_v[c].fillna("-").astype("category")

    gc.collect()
    return full_v

# ---------------------------------------------------------
# 4A. POWER SYSTEM WEEKLY HOURLY LOADER
# ---------------------------------------------------------
POWER_DATA_FOLDER = "Data_Power"
POWER_NUM_COLS = [
    "LVD",
    "Charging 1 (Ampere)", "Charging 2 (Ampere)", "Charging 3 (Ampere)",
    "PV Current 1 (Ampere)", "PV Current 2 (Ampere)", "PV Current 3 (Ampere)",
    "PV Voltage 1 (V)", "PV Voltage 2 (V)", "PV Voltage 3 (V)",
    "Battery Voltage 1 (V)", "Battery Voltage 2 (V)", "Battery Voltage 3 (V)",
    "Bus Voltage (V)",
    "Battery SOC (%)",
    "BTS Power (Watt)", "Trans Power (Watt)",
    "BTS Current (Ampere)", "Trans Current (Ampere)",
]
POWER_CAT_COLS = [
    "ID Site", "ID Site Opsel", "Nama Site", "Provinsi", "Kab/Kota",
    "Status", "Satellite/MW Brand", "Penyedia Transmisi", "Tipe Transmisi",
    "Month_Label", "Week_Short", "Week_Label",
]


def discover_power_files() -> list[str]:
    files = []
    for pat in [f"{POWER_DATA_FOLDER}/*.csv", "data_power/*.csv", "*Power*.csv"]:
        for f in glob.glob(pat):
            norm = f.replace("\\", "/")
            if not norm.startswith(("Data_KPI/", "Data_VSAT/")) and norm not in files:
                files.append(norm)
    return sorted(files)


@st.cache_data(show_spinner=False, max_entries=1)
def load_all_power_data_cached(file_sig: tuple, version: str) -> pd.DataFrame:
    if not file_sig:
        return pd.DataFrame()

    needed_cols = {
        "Local Date", "Local Time", "ID Site", "Site ID", "ID Site Opsel", "Site ID Opsel",
        "Nama Site", "Site Name", "Provinsi", "Kab/Kota", "Status",
        "Satellite/MW Brand", "Penyedia Transmisi", "Tipe Transmisi",
    } | set(POWER_NUM_COLS)

    dfs = []
    for filepath, _ in file_sig:
        sep = _detect_sep(filepath)
        df = pd.read_csv(
            filepath,
            sep=sep,
            usecols=lambda c: c.strip() in needed_cols,
            low_memory=True,
        )
        df.columns = [c.strip() for c in df.columns]
        if "ID Site" not in df.columns and "Site ID" in df.columns:
            df["ID Site"] = df["Site ID"]
        if "ID Site Opsel" not in df.columns and "Site ID Opsel" in df.columns:
            df["ID Site Opsel"] = df["Site ID Opsel"]
        if "Nama Site" not in df.columns and "Site Name" in df.columns:
            df["Nama Site"] = df["Site Name"]
        for extra_cat in ["Satellite/MW Brand", "Penyedia Transmisi", "Tipe Transmisi", "Status"]:
            if extra_cat not in df.columns:
                df[extra_cat] = "-"
        dfs.append(df)

    full_p = pd.concat(dfs, ignore_index=True)
    del dfs
    gc.collect()

    full_p["Date_Parsed"] = pd.to_datetime(full_p["Local Date"], errors="coerce")
    time_str = full_p["Local Time"].astype(str).str.strip() if "Local Time" in full_p.columns else "00:00"
    full_p["DateTime_Parsed"] = pd.to_datetime(
        full_p["Date_Parsed"].dt.strftime("%Y-%m-%d") + " " + time_str,
        errors="coerce",
    ).fillna(full_p["Date_Parsed"])
    full_p.drop(columns=["Local Date", "Local Time"], inplace=True, errors="ignore")

    full_p["Year"] = full_p["Date_Parsed"].dt.year.fillna(0).astype("int16")
    full_p["Month_Sort"] = (full_p["Year"].astype("int32") * 100) + full_p["Date_Parsed"].dt.month.fillna(0).astype("int32")
    full_p["Month_Label"] = full_p["Date_Parsed"].dt.strftime("%b %Y")

    w_sort, _, w_code, w_label = build_sun_sat_week_cols(full_p["Date_Parsed"])
    full_p["Week_Sort"] = w_sort
    full_p["Week_Short"] = w_code
    full_p["Week_Label"] = w_label

    for col in POWER_NUM_COLS:
        if col in full_p.columns:
            full_p[col] = pd.to_numeric(full_p[col], errors="coerce").astype("float32")
        else:
            full_p[col] = pd.Series(float("nan"), index=full_p.index, dtype="float32")

    # Kalkulasi Total Charging Power (Watt) = Bus Voltage * Total Charging Current
    tot_chg_amp = (
        full_p["Charging 1 (Ampere)"].fillna(0.0)
        + full_p["Charging 2 (Ampere)"].fillna(0.0)
        + full_p["Charging 3 (Ampere)"].fillna(0.0)
    )
    has_any_chg = (
        full_p["Charging 1 (Ampere)"].notna()
        | full_p["Charging 2 (Ampere)"].notna()
        | full_p["Charging 3 (Ampere)"].notna()
    )
    v_ref = full_p["Bus Voltage (V)"].fillna(full_p["Battery Voltage 1 (V)"])
    full_p["Total_Charging_Watt"] = (v_ref * tot_chg_amp).where(has_any_chg, float("nan")).astype("float32")
    full_p["Total_Load_Watt"] = (
        full_p["BTS Power (Watt)"].fillna(0.0) + full_p["Trans Power (Watt)"].fillna(0.0)
    ).where(full_p["BTS Power (Watt)"].notna() | full_p["Trans Power (Watt)"].notna(), float("nan")).astype("float32")

    for c in POWER_CAT_COLS:
        if c in full_p.columns:
            full_p[c] = full_p[c].fillna("-").astype("category")

    gc.collect()
    return full_p
    





    
  
    needed_cols = {
        "Local Date", "ID Site", "Site ID", "ID Site Opsel", "Site ID Opsel",
        "Nama Site", "Site Name", "Provinsi", "Kab/Kota", "Status", "Status Kahar",
        "Satellite/MW Brand", "Penyedia Transmisi", "Spotbeam/POI",
    }
    for _, raw_c, num_c, den_c, _, _, _ in VSAT_KPI_SPECS:
        needed_cols.update({raw_c, num_c, den_c})

    dfs = []
    for filepath, _ in file_sig:
        sep = _detect_sep(filepath)
        df = pd.read_csv(
            filepath,
            sep=sep,
            usecols=lambda c: c.strip() in needed_cols,
            low_memory=True,
        )
        df.columns = [c.strip() for c in df.columns]
        if "ID Site" not in df.columns and "Site ID" in df.columns:
            df["ID Site"] = df["Site ID"]
        if "ID Site Opsel" not in df.columns and "Site ID Opsel" in df.columns:
            df["ID Site Opsel"] = df["Site ID Opsel"]
        if "Nama Site" not in df.columns and "Site Name" in df.columns:
            df["Nama Site"] = df["Site Name"]
        for extra_cat in ["Satellite/MW Brand", "Penyedia Transmisi", "Spotbeam/POI"]:
            if extra_cat not in df.columns:
                df[extra_cat] = "-"
        dfs.append(df)

    full_v = pd.concat(dfs, ignore_index=True)
    del dfs
    gc.collect()

    full_v["Date_Parsed"] = pd.to_datetime(full_v["Local Date"], errors="coerce")
    full_v.drop(columns=["Local Date"], inplace=True, errors="ignore")
    full_v["Year"] = full_v["Date_Parsed"].dt.year.fillna(0).astype("int16")
    full_v["Month_Sort"] = (full_v["Year"].astype("int32") * 100) + full_v["Date_Parsed"].dt.month.fillna(0).astype("int32")
    full_v["Month_Label"] = full_v["Date_Parsed"].dt.strftime("%b %Y")

    w_sort, _, w_code, w_label = build_sun_sat_week_cols(full_v["Date_Parsed"])
    full_v["Week_Sort"] = w_sort
    full_v["Week_Short"] = w_code
    full_v["Week_Label"] = w_label

    skip_num = set(VSAT_CAT_COLS) | {"Date_Parsed", "Year", "Month_Sort", "Week_Sort"}
    for col in full_v.columns:
        if col not in skip_num:
            full_v[col] = pd.to_numeric(full_v[col], errors="coerce").astype("float32")

    for c in VSAT_CAT_COLS:
        if c in full_v.columns:
            full_v[c] = full_v[c].fillna("-").astype("category")

    gc.collect()
    return full_v


def discover_ta_files() -> list[str]:
    candidates = []
    for pattern in ["Data_TA/*.csv", "TA/*.csv", "ta/*.csv", "*TA*.csv", "*/*.csv"]:
        for f in glob.glob(pattern):
            norm = f.replace("\\", "/")
            if not norm.startswith("Data_KPI/") and (
                "ta" in os.path.basename(norm).lower() or norm.startswith(("Data_TA/", "TA/", "ta/"))
            ):
                if norm not in candidates:
                    candidates.append(norm)
    return sorted(candidates)


@st.cache_data(show_spinner=False, max_entries=3)
def load_ta_for_site_and_range(site_id: str, start_d, end_d, file_sig: tuple, version: str) -> pd.DataFrame:
    if not file_sig or not site_id:
        return pd.DataFrame()

    needed_ta_cols = {"Local Date", "ID Site", "Site ID"}
    for idx in range(12):
        needed_ta_cols.update({
            f"Timing Advance Index-{idx}",
            f"Timing Advance Index-{idx} Num",
            f"Timing Advance Index-{idx} Denum",
        })

    matched = []
    for filepath, _ in file_sig:
        try:
            sep = _detect_sep(filepath)
            for chunk in pd.read_csv(
                filepath,
                sep=sep,
                usecols=lambda c: c.strip() in needed_ta_cols,
                chunksize=50000,
                low_memory=True,
            ):
                chunk.columns = [c.strip() for c in chunk.columns]
                sid_col = "ID Site" if "ID Site" in chunk.columns else ("Site ID" if "Site ID" in chunk.columns else None)
                if not sid_col:
                    continue
                sub = chunk[chunk[sid_col].astype(str).str.strip() == site_id]
                if sub.empty:
                    continue
                sub = sub.copy()
                sub["Date_Parsed"] = pd.to_datetime(sub["Local Date"], errors="coerce")
                sub = sub[(sub["Date_Parsed"].dt.date >= start_d) & (sub["Date_Parsed"].dt.date <= end_d)]
                if not sub.empty:
                    for idx in range(12):
                        for suffix in ["", " Num", " Denum"]:
                            col = f"Timing Advance Index-{idx}{suffix}"
                            if col in sub.columns:
                                sub[col] = pd.to_numeric(sub[col], errors="coerce").astype("float32")
                    matched.append(sub)
        except Exception:
            continue

    return pd.concat(matched, ignore_index=True) if matched else pd.DataFrame()


def discover_engpar_file() -> str | None:
    for pat in [
        "Engpar/*.xlsx", "Engpar/*.xls", "Engpar/*.csv",
        "Data_Engpar/*.xlsx", "Data_Engpar/*.csv",
        "engpar/*.xlsx", "engpar/*.csv", "*Engpar*.xlsx", "*Engpar*.csv", "*/*.xlsx",
    ]:
        for m in sorted(glob.glob(pat)):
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
            df = pd.read_csv(filepath, sep=_detect_sep(filepath))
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


@st.cache_data(show_spinner=False, max_entries=1)
def precompute_rf_geometry_map(eng_df: pd.DataFrame) -> dict[str, dict]:
    """Precompute RF overshoot & neighbor geometry once for all sites to avoid O(N^2) reruns."""
    if eng_df.empty:
        return {}
    valid_geo = eng_df[eng_df["Lat_Final"].notna() & eng_df["Long_Final"].notna()][
        ["Site ID", "Site Name", "Lat_Final", "Long_Final", "Azimuth", "Horizontal Beam"]
    ].to_dict("records")

    rf_map = {}
    for _, rec in eng_df.iterrows():
        sel_sid = str(rec["Site ID"])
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
            best_d = 1e9
            for nr in valid_geo:
                nsid = str(nr["Site ID"])
                if nsid == sel_sid:
                    continue
                d_km = haversine_km(s_lat, s_lon, float(nr["Lat_Final"]), float(nr["Long_Final"]))
                if d_km < best_d:
                    best_d = d_km
                    nearest_nbr = {
                        "site_id": nsid,
                        "site_name": str(nr["Site Name"]),
                        "dist_km": round(d_km, 2),
                        "bearing": round(initial_bearing_deg(s_lat, s_lon, float(nr["Lat_Final"]), float(nr["Long_Final"])), 1),
                    }
                if d_km <= 5.0:
                    b_to = initial_bearing_deg(s_lat, s_lon, float(nr["Lat_Final"]), float(nr["Long_Final"]))
                    b_back = (b_to + 180.0) % 360.0
                    target_hits = any(angular_diff_deg(az, b_to) <= (hbw / 2.0) for az in az_list)
                    nbr_azs = parse_slash_floats(nr.get("Azimuth", 0), 0.0)
                    nbr_hbw = float(nr["Horizontal Beam"]) if pd.notna(nr["Horizontal Beam"]) else 118.0
                    nbr_hits_back = any(angular_diff_deg(naz, b_back) <= (nbr_hbw / 2.0) for naz in nbr_azs)
                    if target_hits or nbr_hits_back:
                        overlapping_nbrs.append({
                            "site_id": nsid,
                            "site_name": str(nr["Site Name"]),
                            "dist_km": round(d_km, 2),
                            "target_hits": target_hits,
                            "nbr_hits_back": nbr_hits_back,
                        })

        phys_overshoot = (min_tilt == 0.0) or (
            nearest_nbr is not None and main_lobe_km > max(nearest_nbr["dist_km"] * 1.2, 2.5)
        )
        rf_map[sel_sid] = {
            "has_engpar": True,
            "rec": rec.to_dict(),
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
    return rf_map


# ---------------------------------------------------------
# 4B. REGIONAL VISIT EOS LOADER & AUTO 3D DAILY KPI EVALUATOR
# ---------------------------------------------------------
def discover_visit_file() -> str | None:
    preferred = [
        "Data_Visit/Master_Regional_Visit.xlsx",
        "Master_Regional_Visit.xlsx",
        "data_visit/Master_Regional_Visit.xlsx",
    ]
    for p in preferred:
        if os.path.exists(p):
            return p
    for pat in ["Data_Visit/*.xlsx", "data_visit/*.xlsx", "*Regional_Visit*.xlsx"]:
        for m in sorted(glob.glob(pat)):
            if not os.path.basename(m).startswith("~$"):
                return m
    return None


@st.cache_data(show_spinner=False, max_entries=2)
def load_and_enrich_visit_data(filepath: str | None, mtime: float, kpi_sig: tuple, version: str) -> pd.DataFrame:
    if not filepath or not os.path.exists(filepath):
        return pd.DataFrame()
    try:
        df = pd.read_excel(filepath, sheet_name="EOS_Master_Log", engine="openpyxl")
    except Exception:
        return pd.DataFrame()

    if "Site_ID" not in df.columns:
        return pd.DataFrame()

    df = df[df["Site_ID"].notna()].copy()
    if df.empty:
        return df

    keep_cols = [c for c in df.columns if not str(c).startswith("Helper_") and not str(c).startswith("Unnamed:")]
    df = df[keep_cols].copy()

    df["Site_ID_Key"] = df["Site_ID"].astype(str).str.strip().str.upper()
    df["Report_Week"] = df["Report_Week"].astype(str).str.strip()
    df["Provinsi"] = df["Provinsi"].fillna("UNKNOWN").astype(str).str.strip().str.upper()
    df["Problem_Category"] = df["Problem_Category"].fillna("OTHER").astype(str).str.strip().str.upper()
    df["Status_Visit"] = df["Status_Visit"].fillna("NY Visit").astype(str).str.strip()
    df["SLA_Status"] = df["SLA_Status"].fillna("").astype(str).str.strip()

    df["Week_Start_Dt"] = pd.to_datetime(df["Week_Start"], errors="coerce").dt.floor("D")
    df["Week_End_Dt"] = pd.to_datetime(df["Week_End"], errors="coerce").dt.floor("D")
    df["Plan_Visit_Dt"] = pd.to_datetime(df["Plan_Visit_Date"], errors="coerce").dt.floor("D")
    df["Actual_Visit_Dt"] = pd.to_datetime(df["Actual_Visit_Date"], errors="coerce").dt.floor("D")

    df["Weekly_Avail_Avg"] = pd.to_numeric(df["Weekly_Avail_Avg"], errors="coerce")
    df["Post_Mon_Avg"] = pd.to_numeric(df["Post_Mon_Avg"], errors="coerce")

    kpi_df = load_all_kpi_data_cached(kpi_sig, version) if kpi_sig else pd.DataFrame()
    site_groups = {}
    if not kpi_df.empty:
        k_sub = kpi_df[["Site ID", "Date_Parsed", "Availability Num", "Availability Denum", "Availability (%)"]].copy()
        k_sub["Site_ID_Key"] = k_sub["Site ID"].astype(str).str.strip().str.upper()
        k_sub["Date_Dt"] = pd.to_datetime(k_sub["Date_Parsed"], errors="coerce").dt.floor("D")
        daily_site = (
            k_sub.groupby(["Site_ID_Key", "Date_Dt"], as_index=False, observed=True)
            .agg(num=("Availability Num", "sum"), den=("Availability Denum", "sum"), av=("Availability (%)", "mean"))
        )
        daily_site["Daily_Avail"] = (
            (daily_site["num"] / daily_site["den"].replace(0, float("nan"))) * 100.0
        ).fillna(daily_site["av"]).round(2)

        target_sids = set(df["Site_ID_Key"].unique())
        daily_site = daily_site[daily_site["Site_ID_Key"].isin(target_sids)]
        site_groups = {sid: grp.sort_values("Date_Dt") for sid, grp in daily_site.groupby("Site_ID_Key")}

    computed_post = []
    daily_seq_list = []
    auto_status_list = []
    auto_action_list = []
    recovery_type_list = []

    for _, r in df.iterrows():
        sid = r["Site_ID_Key"]
        is_visited = pd.notna(r["Actual_Visit_Dt"])
        ref_dt = (
            r["Actual_Visit_Dt"] if is_visited
            else (r["Week_End_Dt"] if pd.notna(r["Week_End_Dt"]) else r["Plan_Visit_Dt"])
        )

        if pd.isna(ref_dt) or sid not in site_groups:
            computed_post.append(float("nan"))
            daily_seq_list.append("-")
            raw_sla = str(r["SLA_Status"]).upper()
            if raw_sla in ("RESOLVE", "RESOLVED", "CLOSED"):
                auto_status_list.append("Resolved")
                auto_action_list.append("Normal (SLA > 95%)")
                recovery_type_list.append("Visited — Resolved" if is_visited else "Auto Recovery (No Visit)")
            elif raw_sla == "NY RESOLVE":
                auto_status_list.append("NY Resolved")
                auto_action_list.append("Follow-up Corrective Action")
                recovery_type_list.append("Visited — NY Resolved" if is_visited else "NY Visit (True Gap)")
            else:
                auto_status_list.append("No KPI Data")
                auto_action_list.append("Cek ketersediaan raw data KPI")
                recovery_type_list.append("Visited — No KPI Data" if is_visited else "NY Visit (True Gap)")
            continue

        s_grp = site_groups[sid]
        m_start = ref_dt + pd.Timedelta(days=1)
        m_end = ref_dt + pd.Timedelta(days=3)
        win = s_grp[(s_grp["Date_Dt"] >= m_start) & (s_grp["Date_Dt"] <= m_end)].sort_values("Date_Dt")

        if win.empty:
            computed_post.append(float("nan"))
            daily_seq_list.append("-")
            auto_status_list.append("No KPI Data")
            auto_action_list.append("Data harian D+1..D+3 belum tersedia")
            recovery_type_list.append("Visited — No KPI Data" if is_visited else "NY Visit (True Gap)")
            continue

        if win["den"].sum() > 0:
            avg_3d = round(float((win["num"].sum() / win["den"].sum()) * 100.0), 2)
        else:
            avg_3d = round(float(win["Daily_Avail"].mean()), 2)
        computed_post.append(avg_3d)

        vals = [round(float(v), 1) for v in win["Daily_Avail"].tolist()]
        seq_str = " | ".join([f"D{i+1}:{v:.1f}%" for i, v in enumerate(vals)])
        daily_seq_list.append(seq_str)

        above_cnt = sum(1 for v in vals if v > 95.0)
        below_cnt = sum(1 for v in vals if v <= 95.0)
        pre_av = float(r["Weekly_Avail_Avg"]) if pd.notna(r["Weekly_Avail_Avg"]) else float("nan")
        is_recovered_up = (avg_3d > 95.0) or (pd.notna(pre_av) and (avg_3d - pre_av) >= 5.0 and avg_3d >= 90.0)

        if not is_visited:
            if is_recovered_up:
                auto_status_list.append("Auto Recovery")
                auto_action_list.append("Pulih sendiri (tanpa visit) — verifikasi stabilitas & tutup tiket")
                recovery_type_list.append("Auto Recovery (No Visit)")
            else:
                auto_status_list.append("NY Visit")
                auto_action_list.append("Prioritas dispatch visit — belum ter-visit & avail < 95%")
                recovery_type_list.append("NY Visit (True Gap)")
        else:
            if below_cnt == 0 and above_cnt > 0:
                auto_status_list.append("Resolved")
                auto_action_list.append("Closed — Stabil > 95% selama 3D pasca-visit")
                recovery_type_list.append("Visited — Resolved")
            elif above_cnt == 0:
                auto_status_list.append("NY Resolved")
                auto_action_list.append("Escalate / Re-Visit — Availability masih < 95%")
                recovery_type_list.append("Visited — NY Resolved")
            else:
                auto_status_list.append("Monitoring")
                auto_action_list.append("Butuh monitoring tambahan 3 Days (D+4 s/d D+6)")
                recovery_type_list.append("Visited — Monitoring")

    s_comp = pd.Series(computed_post, index=df.index)
    df["Post_Mon_Avg"] = s_comp.combine_first(df["Post_Mon_Avg"])
    df["Post_3D_Daily_Seq"] = daily_seq_list
    df["Auto_3D_Status"] = auto_status_list
    df["Auto_3D_Action"] = auto_action_list
    df["Recovery_Type"] = recovery_type_list
    df["Avail_Delta_3D"] = (df["Post_Mon_Avg"] - df["Weekly_Avail_Avg"]).round(2)

    df["Is_Need_Visit"] = df["Status_Visit"].str.lower() != "no need visit"
    df["Is_Plan_Visit"] = df["Plan_Visit_Dt"].notna()
    df["Is_Unique_Visit"] = df["Actual_Visit_Dt"].notna() & (~df.duplicated(subset=["Site_ID_Key", "Actual_Visit_Dt"], keep="first"))
    df["Is_Auto_Recovery"] = df["Is_Need_Visit"] & (~df["Actual_Visit_Dt"].notna()) & (df["Auto_3D_Status"] == "Auto Recovery")
    df["Is_True_NY_Visit"] = df["Is_Need_Visit"] & (~df["Actual_Visit_Dt"].notna()) & (~df["Is_Auto_Recovery"])

    df["Visit_Record_Status"] = df.apply(
        lambda r: (
            "Auto Recovery (No Visit)" if r["Is_Auto_Recovery"]
            else ("NY Visit (Gap)" if pd.isna(r["Actual_Visit_Dt"])
            else ("Actual Visit Event" if r["Is_Unique_Visit"] else "Duplicate Carryover Log"))
        ),
        axis=1,
    )
    df["Plan_Month"] = df["Plan_Visit_Dt"].dt.strftime("%Y-%m").fillna("")
    df["Actual_Month"] = df["Actual_Visit_Dt"].dt.strftime("%Y-%m").fillna("")
    df["Week_Month"] = df["Week_Start_Dt"].dt.strftime("%Y-%m").fillna("")
    return df


# ---------------------------------------------------------
# 5. LOAD DATASETS & TOP FILTER BAR (GLOBAL UNIFIED FILTER)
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
    rf_geo_map = precompute_rf_geometry_map(engpar_df)

if raw_df.empty:
    st.error(f"Folder `{DATA_FOLDER}/` kosong atau belum terbaca.")
    st.stop()

HAS_TRUE_AVG_CQI = bool(raw_df["Raw_Avg_CQI"].notna().any())

vsat_files = discover_vsat_files()
with st.spinner("Memuat dataset VSAT..."):
    raw_vsat_df = load_all_vsat_data_cached(_get_folder_signature(vsat_files), CACHE_VERSION)

power_files = discover_power_files()
with st.spinner("Memuat dataset Power System..."):
    raw_power_df = load_all_power_data_cached(_get_folder_signature(power_files), CACHE_VERSION)

ub1, ub2 = st.columns([4.2, 0.8])
with ub1:
    _scope_badge = (
        "🔓 Full Access (6 Tabs)"
        if CURRENT_USER["access"] == "ALL"
        else "🔐 Restricted Access (Site-Level KPI, VSAT & Regional Visit EOS)"
    )
    st.markdown(
        f"<div style='background:#F8FAFC;border:1px solid #CBD5E1;border-left:4px solid #1B3281;"
        f"border-radius:8px;padding:6px 12px;font-size:0.80rem;color:#1E293B;'>"
        f"👤 Login sebagai: <b>{html.escape(CURRENT_USER['display_name'])}</b> "
        f"(<code>{html.escape(CURRENT_USER['username'])}</code>) &nbsp;|&nbsp; "
        f"<b>{html.escape(_scope_badge)}</b></div>",
        unsafe_allow_html=True,
    )
with ub2:
    if st.button("🚪 Logout", key="btn_logout_top", use_container_width=True):
        st.session_state["auth_user"] = None
        st.rerun()

with st.expander("🎛️ Filter Operasional Global", expanded=True):
    tf1, tf2, tf3, tf4, tf5, tf6, tf7, tf8 = st.columns([0.80, 1.30, 1.30, 1.15, 1.15, 0.95, 0.95, 0.95])

    years = sorted(raw_df["Year"].dropna().unique().astype(int).tolist())
    with tf1:
        selected_years = st.multiselect("Tahun", years, default=years, key="top_filter_tahun")

    df_year = raw_df[raw_df["Year"].isin(selected_years)]
    all_month_labels = (
        df_year[["Month_Sort", "Month_Label"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Month_Sort")["Month_Label"]
        .astype(str)
        .tolist()
    )
    with tf2:
        selected_months = st.multiselect("Bulan", all_month_labels, default=all_month_labels, key="top_filter_bulan")

    provinces = sorted(df_year["Provinsi"].dropna().astype(str).unique().tolist())
    with tf3:
        selected_provs = st.multiselect("Provinsi", provinces, default=provinces, key="top_filter_provinsi")

    avail_kabs = sorted(
        df_year[df_year["Provinsi"].astype(str).isin(selected_provs)]["Kab/Kota"].dropna().astype(str).unique().tolist()
    )
    with tf4:
        selected_kabs = st.multiselect("Kab/Kota (Opsional)", avail_kabs, default=[], key="top_filter_kab")

    brand_set = set(df_year["Satellite/MW Brand"].dropna().astype(str).unique().tolist())
    if isinstance(raw_vsat_df, pd.DataFrame) and not raw_vsat_df.empty and "Satellite/MW Brand" in raw_vsat_df.columns:
        brand_set.update([b for b in raw_vsat_df["Satellite/MW Brand"].dropna().astype(str).unique() if b != "-"])
    brands_all = sorted(brand_set)
    with tf5:
        selected_brands = st.multiselect("Satellite/MW Brand", brands_all, default=brands_all, key="top_filter_brand")

    statuses = sorted(df_year["Status"].dropna().astype(str).unique().tolist())
    with tf6:
        selected_status = st.multiselect("Status BAPL", statuses, default=statuses, key="top_filter_bapl")

    kahar_list = sorted(df_year["Status Kahar"].dropna().astype(str).unique().tolist())
    with tf7:
        selected_kahar = st.multiselect("Status Kahar", kahar_list, default=kahar_list, key="top_filter_kahar")

    with tf8:
        sla_threshold = st.slider("Baseline SLA (%)", 90.0, 99.5, 95.0, 0.5, key="top_filter_sla")

if "selected_months" not in locals():
    selected_months = all_month_labels if "all_month_labels" in locals() else []
if "selected_provs" not in locals():
    selected_provs = provinces if "provinces" in locals() else []
if "selected_brands" not in locals():
    selected_brands = brands_all if "brands_all" in locals() else []
if "selected_status" not in locals():
    selected_status = statuses if "statuses" in locals() else []
if "selected_kahar" not in locals():
    selected_kahar = kahar_list if "kahar_list" in locals() else [] 

# --------------------------------------------------------- 
# mask_global = (
# --------------------------------------------------------- 


if df_year.empty:
    st.warning("Tidak ada data KPI untuk tahun yang dipilih.")
    st.stop()

m_month = df_year["Month_Label"].astype(str).isin(selected_months) if selected_months else pd.Series(True, index=df_year.index)
m_prov = df_year["Provinsi"].astype(str).isin(selected_provs) if selected_provs else pd.Series(True, index=df_year.index)
m_brand = df_year["Satellite/MW Brand"].astype(str).isin(selected_brands) if selected_brands else pd.Series(True, index=df_year.index)
m_status = df_year["Status"].astype(str).isin(selected_status) if selected_status else pd.Series(True, index=df_year.index)
m_kahar = df_year["Status Kahar"].astype(str).isin(selected_kahar) if selected_kahar else pd.Series(True, index=df_year.index)

mask_global = m_month & m_prov & m_brand & m_status & m_kahar
if selected_kabs:
    mask_global = mask_global & df_year["Kab/Kota"].astype(str).isin(selected_kabs)

filtered_df = df_year[mask_global]
if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter saat ini.")
    st.stop()


filtered_df = df_year[mask_global]
if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan kombinasi filter saat ini.")
    st.stop()


# ---------------------------------------------------------
# 6. LIGHTWEIGHT AGGREGATION & RCA ENGINE
# ---------------------------------------------------------
nan_val = float("nan")


def get_valid_acc_mask(df_in: pd.DataFrame) -> pd.Series:
    return (df_in["Availability (%)"].fillna(0.0) > 0) & (
        (df_in["Accessibility (%)"].fillna(0.0) > 0) | (df_in["RRC Setup SR Denum"].fillna(0.0) > 0)
    )


def get_valid_ret_mask(df_in: pd.DataFrame) -> pd.Series:
    return (df_in["Availability (%)"].fillna(0.0) > 0) & (
        (df_in["Retainability (%)"].fillna(0.0) > 0) | (df_in["Retainability Denum"].fillna(0.0) > 0)
    )


def build_site_summary(df_source: pd.DataFrame) -> pd.DataFrame:
    """Memory-lean site summary without cloning full DataFrame or adding 18 extra columns."""
    valid_acc = get_valid_acc_mask(df_source)
    valid_ret = get_valid_ret_mask(df_source)

    tmp = pd.DataFrame({
        "Site ID": df_source["Site ID"],
        "Site ID Opsel": df_source["Site ID Opsel"],
        "Site Name": df_source["Site Name"],
        "Provinsi": df_source["Provinsi"],
        "Kab/Kota": df_source["Kab/Kota"],
        "Status": df_source["Status"],
        "Satellite/MW Brand": df_source["Satellite/MW Brand"],
        "Date_Parsed": df_source["Date_Parsed"],
        "Avail_Num": df_source["Availability Num"],
        "Avail_Denum": df_source["Availability Denum"],
        "RRC_Num": df_source["RRC Setup SR Num"].where(valid_acc, nan_val),
        "RRC_Den": df_source["RRC Setup SR Denum"].where(valid_acc, nan_val),
        "ERAB_Num": df_source["ERAB Setup SR Num"].where(valid_acc, nan_val),
        "ERAB_Den": df_source["ERAB Setup SR Denum"].where(valid_acc, nan_val),
        "S1_Num": df_source["S1 Signaling SR Num"].where(valid_acc, nan_val),
        "S1_Den": df_source["S1 Signaling SR Denum"].where(valid_acc, nan_val),
        "Acc_Pct": df_source["Accessibility (%)"].where(valid_acc & (df_source["Accessibility (%)"] > 0), nan_val),
        "Ret_Num": df_source["Retainability Num"].where(valid_ret, nan_val),
        "Ret_Den": df_source["Retainability Denum"].where(valid_ret, nan_val),
        "Ret_Pct": df_source["Retainability (%)"].where(valid_ret & (df_source["Retainability (%)"] > 0), nan_val),
        "Payload": df_source["Traffic/Payload (MB)"].fillna(0.0),
        "DL_Thp": df_source["User Throughput DL (Mbps)"].fillna(0.0),
        "DL_Cell_Thp": df_source["Cell Throughput DL (Mbps)"].fillna(0.0),
        "DL_PRB": df_source["DL PRB Utilization (%)"].fillna(0.0),
        "UL_PRB": df_source["UL PRB Utilization (%)"].fillna(0.0),
        "Avg_CQI": df_source["Raw_Avg_CQI"].fillna(0.0),
        "Good_CQI": df_source["Good CQI (%)"].fillna(0.0),
        "Max_User": df_source["Max Active User"].fillna(0.0),
        "Is_Down": (df_source["Availability (%)"].fillna(0.0) == 0).astype("int16"),
        "Is_Flap": ((df_source["Availability (%)"] > 0) & (df_source["Availability (%)"] < 95.0)).astype("int16"),
    })

    summary = tmp.groupby(
        ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"],
        as_index=False,
        observed=True,
    ).agg(
        Total_Days=("Date_Parsed", "nunique"),
        Avail_Num=("Avail_Num", "sum"),
        Avail_Denum=("Avail_Denum", "sum"),
        RRC_Num=("RRC_Num", "sum"),
        RRC_Den=("RRC_Den", "sum"),
        ERAB_Num=("ERAB_Num", "sum"),
        ERAB_Den=("ERAB_Den", "sum"),
        S1_Num=("S1_Num", "sum"),
        S1_Den=("S1_Den", "sum"),
        Ret_Num=("Ret_Num", "sum"),
        Ret_Den=("Ret_Den", "sum"),
        Access_Mean=("Acc_Pct", "mean"),
        Retain_Mean=("Ret_Pct", "mean"),
        Payload_GB=("Payload", lambda x: x.sum() / 1024.0),
        DL_Thp_Mbps=("DL_Thp", "mean"),
        DL_Cell_Thp_Mbps=("DL_Cell_Thp", "mean"),
        DL_PRB_Util=("DL_PRB", "mean"),
        UL_PRB_Util=("UL_PRB", "mean"),
        Avg_CQI=("Avg_CQI", "mean"),
        Good_CQI=("Good_CQI", "mean"),
        Max_Active_User=("Max_User", "max"),
        Down_Days=("Is_Down", "sum"),
        Flap_Days=("Is_Flap", "sum"),
    )
    del tmp

    for c_str in ["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"]:
        summary[c_str] = summary[c_str].astype(str)

    summary["Availability (%)"] = (summary["Avail_Num"] / summary["Avail_Denum"].replace(0, nan_val) * 100).fillna(0.0).round(2)
    summary["RRC SR (%)"] = (summary["RRC_Num"] / summary["RRC_Den"].replace(0, nan_val) * 100).round(2)
    summary["ERAB SR (%)"] = (summary["ERAB_Num"] / summary["ERAB_Den"].replace(0, nan_val) * 100).round(2)
    summary["S1 SR (%)"] = (summary["S1_Num"] / summary["S1_Den"].replace(0, nan_val) * 100).round(2)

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
    summary["Accessibility (%)"] = w_acc.fillna(summary["Access_Mean"]).round(2)
    summary.loc[(summary["Availability (%)"] <= 0) | (summary["Accessibility (%)"] <= 0), "Accessibility (%)"] = nan_val

    w_ret = summary["Ret_Num"] / summary["Ret_Den"].replace(0, nan_val) * 100
    summary["Retainability (%)"] = w_ret.fillna(summary["Retain_Mean"]).round(2)
    summary.loc[(summary["Availability (%)"] <= 0) | (summary["Retainability (%)"] <= 0), "Retainability (%)"] = nan_val

    summary["eRAB Drop Rate (%)"] = (100.0 - summary["Retainability (%)"]).clip(lower=0).round(2)
    summary["Payload (GB)"] = summary["Payload_GB"].fillna(0.0).round(2)
    summary["DL Thp (Mbps)"] = summary["DL_Thp_Mbps"].fillna(0.0).round(2)
    summary["DL Cell Thp (Mbps)"] = summary["DL_Cell_Thp_Mbps"].fillna(0.0).round(2)
    summary["DL PRB (%)"] = summary["DL_PRB_Util"].fillna(0.0).round(2)
    summary["UL PRB (%)"] = summary["UL_PRB_Util"].fillna(0.0).round(2)
    summary["Avg CQI"] = summary["Avg_CQI"].fillna(0.0).round(2)
    summary["Good CQI (%)"] = summary["Good_CQI"].fillna(0.0).round(2)
    summary["Max Active User"] = summary["Max_Active_User"].fillna(0).round(0)
    summary["Prov"] = summary["Provinsi"].map(lambda p: PROV_SHORT.get(p, p))
    summary["Label"] = summary["Site ID"] + " (" + summary["Site Name"].str[:14] + ")"
    return summary


def compute_ta_summary_for_site(ta_df_sub: pd.DataFrame) -> dict | None:
    if ta_df_sub.empty:
        return None
    rows, tot_samples, weighted_dist_sum = [], 0.0, 0.0
    for idx, label, mid_km in TA_BIN_META:
        num_c, den_c, pct_c = f"Timing Advance Index-{idx} Num", f"Timing Advance Index-{idx} Denum", f"Timing Advance Index-{idx}"
        if num_c in ta_df_sub.columns and den_c in ta_df_sub.columns and ta_df_sub[den_c].sum() > 0:
            n_val = float(ta_df_sub[num_c].sum())
            pct = (n_val / float(ta_df_sub[den_c].sum())) * 100.0
        elif pct_c in ta_df_sub.columns:
            n_val, pct = 0.0, float(ta_df_sub[pct_c].mean())
        else:
            n_val, pct = 0.0, 0.0
        rows.append({"Index": idx, "Bucket": label, "Mid_Km": mid_km, "Samples": int(round(n_val)), "Share (%)": round(pct, 2)})
        tot_samples += n_val
        weighted_dist_sum += pct * mid_km

    dist_df = pd.DataFrame(rows)
    cum, p90_km = 0.0, 0.5
    for r in rows:
        cum += r["Share (%)"]
        if cum >= 90.0:
            p90_km = r["Mid_Km"]
            break

    return {
        "df": dist_df,
        "near_pct": round(float(dist_df[dist_df["Index"] <= 3]["Share (%)"].sum()), 2),
        "mid_pct": round(float(dist_df[(dist_df["Index"] >= 4) & (dist_df["Index"] <= 5)]["Share (%)"].sum()), 2),
        "far_pct": round(float(dist_df[dist_df["Index"] >= 6]["Share (%)"].sum()), 2),
        "extreme_far_pct": round(float(dist_df[dist_df["Index"] >= 8]["Share (%)"].sum()), 2),
        "p90_km": round(p90_km, 2),
        "avg_ta_km": round(weighted_dist_sum / 100.0, 2),
        "total_samples": int(round(tot_samples)),
    }


def _to_float(val, default: float) -> float:
    if val is None or pd.isna(val):
        return default
    try:
        num = float(val)
        return default if math.isnan(num) or math.isinf(num) else num
    except (ValueError, TypeError):
        return default


def _fmt_pct2(val, default: float = 100.0) -> str:
    if val is None:
        return f"{default:.2f}"
    try:
        if pd.isna(val):
            return f"{default:.2f}"
    except Exception:
        pass
    cleaned = val.replace("%", "").replace(",", ".").strip() if isinstance(val, str) else val
    try:
        num = float(cleaned)
        if math.isnan(num) or math.isinf(num):
            return f"{default:.2f}"
        return f"{num:.2f}"
    except (ValueError, TypeError):
        return str(val)


def diagnose_site_rca(row) -> pd.Series:
    rf_geo = rf_geo_map.get(str(row["Site ID"]), {"has_engpar": False})
    has_phys_overshoot = rf_geo.get("phys_overshoot", False)
    has_nbr_overlap = len(rf_geo.get("overlapping_nbrs", [])) > 0

    av = _to_float(row.get("Availability (%)"), 0.0)
    acc = _to_float(row.get("Accessibility (%)"), nan_val)
    ret = _to_float(row.get("Retainability (%)"), nan_val)
    rrc = _to_float(row.get("RRC SR (%)"), 100.0)
    erab = _to_float(row.get("ERAB SR (%)"), 100.0)
    s1 = _to_float(row.get("S1 SR (%)"), 100.0)
    dl_prb = _to_float(row.get("DL PRB (%)"), 0.0)
    ul_prb = _to_float(row.get("UL PRB (%)"), 0.0)
    good_cqi = _to_float(row.get("Good CQI (%)"), 100.0)
    users = _to_float(row.get("Max Active User"), 0.0)
    down_d = int(_to_float(row.get("Down_Days"), 0))
    flap_d = int(_to_float(row.get("Flap_Days"), 0))
    tot_d = max(int(_to_float(row.get("Total_Days"), 1)), 1)

    comp_map = {"RRC Setup SR": rrc, "E-RAB Setup SR": erab, "S1 Signaling SR": s1}
    weakest_acc_comp = min(comp_map, key=comp_map.get)
    weakest_acc_val = float(comp_map[weakest_acc_comp])

    if pd.isna(acc) or av <= 0:
        acc_rca, acc_action = "Excluded (Full Sitedown / No Active Data)", "Pulihkan Availability site terlebih dahulu sebelum evaluasi Accessibility"
    elif acc >= 95.0:
        acc_rca = "Normal (>= 95%)"
        acc_action = "Normal (>=95%), namun disarankan RET down-tilt 1°–2° untuk cegah overshoot ke neighbor" if has_phys_overshoot else "Maintain parameter & monitoring"
    elif weakest_acc_comp == "S1 Signaling SR" or (s1 < 98.0 and s1 <= erab):
        acc_rca, acc_action = "Satellite / S1 Backhaul Instability (Jitter / Packet Loss)", "Cek latency/packet loss VSAT & S1-MME link stability"
    elif dl_prb >= 70.0 or users >= 60:
        acc_rca, acc_action = f"Traffic & PRB Congestion ({weakest_acc_comp} Drop)", "Optimasi admission control, load balancing & cek kapasitas PRB"
    elif has_phys_overshoot or has_nbr_overlap or good_cqi < 75.0 or ul_prb >= 50.0:
        acc_rca = f"Overshoot / Surrounding Overlap ({weakest_acc_comp} = {_fmt_pct2(weakest_acc_val, 100.0)}%)"
        acc_action = "Prioritas: Adjust RET down-tilt 1°–3° untuk batasi spillover ke surrounding site; sekunder: audit timer T300/T302 FiberHome"
    elif av < 98.0:
        acc_rca, acc_action = f"Cell Availability Flap / Node Reset ({weakest_acc_comp} Drop)", "Cek alarm power/solar & log reboot eNodeB saat jam drop"
    else:
        acc_rca = f"RRC / Radio Setup Failure ({weakest_acc_comp} = {_fmt_pct2(weakest_acc_val, 100.0)}%)"
        acc_action = "Prioritas: Evaluasi RET down-tilt (cegah sporadic distant UE capture) & audit timer T300/T302 / trace cause code FiberHome"

    if pd.isna(ret) or av <= 0:
        ret_rca, ret_action = "Excluded (Full Sitedown / No Active Data)", "Pulihkan Availability site terlebih dahulu sebelum evaluasi Retainability"
    elif ret >= 95.0:
        ret_rca, ret_action = "Normal (>= 95%)", "Maintain parameter & monitoring"
    elif s1 < 98.5:
        ret_rca, ret_action = "Satellite / S1 Link Drop (Transport Release)", "Periksa link satelit (rain fade / modem reset) & S1 path"
    elif has_phys_overshoot or has_nbr_overlap or good_cqi < 75.0 or ul_prb >= 50.0:
        ret_rca = "Radio Link Failure (Overshoot / Surrounding Overlap / Poor CQI)"
        ret_action = "Prioritas: Adjust RET down-tilt (G-Net Tilt) & cek handover margin ke neighbor; sekunder: RLF timer T310/N310"
    elif dl_prb >= 70.0 or users >= 60:
        ret_rca, ret_action = "High Load / Resource Pre-emption Drop", "Evaluasi QoS pre-emption & kapasitas user aktif"
    elif av < 98.0 and (down_d > 0 or flap_d > 0):
        ret_rca, ret_action = "Abrupt Cell Outage / Power Reset (Session Terputus)", "Investigasi kestabilan power supply / rectifier / VSAT modem"
    else:
        ret_rca = f"Abnormal Radio Release (eRAB Drop {_fmt_pct2(100 - _to_float(ret, 100.0), 0.0)}%)"
        ret_action = "Cek top release cause counter (Radio vs Transport vs OM) & evaluasi RET tilt"

    if av == 0:
        avail_rca, avail_action = f"Full Sitedown ({down_d}/{tot_d} Hari Down Total)", "Prioritas dispatch FLM: cek power/solar, baterai & perangkat modem/RRU"
    elif av < 95.0:
        if down_d > 0:
            avail_rca, avail_action = f"Partial Outage ({down_d} Hari Down + {flap_d} Hari Flap)", "Investigasi historis outage & kestabilan sistem daya/transmisi"
        else:
            avail_rca, avail_action = f"Intermittent Flap ({flap_d} Hari < 95%, Tanpa Full Down)", "Cek fluktuasi link satelit / transmisi MW & tegangan baterai malam hari"
    else:
        avail_rca, avail_action = "Normal (>= 95%)", "Normal"

    return pd.Series({
        "Weakest Acc Comp": weakest_acc_comp,
        "Accessibility RCA": acc_rca,
        "Accessibility Action": acc_action,
        "Retainability RCA": ret_rca,
        "Retainability Action": ret_action,
        "Availability RCA": avail_rca,
        "Availability Action": avail_action,
    })


def format_period_delta(curr_val: int, prev_val: int, prev_label: str):
    diff = curr_val - prev_val
    return (f"0 vs {prev_label} ({prev_val} site)", "off") if diff == 0 else (f"{diff:+d} vs {prev_label} ({prev_val} site)", "inverse")


def render_worst_avail_html(df_rows: pd.DataFrame, height_px: int = 445) -> str:
    if df_rows.empty:
        return f"<div class='sla-tbl-wrap' style='height:{height_px}px;display:flex;align-items:center;justify-content:center;color:#64748B;font-size:11px;'>Tidak ada site di bawah threshold SLA</div>"
    rows_html = []
    for _, r in df_rows.iterrows():
        av = float(r["Availability (%)"]) if pd.notna(r["Availability (%)"]) else 0.0
        fill_w = round(44.0 * (min(max(av, 0.0), 100.0) / 100.0), 1)
        bar_color = "#E15759" if av < 80.0 else "#4E79A7"
        fill_svg = f"<rect x='0' y='0' width='{fill_w}' height='6' rx='3' fill='{bar_color}'/>" if fill_w > 0 else ""
        bar_svg = f"<svg width='44' height='6' viewBox='0 0 44 6' style='vertical-align:middle;margin-right:6px;'><rect x='0' y='0' width='44' height='6' rx='3' fill='#E2E8F0'/>{fill_svg}</svg>"
        sname = html.escape(str(r["Site Name"]))
        rows_html.append(
            f"<tr><td style='width:15%;font-weight:600;color:#475569;'>{html.escape(str(r['Prov']))}</td>"
            f"<td style='width:20%;font-family:monospace;'>{html.escape(str(r['Site ID']))}</td>"
            f"<td style='width:37%;' title='{sname}'>{sname}</td>"
            f"<td style='width:28%;text-align:right;'>{bar_svg}<b>{av:.2f}%</b></td></tr>"
        )
    return (
        f"<div class='sla-tbl-wrap' style='height:{height_px}px;'><table class='sla-tbl'>"
        f"<thead><tr><th style='width:15%;'>Prov</th><th style='width:20%;'>Site ID</th><th style='width:37%;'>Site Name</th><th style='width:28%;text-align:right;'>Avail (%)</th></tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table></div>"
    )


def render_history_down_html(df_rows: pd.DataFrame, height_px: int = 212) -> str:
    if df_rows.empty:
        return f"<div class='sla-tbl-wrap' style='height:{height_px}px;display:flex;align-items:center;justify-content:center;color:#64748B;font-size:11px;'>Tidak ada site mengalami down pada periode ini</div>"
    rows_html = []
    for _, r in df_rows.iterrows():
        sname = html.escape(str(r["Site Name"]))
        av = float(r["Availability (%)"]) if pd.notna(r["Availability (%)"]) else 0.0
        rows_html.append(
            f"<tr><td style='width:15%;font-weight:600;color:#475569;'>{html.escape(str(r['Prov']))}</td>"
            f"<td style='width:20%;font-family:monospace;'>{html.escape(str(r['Site ID']))}</td>"
            f"<td style='width:35%;' title='{sname}'>{sname}</td>"
            f"<td style='width:15%;text-align:right;color:#E15759;font-weight:700;'>{int(r['Down_Days'])} hr</td>"
            f"<td style='width:15%;text-align:right;'>{av:.1f}%</td></tr>"
        )
    return (
        f"<div class='sla-tbl-wrap' style='height:{height_px}px;'><table class='sla-tbl'>"
        f"<thead><tr><th style='width:15%;'>Prov</th><th style='width:20%;'>Site ID</th><th style='width:35%;'>Site Name</th><th style='width:15%;text-align:right;'>Down</th><th style='width:15%;text-align:right;'>Avail</th></tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table></div>"
    )


site_meta_df = (
    filtered_df[["Site ID", "Site ID Opsel", "Site Name", "Provinsi", "Kab/Kota", "Status", "Satellite/MW Brand"]]
    .drop_duplicates(subset=["Site ID"])
    .copy()
)
for _col in site_meta_df.columns:
    site_meta_df[_col] = (
        site_meta_df[_col]
        .astype(str)
        .replace({"nan": "-", "None": "-", "<NA>": "-", "nat": "-", "NaT": "-"})
        .fillna("-")
    )

# ---------------------------------------------------------
# 7. MAIN NAVIGATION TABS (VSAT DI SEBELAH SITE-LEVEL KPI)
# ---------------------------------------------------------
IS_FULL_ACCESS = CURRENT_USER.get("access") == "ALL"

if IS_FULL_ACCESS:
    tab_prov, tab_site, tab_vsat, tab_power, tab_analisa, tab_imp, tab_visit = st.tabs(
        [
            "🗺️ Dashboard Provinsi & SLA",
            "📡 Site-Level KPI Monitor",
            "🛰️ Data VSAT Monitoring",
            "🔋 Power System Monitoring",
            "🧠 Analisa KPI & Root Cause",
            "📈 Site Improvement",
            "🚐 Regional Visit EOS",
        ]
    )
else:
    tab_prov = None
    tab_analisa = None
    tab_imp = None
    tab_site, tab_vsat, tab_power, tab_visit = st.tabs(
        [
            "📡 Site-Level KPI Monitor",
            "🛰️ Data VSAT Monitoring",
            "🔋 Power System Monitoring",
            "🚐 Regional Visit EOS",
        ]
    )
# =========================================================
# TAB 1: DASHBOARD PROVINSI & SLA
# =========================================================
if tab_prov is not None:
  with tab_prov:
      month_list_desc = (
          filtered_df[["Month_Sort", "Month_Label"]]
          .dropna().drop_duplicates().sort_values("Month_Sort", ascending=False)["Month_Label"]
          .astype(str).tolist()
      )
      avail_weeks_sorted = (
          filtered_df[["Week_Sort", "Week_Label", "Week_Short"]]
          .dropna().drop_duplicates().sort_values("Week_Sort", ascending=False)
      )
      week_list_desc = avail_weeks_sorted["Week_Label"].astype(str).tolist()

      min_d_prov = filtered_df["Date_Parsed"].min().date()
      max_d_prov = filtered_df["Date_Parsed"].max().date()

      with st.container(border=True):
          f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns([0.80, 1.45, 1.10, 0.85, 0.72])
          with f_col1:
              period_mode = st.radio("⏱️ Mode Periode:", ["Monthly", "Weekly"], horizontal=True, key="prov_period_mode")

          if period_mode == "Monthly":
              with f_col2:
                  focus_month = st.selectbox("📅 Bulan Fokus:", month_list_desc, index=0, key="prov_focus_month")
              focus_df = filtered_df[filtered_df["Month_Label"].astype(str) == focus_month]
              focus_badge_label, file_tag = focus_month, focus_month.replace(" ", "_")

              curr_idx = month_list_desc.index(focus_month)
              prev_month_label = month_list_desc[curr_idx + 1] if curr_idx + 1 < len(month_list_desc) else None
              prev_df = filtered_df[filtered_df["Month_Label"].astype(str) == prev_month_label] if prev_month_label else pd.DataFrame()
              prev_compare_label = prev_month_label
          else:
              with f_col2:
                  selected_weeks = st.multiselect(
                      "📅 Pilih Week (Min–Sab, Multi-Select):",
                      week_list_desc,
                      default=[week_list_desc[0]] if week_list_desc else [],
                      key="prov_focus_weeks",
                  )
              if not selected_weeks:
                  st.info("Pilih minimal 1 minggu pada dropdown di atas.")
                  st.stop()

              focus_df = filtered_df[filtered_df["Week_Label"].astype(str).isin(selected_weeks)]
              sel_wk_rows = avail_weeks_sorted[avail_weeks_sorted["Week_Label"].astype(str).isin(selected_weeks)].sort_values("Week_Sort")
              sel_wk_sorts = sel_wk_rows["Week_Sort"].tolist()
              short_names = sel_wk_rows["Week_Short"].astype(str).tolist()

              focus_badge_label = (
                  selected_weeks[0] if len(short_names) == 1
                  else (", ".join(short_names) if len(short_names) <= 3 else f"{len(short_names)} Weeks ({short_names[0]}..{short_names[-1]})")
              )
              file_tag = "_".join(short_names)

              all_weeks_asc = avail_weeks_sorted.sort_values("Week_Sort")["Week_Sort"].tolist()
              e_idx = all_weeks_asc.index(sel_wk_sorts[0]) if sel_wk_sorts[0] in all_weeks_asc else 0
              prev_wps = all_weeks_asc[max(0, e_idx - len(sel_wk_sorts)):e_idx]
              if prev_wps:
                  prev_df = filtered_df[filtered_df["Week_Sort"].isin(prev_wps)]
                  prev_shorts = avail_weeks_sorted[avail_weeks_sorted["Week_Sort"].isin(prev_wps)].sort_values("Week_Sort")["Week_Short"].astype(str).tolist()
                  prev_compare_label = prev_shorts[0] if len(prev_shorts) == 1 else f"{len(prev_shorts)} wk prev"
              else:
                  prev_df, prev_compare_label = pd.DataFrame(), None

          with f_col3:
              trend_date_range = st.date_input(
                  "📈 Rentang Tren (Bar & Line):",
                  value=(min_d_prov, max_d_prov),
                  min_value=min_d_prov,
                  max_value=max_d_prov,
                  key="prov_trend_dates",
              )
          with f_col4:
              map_granularity = st.radio("🗺️ Level Map:", ["Provinsi", "Kab/Kota"], horizontal=True, key="prov_map_level")
          with f_col5:
              render_capture_button("SLA_KPI_Report", file_tag, "report-capture-start", "report-capture-end")

      if isinstance(trend_date_range, (tuple, list)) and len(trend_date_range) == 2:
          t_start, t_end = trend_date_range[0], trend_date_range[1]
      elif isinstance(trend_date_range, (tuple, list)) and len(trend_date_range) == 1:
          t_start = t_end = trend_date_range[0]
      else:
          t_start = t_end = trend_date_range

      daily_scope_df = filtered_df[(filtered_df["Date_Parsed"].dt.date >= t_start) & (filtered_df["Date_Parsed"].dt.date <= t_end)]

      st.markdown('<div id="report-capture-start"></div>', unsafe_allow_html=True)

      st.markdown(
          render_collab_banner(
              "DASHBOARD MONITORING SLA & KPI NETWORK — PAKET 6",
              f"Periode Laporan: <b>{html.escape(focus_badge_label)}</b> &nbsp;|&nbsp; Total Site Aktif: <b>{focus_df['Site ID'].nunique()} Site</b>",
          ),
          unsafe_allow_html=True,
      )

      focus_site_sum = build_site_summary(focus_df)

      sla_threshold = float(locals().get("sla_threshold", 95.0))
      
      df_sitedown_contrib = focus_site_sum[focus_site_sum["Availability (%)"] == 0].sort_values(["Down_Days", "Site ID"], ascending=[False, True])
      df_avail_contrib = focus_site_sum[focus_site_sum["Availability (%)"] < sla_threshold].sort_values("Availability (%)", ascending=True)
      df_access_contrib = focus_site_sum[
          (focus_site_sum["Availability (%)"] > 0) & focus_site_sum["Accessibility (%)"].notna()
          & (focus_site_sum["Accessibility (%)"] > 0) & (focus_site_sum["Accessibility (%)"] < sla_threshold)
      ].sort_values("Accessibility (%)", ascending=True)
      df_retain_contrib = focus_site_sum[
          (focus_site_sum["Availability (%)"] > 0) & focus_site_sum["Retainability (%)"].notna()
          & (focus_site_sum["Retainability (%)"] > 0) & (focus_site_sum["Retainability (%)"] < sla_threshold)
      ].sort_values("Retainability (%)", ascending=True)

      sitedown_curr, avail_breach_curr = len(df_sitedown_contrib), len(df_avail_contrib)
      access_breach_curr, retain_breach_curr = len(df_access_contrib), len(df_retain_contrib)

      if prev_compare_label and not prev_df.empty:
          prev_site_sum = build_site_summary(prev_df)
          down_delta_str, down_delta_col = format_period_delta(sitedown_curr, int((prev_site_sum["Availability (%)"] == 0).sum()), prev_compare_label)
          avail_delta_str, avail_delta_col = format_period_delta(avail_breach_curr, int((prev_site_sum["Availability (%)"] < sla_threshold).sum()), prev_compare_label)
          access_delta_str, access_delta_col = format_period_delta(
              access_breach_curr,
              int(((prev_site_sum["Availability (%)"] > 0) & prev_site_sum["Accessibility (%)"].notna() & (prev_site_sum["Accessibility (%)"] > 0) & (prev_site_sum["Accessibility (%)"] < sla_threshold)).sum()),
              prev_compare_label,
          )
          retain_delta_str, retain_delta_col = format_period_delta(
              retain_breach_curr,
              int(((prev_site_sum["Availability (%)"] > 0) & prev_site_sum["Retainability (%)"].notna() & (prev_site_sum["Retainability (%)"] > 0) & (prev_site_sum["Retainability (%)"] < sla_threshold)).sum()),
              prev_compare_label,
          )
          del prev_site_sum
      else:
          down_delta_str, down_delta_col = "Periode awal data", "off"
          avail_delta_str = access_delta_str = retain_delta_str = f"dari {len(focus_site_sum)} site aktif"
          avail_delta_col = access_delta_col = retain_delta_col = "off"

      export_base_cols = [
          "Provinsi", "Kab/Kota", "Site ID", "Site ID Opsel", "Site Name",
          "Status", "Satellite/MW Brand", "Total_Days", "Down_Days",
          "Availability (%)", "Accessibility (%)", "RRC SR (%)", "ERAB SR (%)", "S1 SR (%)",
          "Retainability (%)", "eRAB Drop Rate (%)", "Payload (GB)", "DL PRB (%)", "Good CQI (%)", "Max Active User",
      ]

      sc1, sc2, sc3, sc4 = st.columns(4)
      for col_w, lbl, val_cnt, d_str, d_col, df_exp, fname, k_btn in [
          (sc1, f"🔴 Sitedown (Full Period) — {focus_badge_label}", sitedown_curr, down_delta_str, down_delta_col, df_sitedown_contrib, f"sitedown_sites_{file_tag}.csv", "dl_sc_sitedown"),
          (sc2, f"⚠️ SLA Availability < {sla_threshold:.0f}% — {focus_badge_label}", avail_breach_curr, avail_delta_str, avail_delta_col, df_avail_contrib, f"sla_avail_breach_{file_tag}.csv", "dl_sc_avail"),
          (sc3, f"📶 SLA Accessibility < {sla_threshold:.0f}% — {focus_badge_label}", access_breach_curr, access_delta_str, access_delta_col, df_access_contrib, f"sla_access_breach_{file_tag}.csv", "dl_sc_access"),
          (sc4, f"🔗 SLA Retainability < {sla_threshold:.0f}% — {focus_badge_label}", retain_breach_curr, retain_delta_str, retain_delta_col, df_retain_contrib, f"sla_retain_breach_{file_tag}.csv", "dl_sc_retain"),
      ]:
          with col_w:
              st.metric(label=lbl, value=f"{val_cnt} Site", delta=d_str, delta_color=d_col)
              st.download_button(
                  f"📥 Download Site List ({val_cnt})",
                  data=df_exp[export_base_cols].to_csv(index=False).encode("utf-8"),
                  file_name=fname,
                  mime="text/csv",
                  disabled=(val_cnt == 0),
                  key=k_btn,
              )

      col_p_left, col_p_mid, col_p_right = st.columns([1.05, 1.15, 1.30])

      with col_p_left:
          with st.container(border=True):
              bar_source_df = daily_scope_df if not daily_scope_df.empty else filtered_df
              if period_mode == "Monthly":
                  st.markdown("<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>📊 Availability — Monthly</div>", unsafe_allow_html=True)
                  p_bar = bar_source_df.groupby(["Month_Sort", "Month_Label"], as_index=False, observed=True).agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum")).sort_values("Month_Sort")
                  p_bar["X_Lbl"] = p_bar["Month_Label"].astype(str).str[:3]
              else:
                  st.markdown("<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>📊 Availability — Weekly (Min–Sab)</div>", unsafe_allow_html=True)
                  p_bar = bar_source_df.groupby(["Week_Sort", "Week_Short"], as_index=False, observed=True).agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum")).sort_values("Week_Sort")
                  p_bar["X_Lbl"] = p_bar["Week_Short"].astype(str)

              p_bar["Avail (%)"] = (p_bar["Num"] / p_bar["Den"].replace(0, nan_val) * 100).round(2)
              fig_all_p = px.bar(p_bar, x="X_Lbl", y="Avail (%)", text="Avail (%)" if len(p_bar) <= 18 else None, color_discrete_sequence=["#4E79A7"])
              if len(p_bar) <= 18:
                  fig_all_p.update_traces(texttemplate="%{text:.2f}", textposition="outside", textfont_size=8)
              fig_all_p.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
              min_bar_v = float(p_bar["Avail (%)"].min()) if not p_bar.empty else 90.0
              fig_all_p.update_layout(
                  height=190, margin=dict(l=5, r=5, t=12, b=5), plot_bgcolor="white",
                  xaxis=dict(title="", tickfont=dict(size=8.5), tickangle=-45 if len(p_bar) > 14 else 0),
                  yaxis=dict(title="", tickfont=dict(size=9), range=[max(85, min_bar_v - 1.5), 100.8]),
              )
              st.plotly_chart(fig_all_p, use_container_width=True)

          with st.container(border=True):
              hist_down_sites = focus_site_sum[focus_site_sum["Down_Days"] > 0].sort_values(["Down_Days", "Availability (%)"], ascending=[False, True])
              hd_c1, hd_c2 = st.columns([3.5, 1])
              with hd_c1:
                  st.markdown(f"<div style='font-size:0.82rem;font-weight:700;padding-top:3px;'>📜 History Site Down — {focus_badge_label} ({len(hist_down_sites)} Site)</div>", unsafe_allow_html=True)
              with hd_c2:
                  st.download_button("CSV", data=hist_down_sites[["Provinsi", "Site ID", "Site Name", "Down_Days", "Availability (%)"]].to_csv(index=False).encode("utf-8"), file_name=f"history_sitedown_{file_tag}.csv", mime="text/csv", key="dl_tab1_hist_sitedown")
              st.markdown(render_history_down_html(hist_down_sites, height_px=212), unsafe_allow_html=True)

      with col_p_mid:
          with st.container(border=True):
              st.markdown(f"<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>🗺️ Availability {map_granularity} — {focus_badge_label}</div>", unsafe_allow_html=True)
              if map_granularity == "Provinsi":
                  map_df = focus_df.groupby("Provinsi", as_index=False, observed=True).agg(Total_Site=("Site ID", "nunique"), Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                  map_df["Provinsi"] = map_df["Provinsi"].astype(str)
                  map_df["Availability (%)"] = (map_df["Num"] / map_df["Den"].replace(0, nan_val) * 100).round(3)
                  map_df["lat"] = map_df["Provinsi"].map(lambda p: PROV_COORDS.get(p, (0.0, 114.0))[0])
                  map_df["lon"] = map_df["Provinsi"].map(lambda p: PROV_COORDS.get(p, (0.0, 114.0))[1])
                  map_df["Region_Label"] = map_df["Provinsi"].map(lambda p: PROV_SHORT.get(p, p)) + " (" + map_df["Total_Site"].astype(str) + " | " + map_df["Availability (%)"].round(2).astype(str) + "%)"
                  hover_name_col, marker_size_max, show_text_labels = "Provinsi", 36, True
              else:
                  map_df = focus_df.groupby(["Provinsi", "Kab/Kota"], as_index=False, observed=True).agg(Total_Site=("Site ID", "nunique"), Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                  map_df["Provinsi"] = map_df["Provinsi"].astype(str)
                  map_df["Kab/Kota"] = map_df["Kab/Kota"].astype(str)
                  map_df["Availability (%)"] = (map_df["Num"] / map_df["Den"].replace(0, nan_val) * 100).round(3)
                  coords = [resolve_kab_coord(k, p) for k, p in zip(map_df["Kab/Kota"], map_df["Provinsi"])]
                  map_df["lat"], map_df["lon"] = [c[0] for c in coords], [c[1] for c in coords]
                  map_df["Region_Label"] = map_df["Kab/Kota"]
                  hover_name_col, marker_size_max, show_text_labels = "Kab/Kota", 22, False

              map_df["Availability Status"] = map_df["Availability (%)"].apply(lambda v: f"Good (>= {sla_threshold:.0f}%)" if pd.notna(v) and v >= sla_threshold else f"Warning (< {sla_threshold:.0f}%)")
              map_kwargs = dict(
                  data_frame=map_df, lat="lat", lon="lon", size="Total_Site", size_max=marker_size_max,
                  color="Availability Status",
                  color_discrete_map={f"Good (>= {sla_threshold:.0f}%)": "#59A14F", f"Warning (< {sla_threshold:.0f}%)": "#E15759"},
                  hover_name=hover_name_col,
                  hover_data={"Total_Site": True, "Availability (%)": ":.3f", "lat": False, "lon": False, "Availability Status": False},
                  text="Region_Label" if show_text_labels else None,
                  zoom=4.05, center={"lat": 0.45, "lon": 113.85},
              )
              fig_map = px.scatter_map(**map_kwargs, map_style="carto-positron") if hasattr(px, "scatter_map") else px.scatter_mapbox(**map_kwargs, mapbox_style="carto-positron")
              if show_text_labels:
                  fig_map.update_traces(textposition="top center", textfont=dict(size=9.5, color="#0F172A"))
              fig_map.update_layout(
                  height=284, margin=dict(l=0, r=0, t=0, b=0),
                  legend=dict(title="SLA Status", orientation="h", yanchor="bottom", y=0.01, xanchor="left", x=0.01, bgcolor="rgba(255,255,255,0.92)", bordercolor="#CBD5E1", borderwidth=1, font=dict(size=8.5)),
              )
              st.plotly_chart(fig_map, use_container_width=True)

          with st.container(border=True):
              st.markdown(f"<div style='font-size:0.82rem;font-weight:700;margin-bottom:2px;'>🏆 Availability Ranking Provinsi — {focus_badge_label}</div>", unsafe_allow_html=True)
              prov_rank = focus_df.groupby("Provinsi", as_index=False, observed=True).agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
              prov_rank["Provinsi"] = prov_rank["Provinsi"].astype(str)
              prov_rank["Avail (%)"] = (prov_rank["Num"] / prov_rank["Den"].replace(0, nan_val) * 100).round(3)
              prov_rank["Prov"] = prov_rank["Provinsi"].map(lambda p: PROV_SHORT.get(p, p))
              prov_rank = prov_rank.sort_values("Avail (%)", ascending=True)
              min_prank = float(prov_rank["Avail (%)"].min()) if not prov_rank.empty else 90.0
              fig_prank = px.bar(prov_rank, x="Avail (%)", y="Prov", orientation="h", text="Avail (%)", color_discrete_sequence=["#4E79A7"])
              fig_prank.update_traces(texttemplate=" %{text:.3f}%", textposition="outside", cliponaxis=False, textfont=dict(size=9.5, color="#1E293B"))
              fig_prank.update_layout(height=118, margin=dict(l=4, r=55, t=4, b=4), xaxis=dict(title="", range=[max(85.0, min_prank - 1.5), 100.3], showgrid=False, showticklabels=False), yaxis=dict(title="", tickfont=dict(size=9.5, color="#334155")), plot_bgcolor="white")
              st.plotly_chart(fig_prank, use_container_width=True)

      with col_p_right:
          with st.container(border=True):
              wa_h1, wa_h2 = st.columns([3.6, 1])
              with wa_h1:
                  st.markdown(f"<div style='font-size:0.82rem;font-weight:700;padding-top:3px;'>🚨 Worst Availability — {focus_badge_label} (< {sla_threshold:.0f}% SLA: {len(df_avail_contrib)} Site)</div>", unsafe_allow_html=True)
              with wa_h2:
                  st.download_button("CSV", data=df_avail_contrib[export_base_cols].to_csv(index=False).encode("utf-8"), file_name=f"worst_availability_{file_tag}.csv", mime="text/csv", key="dl_tab1_worst_avail")
              st.markdown(render_worst_avail_html(df_avail_contrib, height_px=448), unsafe_allow_html=True)

      prov_daily = daily_scope_df.groupby(["Date_Parsed", "Provinsi"], as_index=False, observed=True).agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum")).sort_values("Date_Parsed")
      prov_daily["Provinsi"] = prov_daily["Provinsi"].astype(str)
      prov_daily["Avail (%)"] = (prov_daily["Num"] / prov_daily["Den"].replace(0, nan_val) * 100).round(3)

      alita_daily = daily_scope_df.groupby("Date_Parsed", as_index=False, observed=True).agg(Num=("Availability Num", "sum"), Den=("Availability Denum", "sum")).sort_values("Date_Parsed")
      alita_daily["Avail (%)"] = (alita_daily["Num"] / alita_daily["Den"].replace(0, nan_val) * 100).round(3)

      min_prov_v = float(prov_daily["Avail (%)"].min()) if not prov_daily.empty else 90.0
      min_alita_v = float(alita_daily["Avail (%)"].min()) if not alita_daily.empty else 90.0
      shared_y_min = max(80.0, min(sla_threshold - 1.5, min_prov_v - 0.8, min_alita_v - 0.8))

      b_left, b_right = st.columns(2)
      with b_left:
          with st.container(border=True):
              st.markdown("<div style='font-size:0.82rem;font-weight:700;'>📈 Trend Availability Provinsi</div>", unsafe_allow_html=True)
              fig_prov_line = px.line(prov_daily, x="Date_Parsed", y="Avail (%)", color="Provinsi", color_discrete_map=PROV_COLORS)
              fig_prov_line.update_traces(line=dict(width=1.7))
              fig_prov_line.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.2, annotation_text=f"SLA {sla_threshold:.0f}%", annotation_position="bottom left", annotation_font=dict(size=9, color="#E15759"))
              fig_prov_line.update_layout(height=185, margin=dict(l=8, r=8, t=26, b=4), xaxis=dict(title="", tickfont=dict(size=8.5), showgrid=False), yaxis=dict(title="", tickfont=dict(size=8.5), range=[shared_y_min, 100.4], gridcolor="#F1F5F9"), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title="", font=dict(size=8.5)), plot_bgcolor="white")
              st.plotly_chart(fig_prov_line, use_container_width=True)

      with b_right:
          with st.container(border=True):
              st.markdown("<div style='font-size:0.82rem;font-weight:700;'>📈 Trend Availability Alita (All Selected Sites)</div>", unsafe_allow_html=True)
              fig_alita_line = go.Figure(go.Scatter(x=alita_daily["Date_Parsed"], y=alita_daily["Avail (%)"], mode="lines", fill="tozeroy", line=dict(color="#4E79A7", width=2.0), fillcolor="rgba(78, 121, 167, 0.12)", name="ALL SELECTED SITES"))
              fig_alita_line.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.2, annotation_text=f"SLA {sla_threshold:.0f}%", annotation_position="bottom left", annotation_font=dict(size=9, color="#E15759"))
              fig_alita_line.update_layout(height=185, margin=dict(l=8, r=8, t=26, b=4), xaxis=dict(title="", tickfont=dict(size=8.5), showgrid=False), yaxis=dict(title="", tickfont=dict(size=8.5), range=[shared_y_min, 100.4], gridcolor="#F1F5F9"), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title="", font=dict(size=8.5)), plot_bgcolor="white", showlegend=True)
              st.plotly_chart(fig_alita_line, use_container_width=True)

      st.markdown('<div id="report-capture-end"></div>', unsafe_allow_html=True)
      del focus_site_sum, prov_daily, alita_daily
      gc.collect()

# =========================================================
# TAB 2: SITE-LEVEL KPI MONITOR
# =========================================================
with tab_site:
    min_date_avail = filtered_df["Date_Parsed"].min().date()
    max_date_avail = filtered_df["Date_Parsed"].max().date()

    with st.container(border=True):
        ctrl1, ctrl2, ctrl3, ctrl4, ctrl5 = st.columns([1.05, 0.95, 1.45, 0.85, 0.72])
        with ctrl1:
            date_range = st.date_input("📅 Tanggal Grafik KPI:", value=(min_date_avail, max_date_avail), min_value=min_date_avail, max_value=max_date_avail, key="site_date_range")
        with ctrl2:
            site_filter_mode = st.selectbox(
                "🎛️ Mode Filter Site:",
                ["Single Value", "Multiple Values (Custom List)"],
                index=0,
                key="site_filter_mode_selector",
            )
        raw_site_labels = (
            site_meta_df["Site ID"].astype(str)
            + " | "
            + site_meta_df["Site ID Opsel"].astype(str)
            + " - "
            + site_meta_df["Site Name"].astype(str)
        ).tolist()
        site_options = ["ALL SITES (Aggregate Terfilter)"] + sorted(
            str(x) for x in raw_site_labels if x is not None
        )
        all_valid_site_ids = set(
            str(x).strip().upper()
            for x in site_meta_df["Site ID"].tolist()
            if x is not None
        )

        if site_filter_mode == "Single Value":
            with ctrl3:
                selected_site_label = st.selectbox("🎯 Pilih Site ID:", site_options, index=0, key="site_id_selector")
            custom_sitelist_raw = ""
        else:
            with ctrl3:
                custom_sitelist_raw = st.text_area(
                    "📋 Paste Custom Sitelist (Site ID / Opsel ID, pisah koma/spasi/baris):",
                    height=74,
                    placeholder="Contoh:\nKLB00111, KLB00112\nKLB00116",
                    key="custom_sitelist_input",
                )
            selected_site_label = "ALL SITES (Aggregate Terfilter)"

        with ctrl4:
            date_granularity = st.selectbox("🗓️ Kategori Axis:", ["Day", "Week", "Month", "Year"], index=0, key="date_granularity_selector")

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start_d, end_d = date_range[0], date_range[1]
        elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
            start_d = end_d = date_range[0]
        else:
            start_d = end_d = date_range

        date_filtered_df = filtered_df[(filtered_df["Date_Parsed"].dt.date >= start_d) & (filtered_df["Date_Parsed"].dt.date <= end_d)]
        if date_filtered_df.empty:
            st.warning("Tidak ada data pada rentang tanggal yang dipilih.")
            st.stop()

        period_str = f"{start_d.strftime('%d %b %Y')} – {end_d.strftime('%d %b %Y')}"

        if site_filter_mode == "Multiple Values (Custom List)":
            tokens = [t.strip().upper() for t in re.split(r"[,;\n\r\t|]+", str(custom_sitelist_raw)) if t.strip()]
            expanded_tokens = []
            for tk in tokens:
                expanded_tokens.extend([x.strip() for x in tk.split() if x.strip()])
            seen_tok = set()
            ordered_tokens = []
            for tk in expanded_tokens:
                if tk not in seen_tok:
                    seen_tok.add(tk)
                    ordered_tokens.append(tk)

            opsel_to_sid = {}
            for _, mrow in site_meta_df.iterrows():
                sid_u = str(mrow["Site ID"]).strip().upper()
                ops_u = str(mrow["Site ID Opsel"]).strip().upper()
                if ops_u and ops_u != "-" and ops_u not in opsel_to_sid:
                    opsel_to_sid[ops_u] = sid_u

            matched_sids = []
            unmatched_tokens = []
            for tk in ordered_tokens:
                if tk in all_valid_site_ids:
                    if tk not in matched_sids:
                        matched_sids.append(tk)
                elif tk in opsel_to_sid:
                    mapped_sid = opsel_to_sid[tk]
                    if mapped_sid not in matched_sids:
                        matched_sids.append(mapped_sid)
                else:
                    unmatched_tokens.append(tk)

            if not ordered_tokens:
                st.info("Silakan paste daftar Site ID pada kolom **Paste Custom Sitelist** di atas (bisa dipisah koma, spasi, atau enter).")
                st.stop()

            if not matched_sids:
                st.warning(f"Tidak ada Site ID yang cocok pada data terfilter dari input: {', '.join(ordered_tokens[:10])}")
                st.stop()

            site_df = date_filtered_df[date_filtered_df["Site ID"].astype(str).str.strip().str.upper().isin(matched_sids)]
            chart_suffix = f"Custom_{len(matched_sids)}_Sites"
            scope_title = f"Custom Sitelist ({len(matched_sids)} Site Matched dari {len(ordered_tokens)} Input) — {period_str}"
            site_banner_meta = (
                f"Mode: <b>Multiple Values (Custom List — {len(matched_sids)} Site)</b> &nbsp;|&nbsp; "
                f"Periode: <b>{html.escape(period_str)}</b>"
            )
            if unmatched_tokens:
                st.caption(f"⚠️ Token tidak ditemukan pada filter aktif ({len(unmatched_tokens)}): {', '.join(unmatched_tokens[:15])}")
        elif selected_site_label == "ALL SITES (Aggregate Terfilter)":
            site_df = date_filtered_df
            chart_suffix = "ALL SITES"
            scope_title = f"Agregat {site_df['Site ID'].nunique()} Site Terfilter ({period_str})"
            site_banner_meta = f"Scope: <b>ALL SITES ({site_df['Site ID'].nunique()} Site Terfilter)</b> &nbsp;|&nbsp; Periode: <b>{html.escape(period_str)}</b>"
        else:
            chosen_site_id = selected_site_label.split(" | ")[0].strip()
            site_df = date_filtered_df[date_filtered_df["Site ID"].astype(str) == chosen_site_id]
            chart_suffix = chosen_site_id
            meta_row = site_meta_df[site_meta_df["Site ID"] == chosen_site_id].iloc[0]
            scope_title = f"{meta_row['Site ID']} ({meta_row['Site ID Opsel']}) — {meta_row['Site Name']} | {meta_row['Kab/Kota']}, {meta_row['Provinsi']} | {meta_row['Satellite/MW Brand']} ({meta_row['Status']})"
            site_banner_meta = f"Site: <b>{html.escape(str(meta_row['Site ID']))} ({html.escape(str(meta_row['Site ID Opsel']))}) — {html.escape(str(meta_row['Site Name']))}</b> &nbsp;|&nbsp; {html.escape(str(meta_row['Kab/Kota']))}, {html.escape(str(meta_row['Provinsi']))} &nbsp;|&nbsp; Periode: <b>{html.escape(period_str)}</b>"

        with ctrl5:
            render_capture_button("Site_KPI_Report", chart_suffix, "site-capture-start", "site-capture-end")

    if site_df.empty:
        st.warning("Tidak ada data untuk site tersebut pada rentang tanggal yang dipilih.")
        st.stop()

    st.markdown('<div id="site-capture-start"></div>', unsafe_allow_html=True)
    st.markdown(render_collab_banner("SITE-LEVEL KPI PERFORMANCE MONITOR — PAKET 6", site_banner_meta), unsafe_allow_html=True)
    st.info(f"**Scope Grafik KPI:** {scope_title}")

    s_avail = (site_df["Availability Num"].sum() / max(site_df["Availability Denum"].sum(), 1)) * 100
    valid_acc_s = get_valid_acc_mask(site_df)
    acc_active_df = site_df[valid_acc_s]
    if not acc_active_df.empty and acc_active_df["RRC Setup SR Denum"].sum() > 0:
        s_access = (
            (acc_active_df["RRC Setup SR Num"].sum() / max(acc_active_df["RRC Setup SR Denum"].sum(), 1))
            * (acc_active_df["ERAB Setup SR Num"].sum() / max(acc_active_df["ERAB Setup SR Denum"].sum(), 1))
            * (acc_active_df["S1 Signaling SR Num"].sum() / max(acc_active_df["S1 Signaling SR Denum"].sum(), 1))
        ) * 100
        acc_card_str = f"{s_access:.2f}%"
    elif not acc_active_df.empty and acc_active_df["Accessibility (%)"].notna().any():
        acc_card_str = f"{acc_active_df['Accessibility (%)'].mean():.2f}%"
    else:
        acc_card_str = "N/A"

    valid_ret_s = get_valid_ret_mask(site_df)
    ret_active_df = site_df[valid_ret_s]
    if not ret_active_df.empty and ret_active_df["Retainability Denum"].sum() > 0:
        ret_card_str = f"{(ret_active_df['Retainability Num'].sum() / max(ret_active_df['Retainability Denum'].sum(), 1)) * 100:.2f}%"
    elif not ret_active_df.empty and ret_active_df["Retainability (%)"].notna().any():
        ret_card_str = f"{ret_active_df['Retainability (%)'].mean():.2f}%"
    else:
        ret_card_str = "N/A"

    s_payload_gb = site_df["Traffic/Payload (MB)"].fillna(0.0).sum() / 1024.0
    s_dl_usr_thp = site_df["User Throughput DL (Mbps)"].mean()
    s_dl_cell_thp = site_df["Cell Throughput DL (Mbps)"].mean()
    s_dl_prb = site_df["DL PRB Utilization (%)"].mean()
    s_max_users = site_df["Max Active User"].fillna(0).max()

    if site_df["Raw_Avg_CQI"].notna().any():
        cqi_card_label, cqi_card_str = "Avg CQI (Score)", f"{site_df['Raw_Avg_CQI'].fillna(0.0).mean():.2f}"
    else:
        cqi_card_label, cqi_card_str = "Good CQI (%)", f"{site_df['Good CQI (%)'].fillna(0.0).mean():.1f}%"

    k_cols = st.columns(9)
    for kw, kl, kv in zip(
        k_cols,
        ["Availability (%)", "Accessibility (%)", "Retainability (%)", "Total Payload (GB)", "DL User Thp (Mbps)", "DL Cell Thp (Mbps)", "DL PRB Util (%)", cqi_card_label, "Max Active User (User)"],
        [f"{s_avail:.2f}%", acc_card_str, ret_card_str, f"{s_payload_gb:,.1f} GB", f"{s_dl_usr_thp:.2f} Mbps", f"{s_dl_cell_thp:.2f} Mbps", f"{s_dl_prb:.1f}%", cqi_card_str, f"{int(s_max_users):,}"],
    ):
        kw.metric(kl, kv)

    st.markdown("")

    if date_granularity == "Day":
        t_sort = site_df["Date_Parsed"].dt.floor("D")
        t_label = site_df["Date_Parsed"].dt.strftime("%m/%d/%Y")
    elif date_granularity == "Week":
        _, t_sort, _, t_label = build_sun_sat_week_cols(site_df["Date_Parsed"])
    elif date_granularity == "Month":
        t_sort = site_df["Date_Parsed"].dt.to_period("M").dt.to_timestamp()
        t_label = site_df["Date_Parsed"].dt.strftime("%b %Y")
    else:
        t_sort = site_df["Date_Parsed"].dt.to_period("Y").dt.to_timestamp()
        t_label = site_df["Date_Parsed"].dt.strftime("%Y")

    ts_tmp = pd.DataFrame({
        "Time_Sort": t_sort,
        "Time_Label": t_label,
        "Avail_Num": site_df["Availability Num"],
        "Avail_Den": site_df["Availability Denum"],
        "RRC_Num": site_df["RRC Setup SR Num"].where(valid_acc_s, nan_val),
        "RRC_Den": site_df["RRC Setup SR Denum"].where(valid_acc_s, nan_val),
        "ERAB_Num": site_df["ERAB Setup SR Num"].where(valid_acc_s, nan_val),
        "ERAB_Den": site_df["ERAB Setup SR Denum"].where(valid_acc_s, nan_val),
        "S1_Num": site_df["S1 Signaling SR Num"].where(valid_acc_s, nan_val),
        "S1_Den": site_df["S1 Signaling SR Denum"].where(valid_acc_s, nan_val),
        "Ret_Num": site_df["Retainability Num"].where(valid_ret_s, nan_val),
        "Ret_Den": site_df["Retainability Denum"].where(valid_ret_s, nan_val),
        "Max_User": site_df["Max Active User"].fillna(0),
        "Payload": site_df["Traffic/Payload (MB)"].fillna(0.0),
        "DL_PRB": site_df["DL PRB Utilization (%)"],
        "UL_PRB": site_df["UL PRB Utilization (%)"],
        "Cell_DL": site_df["Cell Throughput DL (Mbps)"] if "Cell Throughput DL (Mbps)" in site_df.columns else float("nan"),
        "User_DL": site_df["User Throughput DL (Mbps)"] if "User Throughput DL (Mbps)" in site_df.columns else float("nan"),
    })

    ts_df = ts_tmp.groupby(["Time_Sort", "Time_Label"], as_index=False, observed=True).agg(
        Avail_Num=("Avail_Num", "sum"), Avail_Den=("Avail_Den", "sum"),
        RRC_Num=("RRC_Num", "sum"), RRC_Den=("RRC_Den", "sum"),
        ERAB_Num=("ERAB_Num", "sum"), ERAB_Den=("ERAB_Den", "sum"),
        S1_Num=("S1_Num", "sum"), S1_Den=("S1_Den", "sum"),
        Ret_Num=("Ret_Num", "sum"), Ret_Den=("Ret_Den", "sum"),
        Max_Active_User=("Max_User", "max"),
        Total_Payload_GB=("Payload", lambda x: x.sum() / 1024.0),
        DL_PRB=("DL_PRB", "mean"), Cell_DL_Thp=("Cell_DL", "mean"),
        User_DL_Thp=("User_DL", "mean"), UL_PRB=("UL_PRB", "mean"),
    ).sort_values("Time_Sort")
    del ts_tmp

    ts_df["Availability (%)"] = (ts_df["Avail_Num"] / ts_df["Avail_Den"].replace(0, nan_val) * 100).fillna(0.0).round(2)
    ts_df["Accessibility (%)"] = (
        (ts_df["RRC_Num"] / ts_df["RRC_Den"].replace(0, nan_val))
        * (ts_df["ERAB_Num"] / ts_df["ERAB_Den"].replace(0, nan_val))
        * (ts_df["S1_Num"] / ts_df["S1_Den"].replace(0, nan_val)) * 100
    ).fillna(0.0).round(3)
    ts_df["Retainability (%)"] = (ts_df["Ret_Num"] / ts_df["Ret_Den"].replace(0, nan_val) * 100).fillna(0.0).round(3)
    ts_df["Total Payload (GB)"] = ts_df["Total_Payload_GB"].fillna(0.0).round(2)
    ts_df["DL PRB (%)"] = ts_df["DL_PRB"].round(2)
    ts_df["UL PRB (%)"] = ts_df["UL_PRB"].round(2)
    ts_df["Cell_DL_Thp_Plot"] = ts_df["Cell_DL_Thp"].round(2)
    ts_df["User_DL_Thp_Plot"] = ts_df["User_DL_Thp"].round(2)

    def render_kpi_chart(df_plot, y_col, title_text, chart_type="line", baseline=None, y_fmt=".2f"):
        fig = go.Figure()
        if chart_type == "area":
            fig.add_trace(go.Scatter(x=df_plot["Time_Label"], y=df_plot[y_col], mode="lines", fill="tozeroy", line=dict(color="#6B8EAE", width=1.8), fillcolor="rgba(107, 142, 174, 0.45)", hovertemplate=f"%{{x}}<br><b>%{{y:{y_fmt}}}</b><extra></extra>"))
        else:
            fig.add_trace(go.Scatter(x=df_plot["Time_Label"], y=df_plot[y_col], mode="lines+markers" if len(df_plot) <= 35 else "lines", line=dict(color="#3B6998", width=2.2), marker=dict(size=5, color="#3B6998"), connectgaps=True, hovertemplate=f"%{{x}}<br><b>%{{y:{y_fmt}}}</b><extra></extra>"))
        if baseline is not None:
            fig.add_hline(y=baseline, line_color="#E15759", line_width=1.5, annotation_text=f"Baseline ({baseline:.0f}%)", annotation_position="top left", annotation_font=dict(size=10, color="#64748B"))
        fig.update_layout(
            title=dict(text=title_text, font=dict(size=13, color="#1E293B"), x=0.5, xanchor="center"),
            height=245, margin=dict(l=35, r=15, t=36, b=45), plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
            xaxis=dict(title="", tickangle=-90 if len(df_plot) > 15 else (-35 if len(df_plot) > 6 else 0), tickfont=dict(size=9, color="#64748B"), showgrid=False),
            yaxis=dict(title="", tickfont=dict(size=10, color="#64748B"), gridcolor="#F1F5F9"), showlegend=False,
        )
        with st.container(border=True):
            st.plotly_chart(fig, use_container_width=True)

    chart_specs = [
        ("Availability (%)", f"Avg of Availability (%) - {chart_suffix}", "line", sla_threshold, ".2f"),
        ("Accessibility (%)", f"Avg of Accessibility (%) - {chart_suffix}", "line", sla_threshold, ".3f"),
        ("Retainability (%)", f"Avg of Retainability (%) - {chart_suffix}", "line", sla_threshold, ".3f"),
        ("Max_Active_User", f"Max Active User - {chart_suffix}", "area", None, ",.0f"),
        ("Total Payload (GB)", f"Total Payload (GB) - {chart_suffix}", "area", None, ",.2f"),
        ("DL PRB (%)", f"Avg of DL PRB Utilization (%) - {chart_suffix}", "line", None, ".2f"),
        ("Cell_DL_Thp_Plot", f"Avg of Cell DL Thp (Mbps) - {chart_suffix}", "line", None, ".2f"),
        ("User_DL_Thp_Plot", f"Avg of User DL Thp (Mbps) - {chart_suffix}", "line", None, ".2f"),
        ("UL PRB (%)", f"Avg of UL PRB Utilization (%) - {chart_suffix}", "line", None, ".2f"),
    ]
    for row_start in range(0, 9, 3):
        cols_r = st.columns(3)
        for cw, spec in zip(cols_r, chart_specs[row_start:row_start + 3]):
            with cw:
                render_kpi_chart(ts_df, *spec)

    st.markdown('<div id="site-capture-end"></div>', unsafe_allow_html=True)
    st.divider()
    st.subheader("🏅 Site Performance Ranking (Top 10 & Worst 10)")

    rk_ctrl1, rk_ctrl2, rk_ctrl3 = st.columns([1.2, 1, 1.4])
    cqi_rank_col = "Avg CQI" if HAS_TRUE_AVG_CQI else "Good CQI (%)"
    with rk_ctrl1:
        shared_rank_metric = st.selectbox("📊 Pilih Metrik Ranking (Top & Worst):", ["Payload (GB)", "DL PRB (%)", "DL Thp (Mbps)", "DL Cell Thp (Mbps)", "Max Active User", cqi_rank_col, "Availability (%)"], index=0, key="shared_rank_metric_selector")
    with rk_ctrl2:
        rank_period_type = st.selectbox("⏱️ Periode Ranking:", ["Day", "Week", "Month", "Year"], index=2, key="rank_period_type_selector")

    if rank_period_type == "Day":
        p_sort = filtered_df["Date_Parsed"].dt.floor("D")
        p_label = filtered_df["Date_Parsed"].dt.strftime("%d %b %Y")
    elif rank_period_type == "Week":
        p_sort = filtered_df["Week_Sort"]
        p_label = filtered_df["Week_Label"].astype(str)
    elif rank_period_type == "Month":
        p_sort = filtered_df["Month_Sort"]
        p_label = filtered_df["Month_Label"].astype(str)
    else:
        p_sort = filtered_df["Year"]
        p_label = filtered_df["Year"].astype(str)

    period_labels_list = (
        pd.DataFrame({"P_Sort": p_sort, "P_Label": p_label})
        .dropna().drop_duplicates().sort_values("P_Sort", ascending=False)["P_Label"].tolist()
    )
    with rk_ctrl3:
        selected_rank_period = st.selectbox(f"📅 Pilih Tanggal ({rank_period_type}):", period_labels_list, index=0, key="selected_rank_period_value")

    rank_site_summary = build_site_summary(filtered_df[p_label == selected_rank_period])
    bar_text_fmt = "%{text:,.0f}" if shared_rank_metric == "Max Active User" else ("%{text:,.2f}" if shared_rank_metric == "Avg CQI" else "%{text:,.1f}")

    rank_left, rank_right = st.columns(2)
    with rank_left:
        st.markdown(f"**🏆 Top 10 Sites — {shared_rank_metric} ({selected_rank_period})**")
        top10_sites = rank_site_summary.dropna(subset=[shared_rank_metric]).nlargest(10, shared_rank_metric)
        fig_top10 = px.bar(top10_sites, x="Label", y=shared_rank_metric, text=shared_rank_metric, color_discrete_sequence=["#4E79A7"])
        fig_top10.update_traces(texttemplate=bar_text_fmt, textposition="outside")
        fig_top10.update_layout(height=380, margin=dict(l=10, r=10, t=30, b=10), xaxis_title="", yaxis_title=shared_rank_metric, xaxis_tickangle=-90, xaxis_tickfont=dict(size=9.5), plot_bgcolor="white")
        st.plotly_chart(fig_top10, use_container_width=True)

    with rank_right:
        st.markdown(f"**📉 Worst 10 Sites — {shared_rank_metric} ({selected_rank_period})**")
        worst10_sites = rank_site_summary.dropna(subset=[shared_rank_metric]).nsmallest(10, shared_rank_metric)
        fig_worst10 = px.bar(worst10_sites, x="Label", y=shared_rank_metric, text=shared_rank_metric, color_discrete_sequence=["#E15759"])
        fig_worst10.update_traces(texttemplate=bar_text_fmt, textposition="outside")
        fig_worst10.update_layout(height=380, margin=dict(l=10, r=10, t=30, b=10), xaxis_title="", yaxis_title=shared_rank_metric, xaxis_tickangle=-90, xaxis_tickfont=dict(size=9.5), plot_bgcolor="white")
        st.plotly_chart(fig_worst10, use_container_width=True)

    del ts_df, rank_site_summary
    gc.collect()


# =========================================================
# TAB 3: DATA VSAT MONITORING (DI SEBELAH SITE-LEVEL KPI)
# =========================================================
with tab_vsat:
    if not isinstance(raw_vsat_df, pd.DataFrame) or raw_vsat_df.empty:
        st.warning(
            f"Data VSAT belum ditemukan di folder **`{VSAT_DATA_FOLDER}/`** (contoh: `2026_11_November_Daily_VSAT.csv`). "
            f"Silakan buat folder `{VSAT_DATA_FOLDER}/` dan masukkan file CSV VSAT harian."
        )
    else:
        v_mask = pd.Series(True, index=raw_vsat_df.index)
        if selected_years:
            v_mask &= raw_vsat_df["Year"].isin(selected_years)
        if selected_months:
            v_mask &= raw_vsat_df["Month_Label"].astype(str).isin(selected_months)
        if selected_provs:
            v_mask &= raw_vsat_df["Provinsi"].astype(str).isin(selected_provs)
        if selected_kabs:
            v_mask &= raw_vsat_df["Kab/Kota"].astype(str).isin(selected_kabs)
        if selected_brands and "Satellite/MW Brand" in raw_vsat_df.columns:
            v_mask &= raw_vsat_df["Satellite/MW Brand"].astype(str).isin(selected_brands + ["-"])
        if selected_status and "Status" in raw_vsat_df.columns:
            v_mask &= raw_vsat_df["Status"].astype(str).isin(selected_status + ["-"])
        if selected_kahar and "Status Kahar" in raw_vsat_df.columns:
            v_mask &= raw_vsat_df["Status Kahar"].astype(str).isin(selected_kahar + ["-"])

        vsat_base = raw_vsat_df[v_mask]
        if vsat_base.empty:
            st.warning("Tidak ada data VSAT yang sesuai dengan Filter Operasional Global di atas.")
            st.stop()

        v_min_d = vsat_base["Date_Parsed"].min().date()
        v_max_d = vsat_base["Date_Parsed"].max().date()
        v_site_meta = (
            vsat_base[["ID Site", "ID Site Opsel", "Nama Site", "Provinsi", "Kab/Kota", "Satellite/MW Brand", "Penyedia Transmisi"]]
            .drop_duplicates(subset=["ID Site"])
            .astype(str)
        )

        with st.container(border=True):
            vs1, vs2, vs3, vs4, vs5 = st.columns([1.05, 0.95, 1.45, 0.85, 0.72])
            with vs1:
                v_date_range = st.date_input(
                    "📅 Tanggal Grafik VSAT:",
                    value=(v_min_d, v_max_d),
                    min_value=v_min_d,
                    max_value=v_max_d,
                    key="vsat_date_range",
                )
            with vs2:
                v_filter_mode = st.selectbox(
                    "🎛️ Mode Filter Site:",
                    ["Single Value", "Multiple Values (Custom List)"],
                    index=0,
                    key="vsat_filter_mode_sel",
                )

            v_site_opts = ["ALL SITES (Aggregate Terfilter)"] + sorted(
                (v_site_meta["ID Site"] + " | " + v_site_meta["ID Site Opsel"] + " - " + v_site_meta["Nama Site"]).tolist()
            )
            if v_filter_mode == "Single Value":
                with vs3:
                    v_sel_site_lbl = st.selectbox("🎯 Pilih Site ID VSAT:", v_site_opts, index=0, key="vsat_site_sel")
                v_custom_raw = ""
            else:
                with vs3:
                    v_custom_raw = st.text_area(
                        "📋 Paste Custom Sitelist VSAT (Site ID / Opsel ID):",
                        height=74,
                        placeholder="Contoh:\nKLB00111, KLB00112",
                        key="vsat_custom_sitelist",
                    )
                v_sel_site_lbl = "ALL SITES (Aggregate Terfilter)"

            with vs4:
                v_gran = st.selectbox("🗓️ Kategori Axis:", ["Day", "Week", "Month", "Year"], index=0, key="vsat_gran_sel")

            if isinstance(v_date_range, (tuple, list)) and len(v_date_range) == 2:
                vd_s, vd_e = v_date_range[0], v_date_range[1]
            elif isinstance(v_date_range, (tuple, list)) and len(v_date_range) == 1:
                vd_s = vd_e = v_date_range[0]
            else:
                vd_s = vd_e = v_date_range

            v_dt_df = vsat_base[(vsat_base["Date_Parsed"].dt.date >= vd_s) & (vsat_base["Date_Parsed"].dt.date <= vd_e)]
            if v_dt_df.empty:
                st.warning("Tidak ada data VSAT pada rentang tanggal yang dipilih.")
                st.stop()

            v_period_str = f"{vd_s.strftime('%d %b %Y')} – {vd_e.strftime('%d %b %Y')}"
            if v_filter_mode == "Multiple Values (Custom List)":
                raw_toks = [t.strip().upper() for t in re.split(r"[,;\n\r\t|]+", str(v_custom_raw)) if t.strip()]
                exp_toks = []
                for tk in raw_toks:
                    exp_toks.extend([x.strip() for x in tk.split() if x.strip()])
                valid_vsids = set(v_site_meta["ID Site"].astype(str).str.strip().str.upper().tolist())
                v_ops_map = {
                    str(r["ID Site Opsel"]).strip().upper(): str(r["ID Site"]).strip().upper()
                    for _, r in v_site_meta.iterrows()
                    if str(r["ID Site Opsel"]).strip().upper() not in ("", "-")
                }
                m_sids = []
                for tk in exp_toks:
                    if tk in valid_vsids and tk not in m_sids:
                        m_sids.append(tk)
                    elif tk in v_ops_map and v_ops_map[tk] not in m_sids:
                        m_sids.append(v_ops_map[tk])
                if not exp_toks:
                    st.info("Silakan paste daftar Site ID VSAT pada kolom **Paste Custom Sitelist VSAT**.")
                    st.stop()
                if not m_sids:
                    st.warning("Tidak ada Site ID VSAT yang cocok pada filter aktif.")
                    st.stop()
                v_scope_df = v_dt_df[v_dt_df["ID Site"].astype(str).str.strip().str.upper().isin(m_sids)]
                v_suffix = f"Custom_{len(m_sids)}_Sites"
                v_scope_title = f"Custom Sitelist VSAT ({len(m_sids)} Site) — {v_period_str}"
                v_banner_meta = f"Mode: <b>Multiple Values (Custom List — {len(m_sids)} Site)</b> &nbsp;|&nbsp; Periode: <b>{html.escape(v_period_str)}</b>"
            elif v_sel_site_lbl == "ALL SITES (Aggregate Terfilter)":
                v_scope_df = v_dt_df
                v_suffix = "ALL SITES"
                v_scope_title = f"Agregat {v_scope_df['ID Site'].nunique()} Site VSAT Terfilter ({v_period_str})"
                v_banner_meta = f"Scope: <b>ALL SITES ({v_scope_df['ID Site'].nunique()} Site VSAT)</b> &nbsp;|&nbsp; Periode: <b>{html.escape(v_period_str)}</b>"
            else:
                v_sid = v_sel_site_lbl.split(" | ")[0].strip()
                v_scope_df = v_dt_df[v_dt_df["ID Site"].astype(str) == v_sid]
                v_suffix = v_sid
                v_mrow = v_site_meta[v_site_meta["ID Site"] == v_sid].iloc[0]
                v_scope_title = f"{v_mrow['ID Site']} ({v_mrow['ID Site Opsel']}) — {v_mrow['Nama Site']} | {v_mrow['Kab/Kota']}, {v_mrow['Provinsi']} | {v_mrow['Satellite/MW Brand']}"
                v_banner_meta = f"Site: <b>{html.escape(v_mrow['ID Site'])} — {html.escape(v_mrow['Nama Site'])}</b> &nbsp;|&nbsp; {html.escape(v_mrow['Satellite/MW Brand'])} &nbsp;|&nbsp; Periode: <b>{html.escape(v_period_str)}</b>"

            with vs5:
                render_capture_button("VSAT_KPI_Report", v_suffix, "vsat-capture-start", "vsat-capture-end")

        if v_scope_df.empty:
            st.warning("Tidak ada data VSAT untuk pilihan site tersebut pada rentang tanggal ini.")
            st.stop()

        st.markdown(render_collab_banner("DATA VSAT / SATELITE KPI MONITORING — PAKET 6", v_banner_meta), unsafe_allow_html=True)
        st.info(f"**Scope Grafik VSAT:** {v_scope_title}")

        # 1. Buat kerangka tanggal/periode penuh dari vd_s sampai vd_e agar data kosong (NaN) tetap masuk sebagai 0.0
        full_days_series = pd.Series(pd.date_range(pd.to_datetime(vd_s), pd.to_datetime(vd_e), freq="D"))
        if v_gran == "Day":
            scaffold_df = pd.DataFrame({
                "Time_Sort": full_days_series.dt.floor("D"),
                "Time_Label": full_days_series.dt.strftime("%m/%d/%Y"),
            }).drop_duplicates().sort_values("Time_Sort")
            vt_sort = v_scope_df["Date_Parsed"].dt.floor("D")
            vt_label = v_scope_df["Date_Parsed"].dt.strftime("%m/%d/%Y")
        elif v_gran == "Week":
            _, sc_sort, _, sc_label = build_sun_sat_week_cols(full_days_series)
            scaffold_df = pd.DataFrame({"Time_Sort": sc_sort, "Time_Label": sc_label}).drop_duplicates().sort_values("Time_Sort")
            _, vt_sort, _, vt_label = build_sun_sat_week_cols(v_scope_df["Date_Parsed"])
        elif v_gran == "Month":
            scaffold_df = pd.DataFrame({
                "Time_Sort": full_days_series.dt.to_period("M").dt.to_timestamp(),
                "Time_Label": full_days_series.dt.strftime("%b %Y"),
            }).drop_duplicates().sort_values("Time_Sort")
            vt_sort = v_scope_df["Date_Parsed"].dt.to_period("M").dt.to_timestamp()
            vt_label = v_scope_df["Date_Parsed"].dt.strftime("%b %Y")
        else:
            scaffold_df = pd.DataFrame({
                "Time_Sort": full_days_series.dt.to_period("Y").dt.to_timestamp(),
                "Time_Label": full_days_series.dt.strftime("%Y"),
            }).drop_duplicates().sort_values("Time_Sort")
            vt_sort = v_scope_df["Date_Parsed"].dt.to_period("Y").dt.to_timestamp()
            vt_label = v_scope_df["Date_Parsed"].dt.strftime("%Y")

        vts_tmp = pd.DataFrame({"Time_Sort": vt_sort, "Time_Label": vt_label})
        for _, raw_c, num_c, den_c, _, _, _ in VSAT_KPI_SPECS:
            if num_c in v_scope_df.columns and den_c in v_scope_df.columns:
                vts_tmp[f"{num_c}__s"] = v_scope_df[num_c]
                vts_tmp[f"{den_c}__s"] = v_scope_df[den_c]
            vts_tmp[f"{raw_c}__m"] = v_scope_df[raw_c]

        agg_spec = {}
        for _, raw_c, num_c, den_c, _, _, _ in VSAT_KPI_SPECS:
            if f"{num_c}__s" in vts_tmp.columns and f"{den_c}__s" in vts_tmp.columns:
                agg_spec[f"{num_c}__s"] = (f"{num_c}__s", "sum")
                agg_spec[f"{den_c}__s"] = (f"{den_c}__s", "sum")
            agg_spec[f"{raw_c}__m"] = (f"{raw_c}__m", "mean")

        vts_agg = vts_tmp.groupby(["Time_Sort", "Time_Label"], as_index=False, observed=True).agg(**agg_spec)
        del vts_tmp

        vts_df = pd.merge(scaffold_df, vts_agg, on=["Time_Sort", "Time_Label"], how="left").sort_values("Time_Sort")
        del vts_agg

        for _, raw_c, num_c, den_c, _, _, _ in VSAT_KPI_SPECS:
            if f"{num_c}__s" in vts_df.columns and f"{den_c}__s" in vts_df.columns:
                denom_safe = vts_df[f"{den_c}__s"].replace(0, nan_val)
                vts_df[raw_c] = (vts_df[f"{num_c}__s"] / denom_safe).fillna(vts_df[f"{raw_c}__m"]).fillna(0.0).round(3)
            else:
                vts_df[raw_c] = vts_df[f"{raw_c}__m"].fillna(0.0).round(3)

        # Scoreboard VSAT dihitung dari seluruh rentang tanggal (hari kosong terhitung 0)
        vk_cols = st.columns(6)
        for kw, (kpi_lbl, raw_c, _, _, unit_s, _, fmt_s) in zip(vk_cols, VSAT_KPI_SPECS):
            val_m = float(vts_df[raw_c].mean()) if not vts_df.empty else 0.0
            disp_m = f"{val_m:{fmt_s.lstrip('.')}} {unit_s}"
            kw.metric(f"{kpi_lbl.split(' (')[0]} ({unit_s})", disp_m)

        st.markdown("")

        def _render_vsat_chart(df_p, y_col, header_title, unit_str, y_fmt=".2f"):
            fig_v = go.Figure()
            fig_v.add_trace(
                go.Scatter(
                    x=df_p["Time_Label"],
                    y=df_p[y_col],
                    mode="lines+markers" if len(df_p) <= 35 else "lines",
                    line=dict(color="#1B3281", width=2.2),
                    marker=dict(size=5, color="#F37021"),
                    connectgaps=False,
                    hovertemplate=f"%{{x}}<br><b>%{{y:{y_fmt}}} {unit_str}</b><extra></extra>",
                )
            )
            fig_v.update_layout(
                title=dict(text=header_title, font=dict(size=13, color="#1E293B"), x=0.5, xanchor="center"),
                height=250,
                margin=dict(l=35, r=15, t=36, b=45),
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                xaxis=dict(
                    type="category",
                    title="",
                    tickangle=-90 if len(df_p) > 15 else (-35 if len(df_p) > 6 else 0),
                    tickfont=dict(size=9, color="#64748B"),
                    showgrid=False,
                ),
                yaxis=dict(
                    title=unit_str,
                    rangemode="tozero",
                    tickfont=dict(size=10, color="#64748B"),
                    gridcolor="#F1F5F9",
                ),
                showlegend=False,
            )
            with st.container(border=True):
                st.plotly_chart(fig_v, use_container_width=True)

        st.markdown('<div id="vsat-capture-start"></div>', unsafe_allow_html=True)

        vsat_chart_cards = [
            ("Transport DL (kbps)", f"Transport Usage DL (kbps) — {v_suffix}", "kbps", ".2f"),
            ("Transport UL (kbps)", f"Transport Usage UL (kbps) — {v_suffix}", "kbps", ".2f"),
            ("Signal Quality Factor (dB)", f"Signal Quality Factor (dB) — {v_suffix}", "dB", ".2f"),
            ("Stream Error Rate (%)", f"Stream Error Rate (%) — {v_suffix}", "%", ".3f"),
            ("Es/No (dB)", f"Es/No (dB) — {v_suffix}", "dB", ".2f"),
            ("Ping (ms)", f"Ping (ms) — {v_suffix}", "ms", ".2f"),
        ]
        for r_start in range(0, 6, 3):
            r_cols = st.columns(3)
            for cw, (y_c, h_txt, u_str, y_f) in zip(r_cols, vsat_chart_cards[r_start:r_start + 3]):
                with cw:
                    _render_vsat_chart(vts_df, y_c, h_txt, u_str, y_f)

        st.markdown('<div id="vsat-capture-end"></div>', unsafe_allow_html=True)

        # 2. TOP 10 & WORST 10 RANKING DI DALAM TAB VSAT
        st.divider()
        st.subheader("🏅 VSAT Site Performance Ranking (Top 10 & Worst 10)")

        vrk1, vrk2, vrk3 = st.columns([1.2, 1.0, 1.4])
        vsat_metric_labels = [spec[0] for spec in VSAT_KPI_SPECS]
        vsat_metric_lookup = {spec[0]: spec for spec in VSAT_KPI_SPECS}

        with vrk1:
            sel_v_rank_lbl = st.selectbox(
                "📊 Pilih Metrik Ranking VSAT:",
                vsat_metric_labels,
                index=0,
                key="vsat_rank_metric_sel",
            )
        with vrk2:
            v_rank_period_type = st.selectbox(
                "⏱️ Periode Ranking VSAT:",
                ["Day", "Week", "Month", "Year"],
                index=2,
                key="vsat_rank_period_type_sel",
            )

        if v_rank_period_type == "Day":
            vp_sort = vsat_base["Date_Parsed"].dt.floor("D")
            vp_label = vsat_base["Date_Parsed"].dt.strftime("%d %b %Y")
        elif v_rank_period_type == "Week":
            vp_sort = vsat_base["Week_Sort"]
            vp_label = vsat_base["Week_Label"].astype(str)
        elif v_rank_period_type == "Month":
            vp_sort = vsat_base["Date_Parsed"].dt.to_period("M").dt.to_timestamp()
            vp_label = vsat_base["Date_Parsed"].dt.strftime("%b %Y")
        else:
            vp_sort = vsat_base["Date_Parsed"].dt.to_period("Y").dt.to_timestamp()
            vp_label = vsat_base["Date_Parsed"].dt.strftime("%Y")

        v_period_opts = (
            pd.DataFrame({"P_Sort": vp_sort, "P_Label": vp_label})
            .dropna()
            .drop_duplicates()
            .sort_values("P_Sort", ascending=False)["P_Label"]
            .tolist()
        )
        with vrk3:
            sel_v_rank_period = st.selectbox(
                f"📅 Pilih Periode ({v_rank_period_type}):",
                v_period_opts,
                index=0,
                key="vsat_rank_period_val",
            )

        v_rank_df = vsat_base[vp_label == sel_v_rank_period].copy()
        _, rk_raw_c, rk_num_c, rk_den_c, rk_unit, _, rk_fmt = vsat_metric_lookup[sel_v_rank_lbl]

        # Total hari aktif pada periode terpilih (agar site dengan hari kosong tetap terhitung 0)
        rk_min_dt = v_rank_df["Date_Parsed"].min().floor("D")
        rk_max_dt = v_rank_df["Date_Parsed"].max().floor("D")
        total_rk_days = max(int((rk_max_dt - rk_min_dt).days) + 1, 1)

        v_rank_df["Date_Floor"] = v_rank_df["Date_Parsed"].dt.floor("D")
        if rk_num_c in v_rank_df.columns and rk_den_c in v_rank_df.columns:
            daily_site_v = (
                v_rank_df.groupby(["ID Site", "Nama Site", "Provinsi", "Date_Floor"], as_index=False, observed=True)
                .agg(num=(rk_num_c, "sum"), den=(rk_den_c, "sum"), raw=(rk_raw_c, "mean"))
            )
            daily_site_v["Daily_Val"] = (
                (daily_site_v["num"] / daily_site_v["den"].replace(0, nan_val))
                .fillna(daily_site_v["raw"])
                .fillna(0.0)
            )
        else:
            daily_site_v = (
                v_rank_df.groupby(["ID Site", "Nama Site", "Provinsi", "Date_Floor"], as_index=False, observed=True)
                .agg(raw=(rk_raw_c, "mean"))
            )
            daily_site_v["Daily_Val"] = daily_site_v["raw"].fillna(0.0)

        v_site_rank_sum = (
            daily_site_v.groupby(["ID Site", "Nama Site", "Provinsi"], as_index=False, observed=True)
            .agg(Total_Val=("Daily_Val", "sum"), Active_Days=("Date_Floor", "nunique"))
        )
        v_site_rank_sum["Metric_Val"] = (v_site_rank_sum["Total_Val"] / total_rk_days).round(3)
        v_site_rank_sum["Label"] = (
            v_site_rank_sum["ID Site"].astype(str) + " (" + v_site_rank_sum["Nama Site"].astype(str).str[:14] + ")"
        )

        # Untuk Stream Error Rate (%) dan Ping (ms), nilai terkecil adalah performa terbaik
        lower_is_better = sel_v_rank_lbl in ("Stream Error Rate (%)", "Ping (ms)")
        if lower_is_better:
            v_top10 = v_site_rank_sum.nsmallest(10, "Metric_Val")
            v_worst10 = v_site_rank_sum.nlargest(10, "Metric_Val")
        else:
            v_top10 = v_site_rank_sum.nlargest(10, "Metric_Val")
            v_worst10 = v_site_rank_sum.nsmallest(10, "Metric_Val")

        v_bar_fmt = "%{text:,.3f}" if rk_fmt == ".3f" else "%{text:,.2f}"
        vrk_left, vrk_right = st.columns(2)

        with vrk_left:
            st.markdown(f"**🏆 Top 10 VSAT Sites — {sel_v_rank_lbl} ({sel_v_rank_period})**")
            fig_v_top10 = px.bar(
                v_top10,
                x="Label",
                y="Metric_Val",
                text="Metric_Val",
                color_discrete_sequence=["#1B3281"],
                hover_data={"Provinsi": True, "Active_Days": True},
            )
            fig_v_top10.update_traces(texttemplate=v_bar_fmt, textposition="outside")
            fig_v_top10.update_layout(
                height=380,
                margin=dict(l=10, r=10, t=30, b=10),
                xaxis_title="",
                yaxis_title=sel_v_rank_lbl,
                xaxis_tickangle=-90,
                xaxis_tickfont=dict(size=9.5),
                plot_bgcolor="white",
            )
            st.plotly_chart(fig_v_top10, use_container_width=True)

        with vrk_right:
            st.markdown(f"**📉 Worst 10 VSAT Sites — {sel_v_rank_lbl} ({sel_v_rank_period})**")
            fig_v_worst10 = px.bar(
                v_worst10,
                x="Label",
                y="Metric_Val",
                text="Metric_Val",
                color_discrete_sequence=["#E15759"],
                hover_data={"Provinsi": True, "Active_Days": True},
            )
            fig_v_worst10.update_traces(texttemplate=v_bar_fmt, textposition="outside")
            fig_v_worst10.update_layout(
                height=380,
                margin=dict(l=10, r=10, t=30, b=10),
                xaxis_title="",
                yaxis_title=sel_v_rank_lbl,
                xaxis_tickangle=-90,
                xaxis_tickfont=dict(size=9.5),
                plot_bgcolor="white",
            )
            st.plotly_chart(fig_v_worst10, use_container_width=True)

        del vts_df, daily_site_v, v_site_rank_sum
        gc.collect()


# =========================================================
# TAB 3B: POWER SYSTEM MONITORING (HOURLY / DAY / WEEK / MONTH / YEAR)
# =========================================================
with tab_power:
    if raw_power_df.empty:
        st.warning(
            f"Data Power System belum ditemukan di folder **`{POWER_DATA_FOLDER}/`** "
            f"(contoh: `2026_Week5_November_Power.csv`). Silakan upload file CSV mingguan ke folder `{POWER_DATA_FOLDER}/`."
        )
    else:
        p_mask = pd.Series(True, index=raw_power_df.index)
        if selected_years:
            p_mask &= raw_power_df["Year"].isin(selected_years)
        if selected_months:
            p_mask &= raw_power_df["Month_Label"].astype(str).isin(selected_months)
        if selected_provs:
            p_mask &= raw_power_df["Provinsi"].astype(str).isin(selected_provs)
        if selected_kabs:
            p_mask &= raw_power_df["Kab/Kota"].astype(str).isin(selected_kabs)
        if selected_brands and "Satellite/MW Brand" in raw_power_df.columns:
            p_mask &= raw_power_df["Satellite/MW Brand"].astype(str).isin(selected_brands + ["-"])
        if selected_status and "Status" in raw_power_df.columns:
            p_mask &= raw_power_df["Status"].astype(str).isin(selected_status + ["-"])

        power_base = raw_power_df[p_mask]
        if power_base.empty:
            st.warning("Tidak ada data Power System yang sesuai dengan Filter Operasional Global di atas.")
            st.stop()

        p_min_d = power_base["Date_Parsed"].min().date()
        p_max_d = power_base["Date_Parsed"].max().date()
        p_site_meta = (
            power_base[["ID Site", "ID Site Opsel", "Nama Site", "Provinsi", "Kab/Kota", "Satellite/MW Brand", "Penyedia Transmisi"]]
            .drop_duplicates(subset=["ID Site"])
            .astype(str)
        )

        with st.container(border=True):
            pw1, pw2, pw3, pw4, pw5 = st.columns([1.05, 0.95, 1.45, 0.85, 0.72])
            with pw1:
                p_date_range = st.date_input(
                    "📅 Tanggal Grafik Power:",
                    value=(p_min_d, p_max_d),
                    min_value=p_min_d,
                    max_value=p_max_d,
                    key="power_date_range",
                )
            with pw2:
                p_filter_mode = st.selectbox(
                    "🎛️ Mode Filter Site:",
                    ["Single Value", "Multiple Values (Custom List)"],
                    index=0,
                    key="power_filter_mode_sel",
                )

            p_site_opts = ["ALL SITES (Aggregate Terfilter)"] + sorted(
                (p_site_meta["ID Site"] + " | " + p_site_meta["ID Site Opsel"] + " - " + p_site_meta["Nama Site"]).tolist()
            )
            if p_filter_mode == "Single Value":
                with pw3:
                    p_sel_site_lbl = st.selectbox("🎯 Pilih Site ID Power:", p_site_opts, index=0, key="power_site_sel")
                p_custom_raw = ""
            else:
                with pw3:
                    p_custom_raw = st.text_area(
                        "📋 Paste Custom Sitelist Power (Site ID / Opsel ID):",
                        height=74,
                        placeholder="Contoh:\nKLB00111, KLB00112",
                        key="power_custom_sitelist",
                    )
                p_sel_site_lbl = "ALL SITES (Aggregate Terfilter)"

            with pw4:
                p_gran = st.selectbox(
                    "🗓️ Kategori Axis:",
                    ["Hourly", "Day", "Week", "Month", "Year"],
                    index=0,
                    key="power_gran_sel",
                )

            if isinstance(p_date_range, (tuple, list)) and len(p_date_range) == 2:
                pd_s, pd_e = p_date_range[0], p_date_range[1]
            elif isinstance(p_date_range, (tuple, list)) and len(p_date_range) == 1:
                pd_s = pd_e = p_date_range[0]
            else:
                pd_s = pd_e = p_date_range

            p_dt_df = power_base[(power_base["Date_Parsed"].dt.date >= pd_s) & (power_base["Date_Parsed"].dt.date <= pd_e)]
            if p_dt_df.empty:
                st.warning("Tidak ada data Power System pada rentang tanggal yang dipilih.")
                st.stop()

            p_period_str = f"{pd_s.strftime('%d %b %Y')} – {pd_e.strftime('%d %b %Y')}"
            if p_filter_mode == "Multiple Values (Custom List)":
                raw_toks = [t.strip().upper() for t in re.split(r"[,;\n\r\t|]+", str(p_custom_raw)) if t.strip()]
                exp_toks = []
                for tk in raw_toks:
                    exp_toks.extend([x.strip() for x in tk.split() if x.strip()])
                valid_psids = set(p_site_meta["ID Site"].astype(str).str.strip().str.upper().tolist())
                p_ops_map = {
                    str(r["ID Site Opsel"]).strip().upper(): str(r["ID Site"]).strip().upper()
                    for _, r in p_site_meta.iterrows()
                    if str(r["ID Site Opsel"]).strip().upper() not in ("", "-")
                }
                m_sids = []
                for tk in exp_toks:
                    if tk in valid_psids and tk not in m_sids:
                        m_sids.append(tk)
                    elif tk in p_ops_map and p_ops_map[tk] not in m_sids:
                        m_sids.append(p_ops_map[tk])
                if not exp_toks:
                    st.info("Silakan paste daftar Site ID pada kolom **Paste Custom Sitelist Power**.")
                    st.stop()
                if not m_sids:
                    st.warning("Tidak ada Site ID Power System yang cocok pada filter aktif.")
                    st.stop()
                p_scope_df = p_dt_df[p_dt_df["ID Site"].astype(str).str.strip().str.upper().isin(m_sids)]
                p_suffix = f"Custom_{len(m_sids)}_Sites"
                p_scope_title = f"Custom Sitelist Power ({len(m_sids)} Site) — {p_period_str}"
                p_banner_meta = f"Mode: <b>Multiple Values ({len(m_sids)} Site)</b> &nbsp;|&nbsp; Granularity: <b>{p_gran}</b> &nbsp;|&nbsp; Periode: <b>{html.escape(p_period_str)}</b>"
            elif p_sel_site_lbl == "ALL SITES (Aggregate Terfilter)":
                p_scope_df = p_dt_df
                p_suffix = "ALL SITES"
                p_scope_title = f"Agregat {p_scope_df['ID Site'].nunique()} Site Power System Terfilter ({p_period_str})"
                p_banner_meta = f"Scope: <b>ALL SITES ({p_scope_df['ID Site'].nunique()} Site)</b> &nbsp;|&nbsp; Granularity: <b>{p_gran}</b> &nbsp;|&nbsp; Periode: <b>{html.escape(p_period_str)}</b>"
            else:
                p_sid = p_sel_site_lbl.split(" | ")[0].strip()
                p_scope_df = p_dt_df[p_dt_df["ID Site"].astype(str) == p_sid]
                p_suffix = p_sid
                p_mrow = p_site_meta[p_site_meta["ID Site"] == p_sid].iloc[0]
                p_scope_title = f"{p_mrow['ID Site']} ({p_mrow['ID Site Opsel']}) — {p_mrow['Nama Site']} | {p_mrow['Kab/Kota']}, {p_mrow['Provinsi']} | {p_mrow['Satellite/MW Brand']}"
                p_banner_meta = f"Site: <b>{html.escape(p_mrow['ID Site'])} — {html.escape(p_mrow['Nama Site'])}</b> &nbsp;|&nbsp; Granularity: <b>{p_gran}</b> &nbsp;|&nbsp; Periode: <b>{html.escape(p_period_str)}</b>"

            with pw5:
                render_capture_button("Power_System_Report", p_suffix, "power-capture-start", "power-capture-end")

        if p_scope_df.empty:
            st.warning("Tidak ada data Power System untuk pilihan site tersebut pada rentang tanggal ini.")
            st.stop()

        st.markdown('<div id="power-capture-start"></div>', unsafe_allow_html=True)
        st.markdown(render_collab_banner("POWER SYSTEM & SOLAR RECTIFIER MONITORING — PAKET 6", p_banner_meta), unsafe_allow_html=True)
        st.info(f"**Scope Grafik Power:** {p_scope_title}")

        # --- SCOREBOARD RINGKASAN POWER SYSTEM (URUTAN SESUAI CHART) ---
        def _safe_mean(s: pd.Series) -> float:
            v = s.dropna()
            return float(v.mean()) if not v.empty else float("nan")

        sb_bus_v = _safe_mean(p_scope_df["Bus Voltage (V)"])
        sb_soc = _safe_mean(p_scope_df["Battery SOC (%)"])
        sb_batt_v = _safe_mean(p_scope_df[["Battery Voltage 1 (V)", "Battery Voltage 2 (V)", "Battery Voltage 3 (V)"]].mean(axis=1))
        sb_bts_w = _safe_mean(p_scope_df["BTS Power (Watt)"])
        sb_trans_w = _safe_mean(p_scope_df["Trans Power (Watt)"])
        sb_pv_curr = _safe_mean(
            p_scope_df["PV Current 1 (Ampere)"].fillna(0.0)
            + p_scope_df["PV Current 2 (Ampere)"].fillna(0.0)
            + p_scope_df["PV Current 3 (Ampere)"].fillna(0.0)
        )
        sb_pv_volt = _safe_mean(p_scope_df[["PV Voltage 1 (V)", "PV Voltage 2 (V)", "PV Voltage 3 (V)"]].mean(axis=1))
        sb_chg1_a = _safe_mean(p_scope_df["Charging 1 (Ampere)"])
        sb_chg2_a = _safe_mean(p_scope_df["Charging 2 (Ampere)"])

        def _fmt_sb(val: float, unit: str, dec: int = 2) -> str:
            return "N/A" if pd.isna(val) else f"{val:,.{dec}f} {unit}"

        pk_cols = st.columns(9)
        for kw, kl, kv in zip(
            pk_cols,
            [
                "Busbar Volt (V)", "Battery SOC (%)", "Battery Volt (V)",
                "BTS Power (W)", "Trans Power (W)", "Total PV Curr (A)",
                "Avg PV Volt (V)", "Charging 1 (A)", "Charging 2 (A)",
            ],
            [
                _fmt_sb(sb_bus_v, "V"), _fmt_sb(sb_soc, "%", 1), _fmt_sb(sb_batt_v, "V"),
                _fmt_sb(sb_bts_w, "W", 1), _fmt_sb(sb_trans_w, "W", 1), _fmt_sb(sb_pv_curr, "A"),
                _fmt_sb(sb_pv_volt, "V"), _fmt_sb(sb_chg1_a, "A"), _fmt_sb(sb_chg2_a, "A"),
            ],
        ):
            kw.metric(kl, kv)

        st.markdown("")

        # --- AGREGASI AXIS KONDISIONAL (HOURLY / DAY / WEEK / MONTH / YEAR) ---
        if p_gran == "Hourly":
            pt_sort = p_scope_df["DateTime_Parsed"].dt.floor("h")
            pt_label = pt_sort.dt.strftime("%d/%m %H:%M")
        elif p_gran == "Day":
            pt_sort = p_scope_df["Date_Parsed"].dt.floor("D")
            pt_label = pt_sort.dt.strftime("%m/%d/%Y")
        elif p_gran == "Week":
            _, pt_sort, _, pt_label = build_sun_sat_week_cols(p_scope_df["Date_Parsed"])
        elif p_gran == "Month":
            pt_sort = p_scope_df["Date_Parsed"].dt.to_period("M").dt.to_timestamp()
            pt_label = p_scope_df["Date_Parsed"].dt.strftime("%b %Y")
        else:
            pt_sort = p_scope_df["Date_Parsed"].dt.to_period("Y").dt.to_timestamp()
            pt_label = p_scope_df["Date_Parsed"].dt.strftime("%Y")

        pts_tmp = p_scope_df[POWER_NUM_COLS].copy()
        pts_tmp["Time_Sort"] = pt_sort
        pts_tmp["Time_Label"] = pt_label

        pts_df = (
            pts_tmp.groupby(["Time_Sort", "Time_Label"], as_index=False, observed=True)
            .mean(numeric_only=True)
            .sort_values("Time_Sort")
        )
        del pts_tmp

        def _render_power_multi_chart(
            df_p: pd.DataFrame,
            series_cfg: list[tuple[str, str, str]],
            title_txt: str,
            y_unit: str,
            ref_line: float | None = None,
        ):
            fig_pw = go.Figure()
            for col_name, legend_name, hex_color in series_cfg:
                if col_name in df_p.columns and df_p[col_name].notna().any():
                    fig_pw.add_trace(
                        go.Scatter(
                            x=df_p["Time_Label"],
                            y=df_p[col_name].round(2),
                            mode="lines+markers" if len(df_p) <= 36 else "lines",
                            name=legend_name,
                            line=dict(color=hex_color, width=2.0),
                            marker=dict(size=4, color=hex_color),
                            connectgaps=False,
                            hovertemplate=f"%{{x}}<br>{legend_name}: <b>%{{y:.2f}} {y_unit}</b><extra></extra>",
                        )
                    )
            if ref_line is not None:
                fig_pw.add_hline(
                    y=ref_line,
                    line_dash="dash",
                    line_color="#E15759",
                    line_width=1.3,
                    annotation_text=f"Threshold ({ref_line:.0f}{y_unit})",
                    annotation_position="bottom left",
                    annotation_font=dict(size=9, color="#E15759"),
                )
            fig_pw.update_layout(
                title=dict(text=title_txt, font=dict(size=12.5, color="#1E293B"), x=0.5, xanchor="center"),
                height=250,
                margin=dict(l=35, r=15, t=38, b=42),
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                xaxis=dict(
                    type="category",
                    title="",
                    tickangle=-90 if len(df_p) > 18 else (-35 if len(df_p) > 6 else 0),
                    tickfont=dict(size=8.5, color="#64748B"),
                    showgrid=False,
                ),
                yaxis=dict(title=y_unit, tickfont=dict(size=9.5, color="#64748B"), gridcolor="#F1F5F9"),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=8.5)),
            )
            with st.container(border=True):
                st.plotly_chart(fig_pw, use_container_width=True)

        # --- 9 CHARTS POWER SYSTEM (URUTAN ATAS KE BAWAH + THRESHOLD BATTERY 48V) ---
        power_chart_specs = [
            ([("Bus Voltage (V)", "Busbar Voltage", "#4E79A7")], f"Busbar Voltage (V) — {p_suffix}", "V", None),
            ([("Battery SOC (%)", "Battery SOC", "#16A34A")], f"Battery SOC (%) — {p_suffix}", "%", 20.0),
            (
                [
                    ("Battery Voltage 1 (V)", "Batt Volt 1", "#1B3281"),
                    ("Battery Voltage 2 (V)", "Batt Volt 2", "#0284C7"),
                    ("Battery Voltage 3 (V)", "Batt Volt 3", "#16A34A"),
                ],
                f"Battery Voltage (V) — {p_suffix}",
                "V",
                48.0,
            ),
            ([("BTS Power (Watt)", "BTS Power", "#1B3281")], f"BTS Power (Watt) — {p_suffix}", "Watt", None),
            ([("Trans Power (Watt)", "Trans Power", "#F37021")], f"Trans Power (Watt) — {p_suffix}", "Watt", None),
            (
                [
                    ("PV Current 1 (Ampere)", "PV Curr 1", "#1B3281"),
                    ("PV Current 2 (Ampere)", "PV Curr 2", "#F37021"),
                    ("PV Current 3 (Ampere)", "PV Curr 3", "#16A34A"),
                ],
                f"PV Current 1 / 2 / 3 (Ampere) — {p_suffix}",
                "A",
                None,
            ),
            (
                [
                    ("PV Voltage 1 (V)", "PV Volt 1", "#1B3281"),
                    ("PV Voltage 2 (V)", "PV Volt 2", "#F37021"),
                    ("PV Voltage 3 (V)", "PV Volt 3", "#16A34A"),
                ],
                f"PV Voltage 1 / 2 / 3 (V) — {p_suffix}",
                "V",
                None,
            ),
            ([("Charging 1 (Ampere)", "Charging 1", "#1B3281")], f"Charging 1 (Ampere) — {p_suffix}", "A", None),
            ([("Charging 2 (Ampere)", "Charging 2", "#0F766E")], f"Charging 2 (Ampere) — {p_suffix}", "A", None),
        ]

        for r_idx in range(0, 9, 3):
            p_cols = st.columns(3)
            for cw, (s_cfg, c_title, c_unit, c_ref) in zip(p_cols, power_chart_specs[r_idx:r_idx + 3]):
                with cw:
                    _render_power_multi_chart(pts_df, s_cfg, c_title, c_unit, c_ref)

        st.markdown('<div id="power-capture-end"></div>', unsafe_allow_html=True)

        # ---------------------------------------------------------
        # ALERT TABLES: LOW CHARGING, LOW SOC, LOW BATT VOLTAGE (00:01-06:00 <48V) & UNMON
        # ---------------------------------------------------------
        import datetime as _dt

        st.divider()
        st.subheader("🚨 Power System Anomaly & Alert Tables (Low Charging, Low SOC, Low Voltage 00:01–06:00 & UNMON)")

        batt_volt_cols = [
            c for c in ["Battery Voltage 1 (V)", "Battery Voltage 2 (V)", "Battery Voltage 3 (V)"]
            if c in p_dt_df.columns
        ]

        p_alert_src = p_dt_df.copy()
        if batt_volt_cols:
            p_alert_src["Batt_Volt_Row_Min"] = p_alert_src[batt_volt_cols].min(axis=1, skipna=True)
            p_alert_src["Batt_Volt_Row_Avg"] = p_alert_src[batt_volt_cols].mean(axis=1, skipna=True)
        else:
            p_alert_src["Batt_Volt_Row_Min"] = pd.Series(float("nan"), index=p_alert_src.index)
            p_alert_src["Batt_Volt_Row_Avg"] = pd.Series(float("nan"), index=p_alert_src.index)

        p_site_alert = (
            p_alert_src.groupby(
                ["Provinsi", "Kab/Kota", "ID Site", "ID Site Opsel", "Nama Site", "Satellite/MW Brand"],
                as_index=False,
                observed=True,
            )
            .agg(
                Sample_Hours=("DateTime_Parsed", "nunique"),
                Avg_Charging_W=("Total_Charging_Watt", "mean"),
                Max_Charging_W=("Total_Charging_Watt", "max"),
                Avg_Chg1_A=("Charging 1 (Ampere)", "mean"),
                Avg_PV_V1=("PV Voltage 1 (V)", "mean"),
                Avg_PV_V2=("PV Voltage 2 (V)", "mean"),
                Avg_Bus_V=("Bus Voltage (V)", "mean"),
                Min_SOC_Pct=("Battery SOC (%)", "min"),
                Avg_SOC_Pct=("Battery SOC (%)", "mean"),
                Avg_BTS_W=("BTS Power (Watt)", "mean"),
                Avg_Trans_W=("Trans Power (Watt)", "mean"),
            )
        )
        for c_str in ["Provinsi", "Kab/Kota", "ID Site", "ID Site Opsel", "Nama Site", "Satellite/MW Brand"]:
            p_site_alert[c_str] = p_site_alert[c_str].astype(str)

        t_win_start = _dt.time(0, 1)
        t_win_end = _dt.time(6, 0)
        p_batt_win_src = p_alert_src[
            p_alert_src["DateTime_Parsed"].notna()
            & p_alert_src["DateTime_Parsed"].dt.time.between(t_win_start, t_win_end, inclusive="both")
        ].copy()

        if not p_batt_win_src.empty:
            p_batt_win_agg = (
                p_batt_win_src.groupby(
                    ["Provinsi", "Kab/Kota", "ID Site", "ID Site Opsel", "Nama Site", "Satellite/MW Brand"],
                    as_index=False,
                    observed=True,
                )
                .agg(
                    Night_Samples_00_06=("DateTime_Parsed", "nunique"),
                    Min_Batt_V=("Batt_Volt_Row_Min", "min"),
                    Avg_Batt_V=("Batt_Volt_Row_Avg", "mean"),
                    Night_Bus_V=("Bus Voltage (V)", "mean"),
                    Night_Min_SOC_Pct=("Battery SOC (%)", "min"),
                    Night_Avg_Chg_W=("Total_Charging_Watt", "mean"),
                )
            )
            for c_str in ["Provinsi", "Kab/Kota", "ID Site", "ID Site Opsel", "Nama Site", "Satellite/MW Brand"]:
                p_batt_win_agg[c_str] = p_batt_win_agg[c_str].astype(str)
        else:
            p_batt_win_agg = pd.DataFrame(
                columns=[
                    "Provinsi", "Kab/Kota", "ID Site", "ID Site Opsel", "Nama Site", "Satellite/MW Brand",
                    "Night_Samples_00_06", "Min_Batt_V", "Avg_Batt_V", "Night_Bus_V", "Night_Min_SOC_Pct", "Night_Avg_Chg_W",
                ]
            )

        low_chg_df = (
            p_site_alert[p_site_alert["Avg_Charging_W"].notna() & (p_site_alert["Avg_Charging_W"] < 500.0)]
            .sort_values("Avg_Charging_W", ascending=True)
            .round(2)
        )
        low_soc_df = (
            p_site_alert[p_site_alert["Min_SOC_Pct"].notna() & (p_site_alert["Min_SOC_Pct"] < 20.0)]
            .sort_values("Min_SOC_Pct", ascending=True)
            .round(2)
        )
        low_volt_df = (
            p_batt_win_agg[p_batt_win_agg["Min_Batt_V"].notna() & (p_batt_win_agg["Min_Batt_V"] < 48.0)]
            .sort_values("Min_Batt_V", ascending=True)
            .round(2)
            .copy()
        )
        if not low_volt_df.empty:
            low_volt_df["Window_00_06"] = "00:01–06:00"
            low_volt_df["Remarks"] = "Low Voltage (00:01–06:00)"

        # --- FILTER PERIODE UNMON ---
        unmon_mode_col1, unmon_mode_col2 = st.columns([1.25, 2.75])
        with unmon_mode_col1:
            unmon_period_mode = st.selectbox(
                "🗓️ Cek UNMON Per:",
                ["Day", "Week", "Month", "Custom Date"],
                index=1,
                key="power_unmon_period_mode",
            )

        master_pwr_sites = (
            raw_power_df[["Provinsi", "Kab/Kota", "ID Site", "ID Site Opsel", "Nama Site", "Satellite/MW Brand"]]
            .drop_duplicates(subset=["ID Site"])
            .copy()
        )
        for c_str in ["Provinsi", "Kab/Kota", "ID Site", "ID Site Opsel", "Nama Site", "Satellite/MW Brand"]:
            master_pwr_sites[c_str] = master_pwr_sites[c_str].astype(str).str.strip()

        if selected_provs:
            master_pwr_sites = master_pwr_sites[master_pwr_sites["Provinsi"].str.upper().isin([p.upper() for p in selected_provs])]
        if selected_kabs:
            master_pwr_sites = master_pwr_sites[master_pwr_sites["Kab/Kota"].str.upper().isin([k.upper() for k in selected_kabs])]
        if selected_brands:
            master_pwr_sites = master_pwr_sites[
                master_pwr_sites["Satellite/MW Brand"].str.upper().isin([b.upper() for b in selected_brands] + ["-"])
            ]

        if unmon_period_mode == "Day":
            day_opts = sorted(raw_power_df["Date_Parsed"].dropna().dt.date.unique(), reverse=True)
            default_day = pd_e if pd_e in day_opts else (day_opts[0] if day_opts else p_max_d)
            with unmon_mode_col2:
                sel_unmon_day = st.selectbox(
                    "Pilih Tanggal (Daily):",
                    day_opts,
                    index=day_opts.index(default_day) if default_day in day_opts else 0,
                    key="power_unmon_day",
                )
            monitored_df = raw_power_df[raw_power_df["Date_Parsed"].dt.date == sel_unmon_day]
            unmon_period_label = str(sel_unmon_day)
        elif unmon_period_mode == "Week":
            wk_opts = (
                raw_power_df[["Week_Sort", "Week_Label"]]
                .dropna()
                .drop_duplicates()
                .sort_values("Week_Sort", ascending=False)["Week_Label"]
                .astype(str)
                .tolist()
            )
            default_wk = [w for w in wk_opts if w in set(p_dt_df["Week_Label"].astype(str))] or (wk_opts[:1] if wk_opts else [])
            with unmon_mode_col2:
                sel_unmon_wks = st.multiselect("Pilih Week Power:", wk_opts, default=default_wk, key="power_unmon_weeks")
            monitored_df = raw_power_df[raw_power_df["Week_Label"].astype(str).isin(sel_unmon_wks)] if sel_unmon_wks else raw_power_df.iloc[0:0]
            unmon_period_label = ", ".join(sel_unmon_wks) if sel_unmon_wks else "-"
        elif unmon_period_mode == "Month":
            mo_opts = (
                raw_power_df[["Month_Sort", "Month_Label"]]
                .dropna()
                .drop_duplicates()
                .sort_values("Month_Sort", ascending=False)["Month_Label"]
                .astype(str)
                .tolist()
            )
            default_mo = [m for m in mo_opts if m in set(p_dt_df["Month_Label"].astype(str))] or (mo_opts[:1] if mo_opts else [])
            with unmon_mode_col2:
                sel_unmon_mos = st.multiselect("Pilih Bulan Power:", mo_opts, default=default_mo, key="power_unmon_months")
            monitored_df = raw_power_df[raw_power_df["Month_Label"].astype(str).isin(sel_unmon_mos)] if sel_unmon_mos else raw_power_df.iloc[0:0]
            unmon_period_label = ", ".join(sel_unmon_mos) if sel_unmon_mos else "-"
        else:
            with unmon_mode_col2:
                u_date_range = st.date_input(
                    "Pilih Custom Date Range:",
                    value=(pd_s, pd_e),
                    min_value=p_min_d,
                    max_value=p_max_d,
                    key="power_unmon_custom_dates",
                )
            if isinstance(u_date_range, (tuple, list)) and len(u_date_range) == 2:
                ud_s, ud_e = u_date_range[0], u_date_range[1]
            elif isinstance(u_date_range, (tuple, list)) and len(u_date_range) == 1:
                ud_s = ud_e = u_date_range[0]
            else:
                ud_s = ud_e = u_date_range
            monitored_df = raw_power_df[
                (raw_power_df["Date_Parsed"].dt.date >= ud_s) & (raw_power_df["Date_Parsed"].dt.date <= ud_e)
            ]
            unmon_period_label = f"{ud_s} s/d {ud_e}"

        monitored_sids = set(monitored_df["ID Site"].astype(str).str.strip().unique()) if not monitored_df.empty else set()
        unmon_df = master_pwr_sites[~master_pwr_sites["ID Site"].isin(monitored_sids)].sort_values(["Provinsi", "ID Site"]).copy()
        if not unmon_df.empty:
            unmon_df["Periode"] = unmon_period_label
            unmon_df["Remarks"] = "UNMON (No Power Data)"

        # --- ROW 1: LOW CHARGING (< 500W) & LOW SOC (< 20%) ---
        al_left, al_right = st.columns(2)
        with al_left:
            with st.container(border=True):
                h_lc1, h_lc2 = st.columns([3.2, 1.0])
                with h_lc1:
                    st.markdown(
                        f"<div style='font-size:0.86rem;font-weight:700;padding-top:3px;'>"
                        f"⚡ Low Charging Sites (&lt; 500 Watt) — {len(low_chg_df)} Site</div>",
                        unsafe_allow_html=True,
                    )
                with h_lc2:
                    st.download_button(
                        "📥 CSV",
                        data=low_chg_df.to_csv(index=False).encode("utf-8"),
                        file_name=f"Low_Charging_Sites_{pd_s}_{pd_e}.csv",
                        mime="text/csv",
                        disabled=low_chg_df.empty,
                        key="dl_low_charging_csv",
                    )
                if low_chg_df.empty:
                    st.success("Tidak ada site dengan rata-rata Charging < 500 Watt pada periode ini.")
                else:
                    lc_cols = [
                        "Provinsi", "ID Site", "Nama Site", "Avg_Charging_W", "Max_Charging_W",
                        "Avg_Chg1_A", "Avg_PV_V1", "Avg_PV_V2", "Avg_SOC_Pct",
                    ]
                    st.dataframe(low_chg_df[lc_cols], use_container_width=True, hide_index=True, height=310)

        with al_right:
            with st.container(border=True):
                h_ls1, h_ls2 = st.columns([3.2, 1.0])
                with h_ls1:
                    st.markdown(
                        f"<div style='font-size:0.86rem;font-weight:700;padding-top:3px;'>"
                        f"🪫 Low Battery SOC Sites (&lt; 20%) — {len(low_soc_df)} Site</div>",
                        unsafe_allow_html=True,
                    )
                with h_ls2:
                    st.download_button(
                        "📥 CSV",
                        data=low_soc_df.to_csv(index=False).encode("utf-8"),
                        file_name=f"Low_SOC_Sites_{pd_s}_{pd_e}.csv",
                        mime="text/csv",
                        disabled=low_soc_df.empty,
                        key="dl_low_soc_csv",
                    )
                if low_soc_df.empty:
                    st.success("Tidak ada site dengan Battery SOC < 20% pada periode ini.")
                else:
                    ls_cols = [
                        "Provinsi", "ID Site", "Nama Site", "Min_SOC_Pct", "Avg_SOC_Pct",
                        "Avg_Bus_V", "Avg_Charging_W", "Avg_BTS_W", "Avg_Trans_W",
                    ]
                    st.dataframe(low_soc_df[ls_cols], use_container_width=True, hide_index=True, height=310)

        # --- ROW 2: LOW VOLTAGE (00:01-06:00 <48V) + KORELASI & UNMON SITES ---
        al2_left, al2_right = st.columns(2)
        with al2_left:
            with st.container(border=True):
                h_lv1, h_lv2 = st.columns([3.2, 1.0])
                with h_lv1:
                    st.markdown(
                        f"<div style='font-size:0.86rem;font-weight:700;padding-top:3px;'>"
                        f"🔋 Low Voltage Sites (00:01–06:00, Batt &lt; 48V) — {len(low_volt_df)} Site</div>",
                        unsafe_allow_html=True,
                    )
                with h_lv2:
                    st.download_button(
                        "📥 CSV",
                        data=low_volt_df.to_csv(index=False).encode("utf-8"),
                        file_name=f"Low_Battery_Voltage_48V_0001_0600_{pd_s}_{pd_e}.csv",
                        mime="text/csv",
                        disabled=low_volt_df.empty,
                        key="dl_low_voltage_csv",
                    )
                if low_volt_df.empty:
                    st.success("Tidak ada site dengan Battery Voltage < 48V pada rentang jam 00:01–06:00 di periode ini.")
                else:
                    lv_cols = [
                        "Provinsi", "ID Site", "Nama Site", "Remarks", "Min_Batt_V",
                        "Avg_Batt_V", "Night_Bus_V", "Night_Min_SOC_Pct", "Night_Samples_00_06",
                    ]
                    st.dataframe(low_volt_df[lv_cols], use_container_width=True, hide_index=True, height=310)

            kpi_corr_src = filtered_df[
                (filtered_df["Date_Parsed"].dt.date >= pd_s)
                & (filtered_df["Date_Parsed"].dt.date <= pd_e)
            ]
            if not kpi_corr_src.empty and not p_batt_win_agg.empty:
                kpi_site_av = (
                    kpi_corr_src.groupby("Site ID", as_index=False, observed=True)
                    .agg(
                        KPI_Avail_Num=("Availability Num", "sum"),
                        KPI_Avail_Den=("Availability Denum", "sum"),
                        KPI_Avail_Mean=("Availability (%)", "mean"),
                        KPI_Down_Days=("Availability (%)", lambda s: int((s.fillna(0.0) == 0).sum())),
                    )
                )
                kpi_site_av["Site_ID_Key"] = kpi_site_av["Site ID"].astype(str).str.strip().str.upper()
                kpi_site_av["KPI_Avail_Pct"] = (
                    (kpi_site_av["KPI_Avail_Num"] / kpi_site_av["KPI_Avail_Den"].replace(0, float("nan"))) * 100.0
                ).fillna(kpi_site_av["KPI_Avail_Mean"]).round(2)

                corr_df = p_batt_win_agg.copy()
                corr_df["Site_ID_Key"] = corr_df["ID Site"].astype(str).str.strip().str.upper()
                corr_df = pd.merge(
                    corr_df,
                    kpi_site_av[["Site_ID_Key", "KPI_Avail_Pct", "KPI_Down_Days"]],
                    on="Site_ID_Key",
                    how="left",
                )
                corr_df["Is_Low_Volt_00_06"] = corr_df["Min_Batt_V"].notna() & (corr_df["Min_Batt_V"] < 48.0)
                corr_df["Is_Avail_Breach"] = corr_df["KPI_Avail_Pct"].notna() & (corr_df["KPI_Avail_Pct"] < sla_threshold)

                lv_only_corr = corr_df[corr_df["Is_Low_Volt_00_06"]]
                lv_and_breach = int(lv_only_corr["Is_Avail_Breach"].sum())
                lv_and_ok = int((~lv_only_corr["Is_Avail_Breach"] & lv_only_corr["KPI_Avail_Pct"].notna()).sum())
                breach_and_lv = int((corr_df["Is_Low_Volt_00_06"] & corr_df["Is_Avail_Breach"]).sum())
                tot_avail_breach = int(corr_df["Is_Avail_Breach"].sum())

                with st.container(border=True):
                    st.markdown(
                        f"<div style='font-size:0.85rem;font-weight:700;margin-bottom:4px;'>"
                        f"🔗 Korelasi Low Voltage (00:01–06:00, &lt;48V) vs KPI Availability (&lt;{sla_threshold:.0f}%)</div>",
                        unsafe_allow_html=True,
                    )
                    kc1, kc2, kc3, kc4 = st.columns(4)
                    kc1.metric("Low Volt & Avail < SLA", f"{lv_and_breach} Site", f"dari {len(lv_only_corr)} site Low Volt", delta_color="inverse")
                    kc2.metric("Low Volt & Avail >= SLA", f"{lv_and_ok} Site", "Early warning (belum < SLA)", delta_color="off")
                    kc3.metric("Porsi Avail < SLA yg Low Volt", f"{breach_and_lv} / {tot_avail_breach}", "Site breach karena/saat Low Volt", delta_color="off")
                    pct_lv_breach = (lv_and_breach / len(lv_only_corr) * 100.0) if len(lv_only_corr) > 0 else 0.0
                    kc4.metric("Hit Rate Low Volt -> < SLA", f"{pct_lv_breach:.1f}%", f"Periode {pd_s} s/d {pd_e}", delta_color="off")

                    ct_tbl = pd.crosstab(
                        corr_df["Is_Low_Volt_00_06"].map({True: "Batt < 48V (00:01–06:00)", False: "Batt >= 48V (00:01–06:00)"}),
                        corr_df["Is_Avail_Breach"].map({True: f"Avail < {sla_threshold:.0f}%", False: f"Avail >= {sla_threshold:.0f}%"}),
                        margins=True,
                        margins_name="Total",
                    ).reset_index()

                    col_low_av = f"Avail < {sla_threshold:.0f}%"
                    col_high_av = f"Avail >= {sla_threshold:.0f}%"
                    for c_req in [col_low_av, col_high_av, "Total"]:
                        if c_req not in ct_tbl.columns:
                            ct_tbl[c_req] = 0

                    def _build_corr_analisa(row):
                        grp = str(row.iloc[0])
                        n_low = int(row[col_low_av])
                        n_high = int(row[col_high_av])
                        n_tot = int(row["Total"])
                        pct_low = (n_low / n_tot * 100.0) if n_tot > 0 else 0.0
                        if "Batt < 48V" in grp:
                            return (
                                f"{n_low}/{n_tot} site ({pct_low:.1f}%) ikut breach Avail < {sla_threshold:.0f}%; "
                                f"{n_high} site ({100.0 - pct_low:.1f}%) masih aman (early warning / cek sensor batt)"
                            )
                        if "Batt >= 48V" in grp:
                            return (
                                f"{n_low}/{n_tot} site ({pct_low:.1f}%) breach Avail < {sla_threshold:.0f}% bukan karena low batt malam "
                                f"(cek transmisi/VSAT/down mendadak)"
                            )
                        share_of_breach_pct = (n_low / max(tot_avail_breach, 1)) * 100.0
                        return (
                            f"Total {n_tot} site: {n_low} site Avail < {sla_threshold:.0f}% "
                            f"({breach_and_lv}/{tot_avail_breach} = {share_of_breach_pct:.1f}% bertepatan dengan Batt < 48V)"
                        )

                    ct_tbl["Analisa"] = ct_tbl.apply(_build_corr_analisa, axis=1)
                    st.dataframe(ct_tbl, use_container_width=True, hide_index=True)

        with al2_right:
            with st.container(border=True):
                h_un1, h_un2 = st.columns([3.2, 1.0])
                with h_un1:
                    st.markdown(
                        f"<div style='font-size:0.86rem;font-weight:700;padding-top:3px;'>"
                        f"📭 UNMON Sites (No Power Data) — {len(unmon_df)} Site</div>",
                        unsafe_allow_html=True,
                    )
                with h_un2:
                    st.download_button(
                        "📥 CSV",
                        data=unmon_df.to_csv(index=False).encode("utf-8"),
                        file_name=f"Unmon_Power_Sites_{unmon_period_mode}.csv",
                        mime="text/csv",
                        disabled=unmon_df.empty,
                        key="dl_unmon_power_csv",
                    )
                if unmon_df.empty:
                    st.success(f"Semua site pada repository ter-monitoring pada periode ({unmon_period_label}).")
                else:
                    un_cols = ["Provinsi", "Kab/Kota", "ID Site", "Nama Site", "Satellite/MW Brand", "Periode", "Remarks"]
                    st.dataframe(unmon_df[un_cols], use_container_width=True, hide_index=True, height=310)

        del pts_df, p_site_alert, p_alert_src, p_batt_win_src, p_batt_win_agg
        gc.collect()


# =========================================================
# TAB 4: ANALISA KPI, TIMING ADVANCE & G-NET TILT SIMULATOR
# =========================================================
if tab_analisa is not None:
  with tab_analisa:
      an_month_list = (
          filtered_df[["Month_Sort", "Month_Label"]]
          .dropna().drop_duplicates().sort_values("Month_Sort", ascending=False)["Month_Label"]
          .astype(str).tolist()
      )
      an_week_list = (
          filtered_df[["Week_Sort", "Week_Label"]]
          .dropna().drop_duplicates().sort_values("Week_Sort", ascending=False)["Week_Label"]
          .astype(str).tolist()
      )
      min_d_an = filtered_df["Date_Parsed"].min().date()
      max_d_an = filtered_df["Date_Parsed"].max().date()

      with st.container(border=True):
          ac1, ac2, ac3, ac4, ac5 = st.columns([0.85, 1.25, 1.05, 1.45, 0.72])
          with ac1:
              an_mode = st.radio("⏱️ Mode Periode:", ["Monthly", "Weekly", "Custom Date"], horizontal=True, key="an_period_mode")

          if an_mode == "Monthly":
              with ac2:
                  an_sel_month = st.selectbox("📅 Bulan Analisa:", an_month_list, index=0, key="an_month_sel")
              an_df = filtered_df[filtered_df["Month_Label"].astype(str) == an_sel_month]
              an_period_lbl = an_sel_month
          elif an_mode == "Weekly":
              with ac2:
                  an_sel_weeks = st.multiselect("📅 Pilih Week:", an_week_list, default=[an_week_list[0]] if an_week_list else [], key="an_week_sel")
              if not an_sel_weeks:
                  st.info("Pilih minimal 1 minggu untuk dianalisa.")
                  st.stop()
              an_df = filtered_df[filtered_df["Week_Label"].astype(str).isin(an_sel_weeks)]
              an_period_lbl = ", ".join(an_sel_weeks) if len(an_sel_weeks) <= 2 else f"{len(an_sel_weeks)} Weeks"
          else:
              with ac2:
                  an_custom_range = st.date_input("📅 Rentang Tanggal (KPI & TA):", value=(min_d_an, max_d_an), min_value=min_d_an, max_value=max_d_an, key="an_custom_dates")
              if isinstance(an_custom_range, (tuple, list)) and len(an_custom_range) == 2:
                  c_s, c_e = an_custom_range[0], an_custom_range[1]
              elif isinstance(an_custom_range, (tuple, list)) and len(an_custom_range) == 1:
                  c_s = c_e = an_custom_range[0]
              else:
                  c_s = c_e = an_custom_range
              an_df = filtered_df[(filtered_df["Date_Parsed"].dt.date >= c_s) & (filtered_df["Date_Parsed"].dt.date <= c_e)]
              an_period_lbl = f"{c_s.strftime('%d %b %Y')} – {c_e.strftime('%d %b %Y')}"

          if an_df.empty:
              st.warning("Tidak ada data pada periode analisa tersebut.")
              st.stop()

          an_start_date = an_df["Date_Parsed"].min().date()
          an_end_date = an_df["Date_Parsed"].max().date()

          with ac3:
              an_category = st.selectbox("📊 Filter Kategori:", ["All Categories", "Availability", "Accessibility", "Retainability"], index=0, key="an_category_sel")
          with ac4:
              raw_an_site_labels = (
                  site_meta_df["Site ID"].astype(str)
                  + " | "
                  + site_meta_df["Site ID Opsel"].astype(str)
                  + " - "
                  + site_meta_df["Site Name"].astype(str)
              ).tolist()
              an_site_options = ["ALL SITES (Network Overview)"] + sorted(
                  str(x) for x in raw_an_site_labels if x is not None
              )
              an_selected_site = st.selectbox("🎯 Filter Site Level:", an_site_options, index=0, key="an_site_level_sel")

          an_tag = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in an_period_lbl)
          with ac5:
              render_capture_button("KPI_RCA_Analysis", an_tag, "rca-capture-start", "rca-capture-end")

      rca_sites = build_site_summary(an_df)
      rca_diag_cols = rca_sites.apply(diagnose_site_rca, axis=1)
      rca_sites = pd.concat([rca_sites, rca_diag_cols], axis=1)

      st.markdown('<div id="rca-capture-start"></div>', unsafe_allow_html=True)

      # MODE A: SPECIFIC SITE-LEVEL DEEP DIAGNOSTIC + TA + G-NET TILT COVERAGE
      if an_selected_site != "ALL SITES (Network Overview)":
          sel_sid = an_selected_site.split(" | ")[0].strip()
          site_row_df = rca_sites[rca_sites["Site ID"] == sel_sid]
          if site_row_df.empty:
              st.warning(f"Site `{sel_sid}` tidak memiliki record pada periode {an_period_lbl}.")
              st.stop()

          s_rec = site_row_df.iloc[0]
          s_daily_df = an_df[an_df["Site ID"].astype(str) == sel_sid].sort_values("Date_Parsed")
          s_ta_df = load_ta_for_site_and_range(sel_sid, an_start_date, an_end_date, ta_file_sig, CACHE_VERSION)
          ta_stats = compute_ta_summary_for_site(s_ta_df)
          rf_geo = rf_geo_map.get(sel_sid, {"has_engpar": False})
          has_engpar = rf_geo.get("has_engpar", False)

          site_rca_meta = (
              f"Site: <b>{html.escape(sel_sid)} ({html.escape(str(s_rec['Site ID Opsel']))}) — {html.escape(str(s_rec['Site Name']))}</b> &nbsp;|&nbsp; "
              f"Periode: <b>{html.escape(an_period_lbl)}</b> ({an_start_date.strftime('%d %b')} – {an_end_date.strftime('%d %b %Y')}) &nbsp;|&nbsp; "
              f"Kategori Fokus: <b>{html.escape(an_category)}</b>"
          )
          st.markdown(render_collab_banner(f"SITE-LEVEL DEEP ROOT CAUSE & RF COVERAGE ANALYSIS — {sel_sid}", site_rca_meta), unsafe_allow_html=True)

          has_acc_val = pd.notna(s_rec["Accessibility (%)"]) and s_rec["Accessibility (%)"] > 0
          has_ret_val = pd.notna(s_rec["Retainability (%)"]) and s_rec["Retainability (%)"] > 0
          acc_disp = f"{s_rec['Accessibility (%)']:.2f}%" if has_acc_val else "N/A"
          acc_sub = f"RRC:{s_rec['RRC SR (%)']:.1f}% | ERAB:{s_rec['ERAB SR (%)']:.1f}%" if has_acc_val else "No active data"
          ret_disp = f"{s_rec['Retainability (%)']:.2f}%" if has_ret_val else "N/A"
          ret_sub = f"eRAB Drop: {s_rec['eRAB Drop Rate (%)']:.2f}%" if has_ret_val else "No active data"
          s1_disp = f"{s_rec['S1 SR (%)']:.2f}%" if pd.notna(s_rec["S1 SR (%)"]) and s_rec["S1 SR (%)"] > 0 else "N/A"

          m1, m2, m3, m4, m5, m6, m7, m8 = st.columns(8)
          m1.metric("Availability (%)", f"{s_rec['Availability (%)']:.2f}%", f"Down: {int(s_rec['Down_Days'])} hr | Flap: {int(s_rec['Flap_Days'])} hr", delta_color="off")
          m2.metric("Accessibility (%)", acc_disp, acc_sub, delta_color="off")
          m3.metric("Retainability (%)", ret_disp, ret_sub, delta_color="off")
          m4.metric("S1 Signaling SR (%)", s1_disp, f"S1 Fail: {int(s_rec['S1 Fail']):,}", delta_color="off")
          m5.metric("Good CQI (%)", f"{s_rec['Good CQI (%)']:.1f}%", f"DL PRB: {s_rec['DL PRB (%)']:.1f}%", delta_color="off")
          m6.metric("Max Active User", f"{int(s_rec['Max Active User']):,}", f"Payload: {s_rec['Payload (GB)']:.1f} GB", delta_color="off")
          m7.metric("TA P90 / Far (>3.9km)", f"~{ta_stats['p90_km']:.1f} km" if ta_stats else "N/A", f"Far Share: {ta_stats['far_pct']:.1f}%" if ta_stats else "Data TA belum tersedia", delta_color="off")

          if has_engpar:
              eng_rec = rf_geo["rec"]
              h_ant_val, az_list, mt_list, et_list = rf_geo["h_ant"], rf_geo["az_list"], rf_geo["mt_list"], rf_geo["et_list"]
              vbw_val, hbw_val, lte_band_str = rf_geo["vbw"], rf_geo["hbw"], rf_geo["lte_band"]
              az_str, mt_str, et_str = str(eng_rec.get("Azimuth", "-")), str(eng_rec.get("M Tilt", "-")), str(eng_rec.get("E Tilt", "-"))
              m8.metric("Antena H / Azimuth", f"{h_ant_val:.0f}m | {az_str}°", f"M-Tilt:{mt_str}° | RET:{et_str}°", delta_color="off")
          else:
              eng_rec = None
              h_ant_val, az_list, mt_list, et_list, vbw_val, hbw_val, lte_band_str = 30.0, [0.0], [0.0], [0.0], 7.6, 118.0, "LTE 900"
              m8.metric("Engpar RF", "N/A", "Site belum ada di Engpar", delta_color="off")

          findings_html = []
          far_ta = ta_stats["far_pct"] if ta_stats else 0.0
          ext_ta = ta_stats["extreme_far_pct"] if ta_stats else 0.0
          nearest_nbr = rf_geo.get("nearest_nbr") if has_engpar else None
          overlapping_nbrs = rf_geo.get("overlapping_nbrs", []) if has_engpar else []

          if has_engpar and (rf_geo["phys_overshoot"] or far_ta >= 15.0 or ext_ta >= 5.0):
              ov_badge = "<span class='badge-crit'>TERDETEKSI OVERSHOOT</span>"
              nbr_cmp_txt = (
                  f"Jarak Main Lobe teoritis <b>{rf_geo['main_lobe_km']:.2f} km</b> melampaui neighbor terdekat <b>{html.escape(nearest_nbr['site_id'])} ({html.escape(nearest_nbr['site_name'])})</b> yang hanya berjarak <b>{nearest_nbr['dist_km']:.2f} km</b>. "
                  if nearest_nbr else f"Jarak Main Lobe teoritis mencapai <b>{rf_geo['main_lobe_km']:.2f} km</b>. "
              )
              ta_note = (
                  f"Meskipun sampel TA dominan berada di jarak dekat (TA P90 ~<b>{ta_stats['p90_km']:.1f} km</b>, Far >3.9km: <b>{far_ta:.1f}%</b>), "
                  if (ta_stats and far_ta < 15.0)
                  else f"Sebaran TA jarak jauh (>3.9 km) mencapai <b>{far_ta:.1f}%</b> (TA P90 ~<b>{ta_stats['p90_km'] if ta_stats else 0:.1f} km</b>), "
              )
              ov_desc = (
                  f"Antena tinggi <b>{h_ant_val:.0f}m</b> ({html.escape(lte_band_str)}) masih menggunakan <b>M-Tilt {mt_str}° & RET {et_str}°</b> "
                  f"(Min Total Tilt = <b>{rf_geo['min_tilt']:.1f}°</b>). {nbr_cmp_txt}{ta_note}kondisi tilt 0° menyebabkan sinyal <i>spillover</i> ke area surrounding site sehingga user di sekitar neighbor sesekali ter-capture dengan UL lemah dan memicu <b>RRC/Access setup drop</b>. "
                  f"<i>Prioritas Aksi: Eksekusi RET down-tilt 1°–3° (uji pada simulator G-Net Tilt di bawah).</i>"
              )
          else:
              ov_badge = "<span class='badge-ok'>NORMAL (TIDAK OVERSHOOT)</span>"
              ov_desc = f"Konfigurasi tilt antena (Total Tilt rata-rata <b>{rf_geo.get('avg_tilt', 0):.1f}°</b>, tinggi <b>{h_ant_val:.0f}m</b>) dan sebaran TA (Far >3.9 km: <b>{far_ta:.1f}%</b>) terkendali."
          findings_html.append(f"<li>{ov_badge} <b>Analisa Overshoot Coverage:</b> {ov_desc}</li>")

          if has_engpar and (overlapping_nbrs or (s_rec["Good CQI (%)"] < 75.0 and s_rec["DL PRB (%)"] < 50.0)):
              ol_badge = "<span class='badge-warn'>TERDETEKSI OVERLAPPING / SURROUNDING SPILLOVER</span>"
              dir_txt = (
                  f"Arah beam sektor (H-Beam <b>{hbw_val:.0f}°</b>) beririsan langsung dengan surrounding site dalam radius &lt;5 km: "
                  + ", ".join([f"<b>{html.escape(n['site_id'])}</b> ({n['dist_km']:.2f} km)" for n in overlapping_nbrs[:3]]) + ". "
              ) if overlapping_nbrs else ""
              ol_desc = f"{dir_txt}Good CQI tercatat <b>{s_rec['Good CQI (%)']:.1f}%</b> pada DL PRB <b>{s_rec['DL PRB (%)']:.1f}%</b>. <i>Rekomendasi: Sesuaikan RET down-tilt agar footprint sektor berhenti sebelum titik neighbor & evaluasi azimuth jika terjadi co-coverage.</i>"
          else:
              ol_badge = "<span class='badge-ok'>OVERLAPPING TERKENDALI</span>"
              nbr_txt = f"Neighbor terdekat: <b>{html.escape(nearest_nbr['site_id'])}</b> ({nearest_nbr['dist_km']:.2f} km). " if nearest_nbr else ""
              ol_desc = f"{nbr_txt}Isolasi beam antar sektor terjaga dengan Good CQI <b>{s_rec['Good CQI (%)']:.1f}%</b>."
          findings_html.append(f"<li>{ol_badge} <b>Analisa Overlapping & Surrounding Site:</b> {ol_desc}</li>")

          if an_category in ("All Categories", "Availability"):
              av_cls = "badge-ok" if s_rec["Availability (%)"] >= sla_threshold else ("badge-crit" if s_rec["Availability (%)"] == 0 else "badge-warn")
              power_info = f" | Power: <b>{html.escape(str(eng_rec['Tipe Power']))}</b>" if has_engpar and pd.notna(eng_rec.get("Tipe Power")) else ""
              findings_html.append(f"<li><span class='{av_cls}'>AVAILABILITY: {s_rec['Availability (%)']:.2f}%</span> <b>{html.escape(s_rec['Availability RCA'])}</b> | Transmisi: <b>{html.escape(str(s_rec['Satellite/MW Brand']))}</b>{power_info}. <i>Aksi: {html.escape(s_rec['Availability Action'])}</i></li>")

          if an_category in ("All Categories", "Accessibility"):
              if has_acc_val:
                  acc_cls = "badge-ok" if s_rec["Accessibility (%)"] >= sla_threshold else "badge-crit"
                  findings_html.append(f"<li><span class='{acc_cls}'>ACCESSIBILITY: {s_rec['Accessibility (%)']:.2f}%</span> Breakdown (Active Days): RRC SR=<b>{s_rec['RRC SR (%)']:.2f}%</b> ({int(s_rec['RRC Fail']):,} fail), E-RAB SR=<b>{s_rec['ERAB SR (%)']:.2f}%</b> ({int(s_rec['ERAB Fail']):,} fail), S1 SR=<b>{s_rec['S1 SR (%)']:.2f}%</b> ({int(s_rec['S1 Fail']):,} fail). Root Cause: <b>{html.escape(s_rec['Accessibility RCA'])}</b>. <i>Aksi: {html.escape(s_rec['Accessibility Action'])}</i></li>")
              else:
                  findings_html.append(f"<li><span class='badge-warn'>ACCESSIBILITY: N/A (EXCLUDED)</span> <b>{html.escape(s_rec['Accessibility RCA'])}</b>. <i>Aksi: {html.escape(s_rec['Accessibility Action'])}</i></li>")

          if an_category in ("All Categories", "Retainability"):
              if has_ret_val:
                  ret_cls = "badge-ok" if s_rec["Retainability (%)"] >= sla_threshold else "badge-crit"
                  findings_html.append(f"<li><span class='{ret_cls}'>RETAINABILITY: {s_rec['Retainability (%)']:.2f}%</span> eRAB Drop Rate (Active Days)=<b>{s_rec['eRAB Drop Rate (%)']:.2f}%</b> ({int(s_rec['ERAB Drop Count']):,} abnormal releases). Root Cause: <b>{html.escape(s_rec['Retainability RCA'])}</b>. <i>Aksi: {html.escape(s_rec['Retainability Action'])}</i></li>")
              else:
                  findings_html.append(f"<li><span class='badge-warn'>RETAINABILITY: N/A (EXCLUDED)</span> <b>{html.escape(s_rec['Retainability RCA'])}</b>. <i>Aksi: {html.escape(s_rec['Retainability Action'])}</i></li>")

          st.markdown(f"<div class='rca-exec-box'><b>🔬 Diagnosa Teknis Site {html.escape(sel_sid)} ({html.escape(str(s_rec['Site Name']))}):</b><ul>{''.join(findings_html)}</ul></div>", unsafe_allow_html=True)
          st.markdown("")

          ta_col, kpi_tr_col = st.columns([1.15, 1.15])
          with ta_col:
              with st.container(border=True):
                  st.markdown(f"<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>📶 Timing Advance (TA) Distribution — {sel_sid} ({an_start_date.strftime('%d %b')} – {an_end_date.strftime('%d %b %Y')})</div>", unsafe_allow_html=True)
                  if ta_stats:
                      ta_plot_df = ta_stats["df"]
                      ta_plot_df["Zone"] = ta_plot_df["Index"].apply(lambda i: "Near (0–1.4km)" if i <= 3 else ("Mid (1.4–3.9km)" if i <= 5 else "Far / Overshoot (>3.9km)"))
                      fig_ta = px.bar(ta_plot_df, x="Bucket", y="Share (%)", text="Share (%)", color="Zone", color_discrete_map={"Near (0–1.4km)": "#59A14F", "Mid (1.4–3.9km)": "#4E79A7", "Far / Overshoot (>3.9km)": "#E15759"}, hover_data={"Samples": ":,", "Mid_Km": ":.2f"})
                      fig_ta.update_traces(texttemplate="%{text:.1f}%", textposition="outside", textfont_size=8.5)
                      fig_ta.update_layout(height=285, margin=dict(l=8, r=8, t=24, b=8), xaxis=dict(title="", tickangle=-40, tickfont=dict(size=8.5)), yaxis=dict(title="UE Share (%)", tickfont=dict(size=9), range=[0, max(float(ta_plot_df["Share (%)"].max()) * 1.18, 10)]), legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)), plot_bgcolor="white")
                      st.plotly_chart(fig_ta, use_container_width=True)
                      st.caption(f"Near (Idx 0–3): **{ta_stats['near_pct']:.1f}%** | Mid (Idx 4–5): **{ta_stats['mid_pct']:.1f}%** | Far/Overshoot (Idx 6–11): **{ta_stats['far_pct']:.1f}%** | Total Samples: **{ta_stats['total_samples']:,}**")
                  else:
                      st.info(f"Data Timing Advance (TA) untuk site **{sel_sid}** pada rentang tanggal **{an_start_date} – {an_end_date}** belum ditemukan di folder `Data_TA/`.")

          with kpi_tr_col:
              with st.container(border=True):
                  st.markdown(f"<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>📈 Daily Trend Availability, Accessibility & Retainability — {sel_sid}</div>", unsafe_allow_html=True)
                  av_s = s_daily_df["Availability (%)"].fillna(0.0)
                  ac_s = s_daily_df["Accessibility (%)"].fillna(0.0)
                  rt_s = s_daily_df["Retainability (%)"].fillna(0.0)
                  fig_s_tr = go.Figure()
                  if an_category in ("All Categories", "Availability"):
                      fig_s_tr.add_trace(go.Scatter(x=s_daily_df["Date_Parsed"], y=av_s, mode="lines+markers", name="Availability (%)", line=dict(color="#1B3281", width=2), marker=dict(size=4)))
                  if an_category in ("All Categories", "Accessibility"):
                      fig_s_tr.add_trace(go.Scatter(x=s_daily_df["Date_Parsed"], y=ac_s, mode="lines+markers", name="Accessibility (%)", line=dict(color="#F28E2B", width=2), marker=dict(size=4)))
                  if an_category in ("All Categories", "Retainability"):
                      fig_s_tr.add_trace(go.Scatter(x=s_daily_df["Date_Parsed"], y=rt_s, mode="lines+markers", name="Retainability (%)", line=dict(color="#59A14F", width=2), marker=dict(size=4)))
                  fig_s_tr.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.2)
                  min_y_s = float(min(av_s.min(), ac_s.min(), rt_s.min())) if not s_daily_df.empty else 0.0
                  fig_s_tr.update_layout(height=285, margin=dict(l=8, r=8, t=24, b=8), xaxis=dict(title="", tickfont=dict(size=8.5)), yaxis=dict(title="%", tickfont=dict(size=9), range=[max(0, min(85, min_y_s - 2)), 100.5]), legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)), plot_bgcolor="white")
                  st.plotly_chart(fig_s_tr, use_container_width=True)
                  rrc_txt = f"{s_rec['RRC SR (%)']:.2f}%" if pd.notna(s_rec["RRC SR (%)"]) else "N/A"
                  erab_txt = f"{s_rec['ERAB SR (%)']:.2f}%" if pd.notna(s_rec["ERAB SR (%)"]) else "N/A"
                  s1_txt = f"{s_rec['S1 SR (%)']:.2f}%" if pd.notna(s_rec["S1 SR (%)"]) else "N/A"
                  drop_txt = f"{s_rec['eRAB Drop Rate (%)']:.2f}%" if pd.notna(s_rec["eRAB Drop Rate (%)"]) else "N/A"
                  st.caption(
                      f"RRC SR: **{rrc_txt}** | "
                      f"E-RAB SR: **{erab_txt}** | "
                      f"S1 SR: **{s1_txt}** | "
                      f"eRAB Drop Rate: **{drop_txt}**"
                  )

          # G-NET TILT COVERAGE & VERTICAL PROFILE SIMULATOR
          st.markdown("### 📡 Coverage Footprint & Vertical Tilt Profile (G-Net Tilt View)")
          if has_engpar:
              with st.container(border=True):
                  sim1, sim2, sim3, sim4 = st.columns([1.1, 1.0, 1.0, 1.3])
                  sector_choices = [f"Sector {i+1} (Az: {az_list[i]:.0f}°)" for i in range(len(az_list))]
                  with sim1:
                      sel_sec_idx = st.selectbox("🧭 Pilih Sektor (Vertical Profile):", range(len(az_list)), format_func=lambda i: sector_choices[i], key=f"gnet_sec_{sel_sid}")
                  cur_m_tilt = mt_list[sel_sec_idx] if sel_sec_idx < len(mt_list) else mt_list[0]
                  cur_e_tilt = et_list[sel_sec_idx] if sel_sec_idx < len(et_list) else et_list[0]
                  with sim2:
                      sim_m_tilt = st.slider("🔧 Mechanical Tilt (°):", 0.0, 15.0, float(min(max(cur_m_tilt, 0.0), 15.0)), 0.5, key=f"gnet_mt_{sel_sid}_{sel_sec_idx}")
                  with sim3:
                      sim_e_tilt = st.slider("⚡ Electrical Tilt / RET (°):", 0.0, 15.0, float(min(max(cur_e_tilt, 0.0), 15.0)), 0.5, key=f"gnet_et_{sel_sid}_{sel_sec_idx}")

                  tot_sim_tilt = sim_m_tilt + sim_e_tilt
                  upper_3db_ang = tot_sim_tilt - (vbw_val / 2.0)
                  lower_3db_ang = tot_sim_tilt + (vbw_val / 2.0)
                  main_dist_m = h_ant_val / math.tan(math.radians(max(tot_sim_tilt, 0.2)))
                  lower_dist_m = h_ant_val / math.tan(math.radians(max(lower_3db_ang, 0.5)))
                  if upper_3db_ang > 0.25:
                      upper_dist_m = min(h_ant_val / math.tan(math.radians(upper_3db_ang)), 10000.0)
                      upper_label_txt = f"{upper_dist_m:,.0f} m ({upper_dist_m/1000:.2f} km)"
                  else:
                      upper_dist_m, upper_label_txt = 10000.0, "Horizon / Overshoot (>10 km)"

                  with sim4:
                      st.markdown(
                          f"<div style='font-size:0.78rem;line-height:1.4;padding-top:4px;'>"
                          f"<b>Total Tilt:</b> {tot_sim_tilt:.1f}° (M:{sim_m_tilt:.1f}° + RET:{sim_e_tilt:.1f}°) | <b>V-Beam:</b> {vbw_val:.1f}°<br>"
                          f"<b>Upper 3dB:</b> {upper_label_txt}<br>"
                          f"<b>Main Lobe:</b> {main_dist_m:,.0f} m ({main_dist_m/1000:.2f} km) | <b>Lower 3dB:</b> {lower_dist_m:,.0f} m</div>",
                          unsafe_allow_html=True,
                      )

              g_left, g_right = st.columns([1.15, 1.15])
              with g_left:
                  with st.container(border=True):
                      st.markdown(f"<div style='font-size:0.83rem;font-weight:700;margin-bottom:2px;'>📐 G-Net Tilt Vertical Beam Profile — Sector {sel_sec_idx+1} (Az {az_list[sel_sec_idx]:.0f}°)</div>", unsafe_allow_html=True)
                      nbr_m = (nearest_nbr["dist_km"] * 1000.0) if nearest_nbr else 1500.0
                      ta_p90_m = (ta_stats["p90_km"] * 1000.0) if ta_stats else 800.0
                      max_x_m = min(max(main_dist_m * 1.15, nbr_m * 1.4, ta_p90_m * 1.4, 1500.0), 10000.0)

                      fig_gnet = go.Figure()
                      fig_gnet.add_trace(go.Scatter(x=[0, 0], y=[0, h_ant_val], mode="lines+markers", name=f"Tower ({h_ant_val:.0f}m)", line=dict(color="#0F172A", width=4), marker=dict(size=7, color="#F37021")))
                      fig_gnet.add_trace(go.Scatter(x=[0, lower_dist_m, upper_dist_m, 0], y=[h_ant_val, 0, 0 if upper_3db_ang > 0.25 else max(0, h_ant_val - upper_dist_m * math.tan(math.radians(upper_3db_ang))), h_ant_val], fill="toself", fillcolor="rgba(243, 112, 33, 0.16)", line=dict(color="rgba(243, 112, 33, 0)"), name="3dB Vertical Beamwidth"))
                      y_up_end = 0.0 if upper_3db_ang > 0.25 else max(0.0, h_ant_val - max_x_m * math.tan(math.radians(upper_3db_ang)))
                      fig_gnet.add_trace(go.Scatter(x=[0, upper_dist_m if upper_3db_ang > 0.25 else max_x_m], y=[h_ant_val, y_up_end], mode="lines", name=f"Upper 3dB ({upper_3db_ang:.1f}°)", line=dict(color="#E15759", width=1.6, dash="dash")))
                      fig_gnet.add_trace(go.Scatter(x=[0, main_dist_m], y=[h_ant_val, 0], mode="lines+markers", name=f"Main Lobe ({tot_sim_tilt:.1f}° → {main_dist_m:.0f}m)", line=dict(color="#1B3281", width=2.4), marker=dict(size=6, color="#1B3281")))
                      fig_gnet.add_trace(go.Scatter(x=[0, lower_dist_m], y=[h_ant_val, 0], mode="lines", name=f"Lower 3dB ({lower_3db_ang:.1f}° → {lower_dist_m:.0f}m)", line=dict(color="#59A14F", width=1.6, dash="dot")))
                      if ta_stats:
                          fig_gnet.add_vline(x=min(ta_p90_m, max_x_m), line_dash="dashdot", line_color="#7C3AED", line_width=1.4, annotation_text=f"TA P90 (~{ta_stats['p90_km']:.1f}km)", annotation_position="top left", annotation_font=dict(size=9, color="#7C3AED"))
                      if nearest_nbr and nbr_m <= max_x_m:
                          fig_gnet.add_vline(x=nbr_m, line_dash="dash", line_color="#D97706", line_width=1.5, annotation_text=f"Neighbor {nearest_nbr['site_id']} ({nearest_nbr['dist_km']:.2f}km)", annotation_position="bottom right", annotation_font=dict(size=9, color="#B45309"))
                      fig_gnet.update_layout(height=320, margin=dict(l=10, r=10, t=24, b=10), xaxis=dict(title="Jarak Horizontal dari Tower (Meter)", range=[-max_x_m * 0.03, max_x_m], gridcolor="#F1F5F9"), yaxis=dict(title="Tinggi Antena (m)", range=[-2, h_ant_val * 1.25], gridcolor="#F1F5F9"), legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=8)), plot_bgcolor="white")
                      st.plotly_chart(fig_gnet, use_container_width=True)

              with g_right:
                  with st.container(border=True):
                      st.markdown(f"<div style='font-size:0.83rem;font-weight:700;margin-bottom:2px;'>🗺️ Top-View RF Sector Footprint & Neighbor Overlap ({sel_sid})</div>", unsafe_allow_html=True)
                      if pd.notna(eng_rec.get("Lat_Final")) and pd.notna(eng_rec.get("Long_Final")):
                          c_lat, c_lon = float(eng_rec["Lat_Final"]), float(eng_rec["Long_Final"])
                          sector_colors = ["#F37021", "#1B3281", "#59A14F", "#E15759"]
                          fig_cov = go.Figure()

                          nbr_rows = [
                              (r["Site ID"], r["Site Name"], float(r["Lat_Final"]), float(r["Long_Final"]), haversine_km(c_lat, c_lon, float(r["Lat_Final"]), float(r["Long_Final"])))
                              for _, r in engpar_df[(engpar_df["Site ID"] != sel_sid) & engpar_df["Lat_Final"].notna() & engpar_df["Long_Final"].notna()].iterrows()
                          ]
                          near_nbrs = [n for n in nbr_rows if n[4] <= 25.0]
                          if near_nbrs:
                              fig_cov.add_trace(go.Scattermap(
                                  lat=[n[2] for n in near_nbrs], lon=[n[3] for n in near_nbrs],
                                  mode="markers+text", marker=dict(size=9, color="#64748B"),
                                  text=[n[0] for n in near_nbrs], textposition="top center", textfont=dict(size=8.5, color="#334155"),
                                  name="Neighbor Sites (<=25km)",
                                  hovertext=[f"{n[0]} - {n[1]} ({n[4]:.2f} km)" for n in near_nbrs],
                              ))

                          for idx_s, az_deg in enumerate(az_list):
                              mt_s = sim_m_tilt if idx_s == sel_sec_idx else (mt_list[idx_s] if idx_s < len(mt_list) else mt_list[0])
                              et_s = sim_e_tilt if idx_s == sel_sec_idx else (et_list[idx_s] if idx_s < len(et_list) else et_list[0])
                              tot_t_s = max(mt_s + et_s, 0.5)
                              cov_rad_km = min(max((h_ant_val / math.tan(math.radians(tot_t_s))) / 1000.0 * 1.6, 0.6), 12.0)
                              w_lats, w_lons = build_sector_wedge_coords(c_lat, c_lon, az_deg, hbw_val, cov_rad_km)
                              fig_cov.add_trace(go.Scattermap(
                                  lat=w_lats, lon=w_lons, mode="lines", fill="toself",
                                  fillcolor="rgba(243, 112, 33, 0.24)" if idx_s == 0 else "rgba(27, 50, 129, 0.22)",
                                  line=dict(color=sector_colors[idx_s % 4], width=2),
                                  name=f"Sec {idx_s+1}: Az {az_deg:.0f}° (Tilt {tot_t_s:.1f}°, ~{cov_rad_km:.2f}km)",
                              ))

                          fig_cov.add_trace(go.Scattermap(lat=[c_lat], lon=[c_lon], mode="markers+text", marker=dict(size=12, color="#E15759"), text=[f"{sel_sid} ({s_rec['Site Name']})"], textposition="bottom center", textfont=dict(size=9.5, color="#0F172A"), name=f"Target Site ({sel_sid})"))
                          fig_cov.update_layout(height=320, margin=dict(l=0, r=0, t=0, b=0), map=dict(style="carto-positron", center=dict(lat=c_lat, lon=c_lon), zoom=12.2), legend=dict(orientation="h", yanchor="bottom", y=0.01, x=0.01, bgcolor="rgba(255,255,255,0.92)", bordercolor="#CBD5E1", borderwidth=1, font=dict(size=8)))
                          st.plotly_chart(fig_cov, use_container_width=True)
                      else:
                          st.info("Koordinat Lat/Long untuk site ini belum terisi di file Engpar.")
          else:
              st.info("File Engineering Parameter (`Engpar alita Cell.xlsx`) belum terbaca. Pastikan file Excel Engpar sudah di-upload ke repository GitHub.")

      # MODE B: ALL SITES NETWORK-WIDE ROOT CAUSE OVERVIEW
      else:
          net_avail = (an_df["Availability Num"].sum() / max(an_df["Availability Denum"].sum(), 1)) * 100
          an_acc_active = an_df[get_valid_acc_mask(an_df)]
          net_rrc = (an_acc_active["RRC Setup SR Num"].sum() / max(an_acc_active["RRC Setup SR Denum"].sum(), 1)) * 100
          net_erab = (an_acc_active["ERAB Setup SR Num"].sum() / max(an_acc_active["ERAB Setup SR Denum"].sum(), 1)) * 100
          net_s1 = (an_acc_active["S1 Signaling SR Num"].sum() / max(an_acc_active["S1 Signaling SR Denum"].sum(), 1)) * 100
          net_acc = (net_rrc / 100.0) * (net_erab / 100.0) * (net_s1 / 100.0) * 100.0

          an_ret_active = an_df[get_valid_ret_mask(an_df)]
          net_ret = (an_ret_active["Retainability Num"].sum() / max(an_ret_active["Retainability Denum"].sum(), 1)) * 100
          net_erab_drop = max(0.0, 100.0 - net_ret)

          tot_rrc_fail, tot_erab_fail, tot_s1_fail, tot_erab_drop_cnt = int(rca_sites["RRC Fail"].sum()), int(rca_sites["ERAB Fail"].sum()), int(rca_sites["S1 Fail"].sum()), int(rca_sites["ERAB Drop Count"].sum())

          acc_bad_df = rca_sites[(rca_sites["Availability (%)"] > 0) & rca_sites["Accessibility (%)"].notna() & (rca_sites["Accessibility (%)"] > 0) & (rca_sites["Accessibility (%)"] < sla_threshold)].sort_values("Accessibility (%)", ascending=True)
          ret_bad_df = rca_sites[(rca_sites["Availability (%)"] > 0) & rca_sites["Retainability (%)"].notna() & (rca_sites["Retainability (%)"] > 0) & (rca_sites["Retainability (%)"] < sla_threshold)].sort_values("Retainability (%)", ascending=True)
          av_bad_df = rca_sites[rca_sites["Availability (%)"] < sla_threshold].sort_values("Availability (%)", ascending=True)

          st.markdown(render_collab_banner("AUTOMATED KPI DIAGNOSTIC & ROOT CAUSE ANALYSIS", f"Periode Analisa: <b>{html.escape(an_period_lbl)}</b> &nbsp;|&nbsp; Kategori: <b>{html.escape(an_category)}</b> &nbsp;|&nbsp; Total Site: <b>{len(rca_sites)} Site</b> &nbsp;|&nbsp; Baseline SLA: <b>{sla_threshold:.1f}%</b>"), unsafe_allow_html=True)

          fail_dict = {"RRC Setup": tot_rrc_fail, "E-RAB Setup": tot_erab_fail, "S1 Signaling": tot_s1_fail}
          top_acc_fail_stage = max(fail_dict, key=fail_dict.get)
          top_acc_reason = acc_bad_df["Accessibility RCA"].value_counts().index[0] if not acc_bad_df.empty else "Seluruh site aktif memenuhi target SLA Accessibility"
          top_ret_reason = ret_bad_df["Retainability RCA"].value_counts().index[0] if not ret_bad_df.empty else "Seluruh site aktif memenuhi target SLA Retainability"
          top_av_reason = av_bad_df["Availability RCA"].value_counts().index[0] if not av_bad_df.empty else "Seluruh site memenuhi target SLA Availability"

          st.markdown(
              f"""<div class="rca-exec-box"><b>🤖 Executive Automated Diagnosis — {html.escape(an_period_lbl)}</b> (Exclude baris/hari Availability 0/kosong untuk Accessibility & Retainability; pilih <b>Filter Site Level</b> di atas untuk bedah Overshoot, Overlapping, TA & G-Net Tilt per site):
              <ul>
                  <li><b>Availability ({net_avail:.2f}% | {len(av_bad_df)} site &lt; {sla_threshold:.0f}%):</b> Terdiri dari <b>{int((rca_sites['Availability (%)'] == 0).sum())} site full down</b> dan <b>{int(((rca_sites['Availability (%)'] > 0) & (rca_sites['Availability (%)'] < sla_threshold)).sum())} site intermittent flap</b>. Pola dominan: <b>{html.escape(top_av_reason)}</b>.</li>
                  <li><b>Accessibility ({net_acc:.2f}% | {len(acc_bad_df)} site &lt; {sla_threshold:.0f}%):</b> Kontributor kegagalan terbesar berasal dari fase <b>{top_acc_fail_stage}</b> ({fail_dict[top_acc_fail_stage]:,} failed attempts; RRC SR={net_rrc:.2f}%, E-RAB SR={net_erab:.2f}%, S1 SR={net_s1:.2f}%). Dominasi root cause site bermasalah: <b>{html.escape(top_acc_reason)}</b>.</li>
                  <li><b>Retainability ({net_ret:.2f}% | eRAB Drop Rate {net_erab_drop:.2f}% | {len(ret_bad_df)} site &lt; {sla_threshold:.0f}%):</b> Tercatat <b>{tot_erab_drop_cnt:,} abnormal session releases</b>. Dominasi root cause session drop: <b>{html.escape(top_ret_reason)}</b>.</li>
              </ul></div>""",
              unsafe_allow_html=True,
          )
          st.markdown("")

          if an_category in ("All Categories", "Availability"):
              st.markdown("### 1️⃣ Deep Analisa Availability (Full Sitedown vs Intermittent Flap & Transmisi)")
              v_c1, v_c2 = st.columns([1.05, 1.25])
              with v_c1:
                  with st.container(border=True):
                      st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🛰️ Availability per Jenis Transmisi / Satelit</div>", unsafe_allow_html=True)
                      tx_df = an_df.groupby("Satellite/MW Brand", as_index=False, observed=True).agg(Total_Site=("Site ID", "nunique"), Num=("Availability Num", "sum"), Den=("Availability Denum", "sum"))
                      tx_df["Satellite/MW Brand"] = tx_df["Satellite/MW Brand"].astype(str)
                      tx_df["Availability (%)"] = (tx_df["Num"] / tx_df["Den"].replace(0, nan_val) * 100).round(2)
                      tx_df = tx_df.sort_values("Availability (%)", ascending=True)
                      fig_tx = px.bar(tx_df, x="Availability (%)", y="Satellite/MW Brand", orientation="h", text="Availability (%)", color_discrete_sequence=["#4E79A7"], hover_data={"Total_Site": True})
                      fig_tx.update_traces(texttemplate=" %{text:.2f}%", textposition="outside", cliponaxis=False)
                      fig_tx.add_vline(x=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
                      fig_tx.update_layout(height=250, margin=dict(l=5, r=48, t=20, b=10), xaxis=dict(range=[max(70.0, (float(tx_df["Availability (%)"].min()) if not tx_df.empty else 85.0) - 3.0), 100.5], title=""), yaxis=dict(title=""), plot_bgcolor="white")
                      st.plotly_chart(fig_tx, use_container_width=True)

              with v_c2:
                  with st.container(border=True):
                      st.markdown("<div style='font-size:0.83rem;font-weight:700;'>📉 Klasifikasi Pola Outage Site (< SLA)</div>", unsafe_allow_html=True)
                      if av_bad_df.empty:
                          st.success(f"Seluruh site memenuhi target SLA Availability >= {sla_threshold:.0f}%.")
                      else:
                          av_cat = pd.DataFrame({
                              "Kategori Outage": ["Full Sitedown (0% Sepanjang Periode)", "Partial Outage (Ada Hari Full Down + Flap)", "Intermittent Flap (< 95% Tanpa Full Down)"],
                              "Jumlah Site": [int((av_bad_df["Availability (%)"] == 0).sum()), int(((av_bad_df["Availability (%)"] > 0) & (av_bad_df["Down_Days"] > 0)).sum()), int(((av_bad_df["Availability (%)"] > 0) & (av_bad_df["Down_Days"] == 0)).sum())],
                          })
                          fig_av_cat = px.bar(av_cat, x="Kategori Outage", y="Jumlah Site", text="Jumlah Site", color="Kategori Outage", color_discrete_sequence=["#E15759", "#F28E2B", "#4E79A7"])
                          fig_av_cat.update_traces(textposition="outside")
                          fig_av_cat.update_layout(height=250, margin=dict(l=10, r=10, t=20, b=10), showlegend=False, xaxis_title="", yaxis_title="Site", plot_bgcolor="white")
                          st.plotly_chart(fig_av_cat, use_container_width=True)

              if not av_bad_df.empty:
                  st.markdown(f"**📋 Daftar Site Availability < {sla_threshold:.0f}% & Klasifikasi Outage ({len(av_bad_df)} Site):**")
                  st.dataframe(av_bad_df[["Prov", "Kab/Kota", "Site ID", "Site Name", "Status", "Satellite/MW Brand", "Total_Days", "Down_Days", "Flap_Days", "Availability (%)", "Availability RCA", "Availability Action"]], use_container_width=True, hide_index=True)

          if an_category in ("All Categories", "Accessibility"):
              st.markdown("### 2️⃣ Deep Analisa Accessibility (RRC Setup vs E-RAB Setup vs S1 Signaling)")
              a_c1, a_c2, a_c3 = st.columns([1.05, 1.15, 1.15])
              with a_c1:
                  with st.container(border=True):
                      st.markdown("<div style='font-size:0.83rem;font-weight:700;'>📊 Kontribusi Failed Attempts per Fase</div>", unsafe_allow_html=True)
                      acc_stage_df = pd.DataFrame({"Fase": ["RRC Setup", "E-RAB Setup", "S1 Signaling"], "Success Rate (%)": [round(net_rrc, 2), round(net_erab, 2), round(net_s1, 2)], "Failed Attempts": [tot_rrc_fail, tot_erab_fail, tot_s1_fail]})
                      fig_acc_fail = px.bar(acc_stage_df, x="Fase", y="Failed Attempts", text="Failed Attempts", color="Fase", color_discrete_sequence=["#4E79A7", "#F28E2B", "#E15759"], hover_data={"Success Rate (%)": ":.2f"})
                      fig_acc_fail.update_traces(texttemplate="%{text:,}", textposition="outside")
                      fig_acc_fail.update_layout(height=265, margin=dict(l=10, r=10, t=22, b=10), showlegend=False, xaxis_title="", yaxis_title="Jumlah Gagal (Attempts)", plot_bgcolor="white")
                      st.plotly_chart(fig_acc_fail, use_container_width=True)

              with a_c2:
                  with st.container(border=True):
                      st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🧭 Distribusi Root Cause Accessibility (< SLA)</div>", unsafe_allow_html=True)
                      if acc_bad_df.empty:
                          st.success(f"Tidak ada site aktif dengan Accessibility < {sla_threshold:.0f}% pada periode ini.")
                      else:
                          acc_rca_cnt = acc_bad_df["Accessibility RCA"].value_counts().reset_index()
                          acc_rca_cnt.columns = ["Root Cause", "Jumlah Site"]
                          fig_acc_rca = px.bar(acc_rca_cnt.sort_values("Jumlah Site", ascending=True), x="Jumlah Site", y="Root Cause", orientation="h", text="Jumlah Site", color_discrete_sequence=["#1B3281"])
                          fig_acc_rca.update_traces(textposition="outside", cliponaxis=False)
                          fig_acc_rca.update_layout(height=265, margin=dict(l=5, r=30, t=22, b=10), xaxis_title="Site", yaxis_title="", plot_bgcolor="white")
                          st.plotly_chart(fig_acc_rca, use_container_width=True)

              with a_c3:
                  with st.container(border=True):
                      st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🔬 Korelasi Accessibility vs RF Quality (Good CQI) & Load</div>", unsafe_allow_html=True)
                      scat_acc = rca_sites[(rca_sites["Availability (%)"] > 0) & rca_sites["Accessibility (%)"].notna() & (rca_sites["Accessibility (%)"] > 0)].dropna(subset=["Good CQI (%)"])
                      if not scat_acc.empty:
                          fig_scat_acc = px.scatter(scat_acc, x="Good CQI (%)", y="Accessibility (%)", size="DL PRB (%)", color="Prov", hover_name="Site ID", hover_data=["Site Name", "RRC SR (%)", "ERAB SR (%)", "S1 SR (%)", "DL PRB (%)"])
                          fig_scat_acc.add_hline(y=sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
                          fig_scat_acc.add_vline(x=75.0, line_dash="dot", line_color="#64748B", line_width=1.0)
                          fig_scat_acc.update_layout(height=265, margin=dict(l=10, r=10, t=22, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)), plot_bgcolor="white")
                          st.plotly_chart(fig_scat_acc, use_container_width=True)

              if not acc_bad_df.empty:
                  st.markdown(f"**📋 Daftar Site Accessibility < {sla_threshold:.0f}% & Diagnosa Otomatis ({len(acc_bad_df)} Site):**")
                  st.dataframe(acc_bad_df[["Prov", "Site ID", "Site Name", "Satellite/MW Brand", "Accessibility (%)", "RRC SR (%)", "ERAB SR (%)", "S1 SR (%)", "DL PRB (%)", "Good CQI (%)", "Availability (%)", "Accessibility RCA", "Accessibility Action"]], use_container_width=True, hide_index=True)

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
                          fig_ret_rca = px.bar(ret_rca_cnt.sort_values("Jumlah Site", ascending=True), x="Jumlah Site", y="Root Cause", orientation="h", text="Jumlah Site", color_discrete_sequence=["#E15759"])
                          fig_ret_rca.update_traces(textposition="outside", cliponaxis=False)
                          fig_ret_rca.update_layout(height=255, margin=dict(l=5, r=30, t=20, b=10), xaxis_title="Site", yaxis_title="", plot_bgcolor="white")
                          st.plotly_chart(fig_ret_rca, use_container_width=True)

              with r_c2:
                  with st.container(border=True):
                      st.markdown("<div style='font-size:0.83rem;font-weight:700;'>🔬 Korelasi eRAB Drop Rate (%) vs Radio Quality & Availability</div>", unsafe_allow_html=True)
                      scat_ret = rca_sites[(rca_sites["Availability (%)"] > 0) & rca_sites["Retainability (%)"].notna() & (rca_sites["Retainability (%)"] > 0)].dropna(subset=["eRAB Drop Rate (%)", "Good CQI (%)"])
                      if not scat_ret.empty:
                          fig_scat_ret = px.scatter(scat_ret, x="Good CQI (%)", y="eRAB Drop Rate (%)", size="ERAB Drop Count", color="Prov", hover_name="Site ID", hover_data=["Site Name", "Retainability (%)", "Availability (%)", "UL PRB (%)", "DL PRB (%)"])
                          fig_scat_ret.add_hline(y=100.0 - sla_threshold, line_dash="dash", line_color="#E15759", line_width=1.1)
                          fig_scat_ret.update_layout(height=255, margin=dict(l=10, r=10, t=20, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title="", font=dict(size=8.5)), plot_bgcolor="white")
                          st.plotly_chart(fig_scat_ret, use_container_width=True)

              if not ret_bad_df.empty:
                  st.markdown(f"**📋 Daftar Site Retainability < {sla_threshold:.0f}% & Diagnosa Otomatis ({len(ret_bad_df)} Site):**")
                  st.dataframe(ret_bad_df[["Prov", "Site ID", "Site Name", "Satellite/MW Brand", "Retainability (%)", "eRAB Drop Rate (%)", "ERAB Drop Count", "Availability (%)", "S1 SR (%)", "Good CQI (%)", "UL PRB (%)", "Retainability RCA", "Retainability Action"]], use_container_width=True, hide_index=True)

      st.markdown('<div id="rca-capture-end"></div>', unsafe_allow_html=True)
      st.divider()
      st.download_button(
          f"📥 Download Full Automated RCA Report ({len(rca_sites)} Site — {an_period_lbl})",
          data=rca_sites.to_csv(index=False).encode("utf-8"),
          file_name=f"Full_KPI_RCA_Report_{an_tag}.csv",
          mime="text/csv",
          key="dl_full_rca_report",
      )
      del rca_sites
      gc.collect()

# =========================================================
# TAB 5: REGIONAL VISIT EOS (PLAN VS ACTUAL & POST-VISIT IMPACT)
# =========================================================
with tab_visit:
    visit_file_path = discover_visit_file()
    visit_mtime = round(os.path.getmtime(visit_file_path), 1) if visit_file_path else 0.0
    visit_df = load_and_enrich_visit_data(
        visit_file_path, visit_mtime, _get_folder_signature(kpi_files), CACHE_VERSION
    )

    if visit_df.empty:
        st.warning(
            "File **`Data_Visit/Master_Regional_Visit.xlsx`** belum ditemukan atau sheet `EOS_Master_Log` masih kosong. "
            "Pastikan file sudah di-push ke folder `Data_Visit/` di repository GitHub."
        )
    else:
        with st.container(border=True):
            vf1, vf2, vf3, vf4, vf5 = st.columns([1.25, 1.05, 1.05, 1.05, 0.72])
            prov_opts = ["ALL"] + sorted([p for p in visit_df["Provinsi"].dropna().unique() if p not in ("", "UNKNOWN")])
            prob_opts = ["ALL"] + [p for p in ["POWER", "VSAT", "BTS", "OTHER"] if p in visit_df["Problem_Category"].unique()]
            all_months = sorted(
                set(visit_df["Actual_Month"].unique()).union(set(visit_df["Plan_Month"].unique())) - {""},
                reverse=True,
            )
            month_opts = ["ALL"] + all_months
            all_weeks = sorted(
                [w for w in visit_df["Report_Week"].dropna().unique() if w not in ("", "nan", "None")],
                key=lambda x: int("".join(ch for ch in str(x) if ch.isdigit()) or 0),
                reverse=True,
            )
            week_opts = ["ALL"] + all_weeks

            with vf1:
                sel_v_prov = st.selectbox("🗺️ Filter Provinsi:", prov_opts, index=0, key="vis_prov_sel")
            with vf2:
                sel_v_prob = st.selectbox("⚙️ Problem Category:", prob_opts, index=0, key="vis_prob_sel")
            with vf3:
                sel_v_month = st.selectbox("📅 Bulan Visit (YYYY-MM):", month_opts, index=0, key="vis_month_sel")
            with vf4:
                sel_v_week = st.selectbox("🗓️ Report Week:", week_opts, index=0, key="vis_week_sel")
            with vf5:
                v_tag = f"{sel_v_prov}_{sel_v_prob}_{sel_v_month}_{sel_v_week}"
                render_capture_button("Regional_Visit_EOS_Report", v_tag, "visit-capture-start", "visit-capture-end")

        v_base = visit_df.copy()
        if sel_v_prov != "ALL":
            v_base = v_base[v_base["Provinsi"] == sel_v_prov]
        if sel_v_prob != "ALL":
            v_base = v_base[v_base["Problem_Category"] == sel_v_prob]
        if sel_v_week != "ALL":
            v_base = v_base[v_base["Report_Week"] == sel_v_week]

        if sel_v_month != "ALL":
            v_need_df = v_base[
                (v_base["Plan_Month"] == sel_v_month)
                | ((v_base["Plan_Month"] == "") & (v_base["Week_Month"] == sel_v_month))
            ]
            v_act_df = v_base[v_base["Is_Unique_Visit"] & (v_base["Actual_Month"] == sel_v_month)]
        else:
            v_need_df = v_base
            v_act_df = v_base[v_base["Is_Unique_Visit"]]

        v_need_only = v_need_df[v_need_df["Is_Need_Visit"]]
        v_auto_rec_df = v_need_only[v_need_only["Is_Auto_Recovery"]]
        v_true_ny_visit_df = v_need_only[v_need_only["Is_True_NY_Visit"]]

        tot_need = int(len(v_need_only))
        tot_plan = tot_need
        tot_actual = int(len(v_act_df))
        tot_auto_rec = int(len(v_auto_rec_df))
        tot_true_ny_visit = int(len(v_true_ny_visit_df))
        gap_need_act = tot_need - tot_actual
        pct_realisasi = (tot_actual / tot_need * 100.0) if tot_need > 0 else 0.0

        onsite_delta_color = "normal" if pct_realisasi >= 75.0 else "inverse"

        ref_month = sel_v_month if sel_v_month != "ALL" else (all_months[0] if all_months else "")
        v_act_monthly_df = v_base[v_base["Is_Unique_Visit"] & (v_base["Actual_Month"] == ref_month)] if ref_month else v_act_df.iloc[0:0]
        act_monthly_cnt = int(len(v_act_monthly_df))

        ref_week = sel_v_week if sel_v_week != "ALL" else (all_weeks[0] if all_weeks else "")
        v_act_weekly_df = v_base[v_base["Is_Unique_Visit"] & (v_base["Report_Week"] == ref_week)] if ref_week else v_act_df.iloc[0:0]
        act_weekly_cnt = int(len(v_act_weekly_df))

        v_res_df = v_act_df[v_act_df["Auto_3D_Status"] == "Resolved"]
        v_ny_res_df = v_act_df[v_act_df["Auto_3D_Status"] == "NY Resolved"]
        v_mon_df = v_act_df[v_act_df["Auto_3D_Status"] == "Monitoring"]

        cnt_resolve = int(len(v_res_df))
        cnt_ny_resolve = int(len(v_ny_res_df))
        cnt_monitoring = int(len(v_mon_df))

        st.markdown('<div id="visit-capture-start"></div>', unsafe_allow_html=True)

        w_min_lbl = all_weeks[-1] if all_weeks else "W17"
        w_max_lbl = all_weeks[0] if all_weeks else "W48"
        st.markdown(
            render_collab_banner(
                "REGIONAL VISIT EOS & POST-VISIT AVAILABILITY TRACKER",
                f"Periode Log: <b>{html.escape(w_min_lbl)} – {html.escape(w_max_lbl)}</b> &nbsp;|&nbsp; "
                f"Provinsi: <b>{html.escape(sel_v_prov)}</b> &nbsp;|&nbsp; "
                f"Problem: <b>{html.escape(sel_v_prob)}</b> &nbsp;|&nbsp; "
                f"Sumber: <b>{html.escape(os.path.basename(visit_file_path))}</b>",
            ),
            unsafe_allow_html=True,
        )

        sc1, sc2, sc3, sc4, sc5, sc6, sc7, sc8 = st.columns(8)
        with sc1:
            st.metric("📋 Total Need Visit", f"{tot_need:,}", f"Plan: {tot_plan:,} logs", delta_color="off")
        with sc2:
            st.metric("🚐 Actual On-Site", f"{tot_actual:,}", f"{pct_realisasi:.1f}% dari Need", delta_color=onsite_delta_color)
        with sc3:
            st.metric("⚠️ GAP Need vs Actual", f"{gap_need_act:,}", f"AutoRec:{tot_auto_rec} | NYV:{tot_true_ny_visit}", delta_color="inverse")
        with sc4:
            st.metric("🔄 Auto Recovery (No Visit)", f"{tot_auto_rec:,} site", "Avail pulih sendiri", delta_color="normal")
        with sc5:
            st.metric("⏳ NY Visit (True Gap)", f"{tot_true_ny_visit:,} site", f"M:{act_monthly_cnt} | W:{act_weekly_cnt} visited", delta_color="inverse")
        with sc6:
            st.metric("✅ Resolved (3D >95%)", f"{cnt_resolve:,} site", delta=None)
        with sc7:
            st.metric("❌ NY Resolved (<95%)", f"{cnt_ny_resolve:,} site", delta=None)
        with sc8:
            st.metric("🔍 Monitoring (3D)", f"{cnt_monitoring:,} site", delta=None)

        with st.container(border=True):
            st.markdown("<div class='no-capture-zone' style='display:none;'></div>", unsafe_allow_html=True)
            ins_c1, ins_c2, ins_c3 = st.columns([1.6, 2.2, 0.9])
            scoreboard_map = {
                f"📋 Total Need Visit ({tot_need:,})": ("total_need_visit", v_need_only),
                f"🚐 Actual On-Site ({tot_actual:,})": ("actual_onsite", v_act_df),
                f"⚠️ GAP Need vs Actual ({gap_need_act:,})": ("gap_need_vs_actual", v_need_only[~v_need_only["Is_Unique_Visit"]]),
                f"🔄 Auto Recovery — Tidak Ter-visit Tapi Pulih ({tot_auto_rec:,})": ("auto_recovery", v_auto_rec_df),
                f"⏳ NY Visit — Belum Ter-visit & Belum Pulih ({tot_true_ny_visit:,})": ("ny_visit_true_gap", v_true_ny_visit_df),
                f"📆 Actual Visit Monthly — {ref_month or '-'} ({act_monthly_cnt:,})": ("actual_visit_monthly", v_act_monthly_df),
                f"🗓️ Actual Visit Weekly — {ref_week or '-'} ({act_weekly_cnt:,})": ("actual_visit_weekly", v_act_weekly_df),
                f"✅ Resolved — Visited 3D >95% ({cnt_resolve:,})": ("resolved_3d", v_res_df),
                f"❌ NY Resolved — Visited <95% ({cnt_ny_resolve:,})": ("ny_resolved_3d", v_ny_res_df),
                f"🔍 Monitoring 3D ({cnt_monitoring:,})": ("monitoring_3d", v_mon_df),
            }
            with ins_c1:
                sel_sb_key = st.selectbox(
                    "🔎 Pilih Sitelist Scoreboard untuk Dilihat / Download:",
                    list(scoreboard_map.keys()),
                    index=3,
                    key="vis_scoreboard_inspector_sel",
                )
            sb_slug, sb_tbl_df = scoreboard_map[sel_sb_key]
            sb_show_cols = [
                c for c in [
                    "Report_Week", "Site_ID", "Site_Name", "Provinsi", "Problem_Category",
                    "Sub_RCA", "Weekly_Avail_Avg", "Post_3D_Daily_Seq", "Post_Mon_Avg",
                    "Plan_Visit_Date", "Actual_Visit_Date", "Recovery_Type", "Auto_3D_Status", "Auto_3D_Action",
                ] if c in sb_tbl_df.columns
            ]
            with ins_c2:
                st.markdown(
                    f"<div style='font-size:0.78rem;padding-top:26px;color:#334155;'>"
                    f"Menampilkan <b>{len(sb_tbl_df):,}</b> baris untuk <b>{html.escape(sel_sb_key)}</b> "
                    f"(Contoh W48: Visited = Resolved + NY Resolved, Non-Visit = Auto Recovery + NY Visit).</div>",
                    unsafe_allow_html=True,
                )
            with ins_c3:
                st.markdown("<div style='padding-top:20px;'></div>", unsafe_allow_html=True)
                st.download_button(
                    f"📥 CSV ({len(sb_tbl_df)})",
                    data=sb_tbl_df[sb_show_cols].to_csv(index=False).encode("utf-8"),
                    file_name=f"sitelist_{sb_slug}_{v_tag}.csv",
                    mime="text/csv",
                    disabled=sb_tbl_df.empty,
                    key="dl_vis_scoreboard_sitelist",
                )

            if sb_tbl_df.empty:
                st.info("Tidak ada site pada kategori scoreboard ini untuk filter terpilih.")
            else:
                st.dataframe(sb_tbl_df[sb_show_cols], use_container_width=True, hide_index=True, height=210)

        r1_left, r1_mid, r1_right = st.columns([1.35, 1.05, 1.05])

        with r1_left:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>📈 Tren On-Site Visit per Bulan — Plan vs Actual</div>", unsafe_allow_html=True)
                m_sorted = sorted(all_months)
                m_rows = []
                for ym in m_sorted:
                    p_cnt = int((v_base["Is_Plan_Visit"] & (v_base["Plan_Month"] == ym)).sum())
                    a_cnt = int((v_base["Is_Unique_Visit"] & (v_base["Actual_Month"] == ym)).sum())
                    m_rows.append({
                        "Bulan": ym,
                        "Total Plan": p_cnt,
                        "Actual Visit": a_cnt,
                        "GAP": p_cnt - a_cnt,
                        "% Achv": round((a_cnt / p_cnt * 100.0), 1) if p_cnt > 0 else 0.0,
                    })
                df_m_trend = pd.DataFrame(m_rows)
                if not df_m_trend.empty:
                    fig_vm = go.Figure()
                    fig_vm.add_trace(go.Bar(
                        x=df_m_trend["Bulan"], y=df_m_trend["Total Plan"],
                        name="Total Plan", marker_color="#94A3B8",
                        text=df_m_trend["Total Plan"], textposition="outside",
                    ))
                    fig_vm.add_trace(go.Bar(
                        x=df_m_trend["Bulan"], y=df_m_trend["Actual Visit"],
                        name="Actual Visit", marker_color="#1B3281",
                        text=df_m_trend["Actual Visit"], textposition="outside",
                    ))
                    max_m_y = max(int(df_m_trend[["Total Plan", "Actual Visit"]].max().max()), 5)
                    fig_vm.update_layout(
                        barmode="group", height=255, margin=dict(l=8, r=8, t=24, b=8),
                        xaxis=dict(title="", tickfont=dict(size=9)),
                        yaxis=dict(title="Jumlah Visit", tickfont=dict(size=9), range=[0, max_m_y * 1.22]),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=8.5)),
                        plot_bgcolor="white",
                    )
                    st.plotly_chart(fig_vm, use_container_width=True)
                    st.dataframe(df_m_trend, use_container_width=True, hide_index=True, height=175)

        with r1_mid:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>🗺️ Breakdown Provinsi Level (Plan vs Actual)</div>", unsafe_allow_html=True)
                prov_order = ["KALIMANTAN BARAT", "KALIMANTAN TENGAH", "KALIMANTAN TIMUR", "KALIMANTAN UTARA"]
                pv_rows = []
                for pv in prov_order:
                    sub_n = v_need_only[v_need_only["Provinsi"] == pv]
                    sub_a = v_act_df[v_act_df["Provinsi"] == pv]
                    sub_ar = v_auto_rec_df[v_auto_rec_df["Provinsi"] == pv]
                    p_cnt = int(len(sub_n))
                    a_cnt = int(len(sub_a))
                    ar_cnt = int(len(sub_ar))
                    pv_rows.append({
                        "Provinsi": PROV_SHORT.get(pv, pv),
                        "Total Plan": p_cnt,
                        "Actual Visit": a_cnt,
                        "Auto Rec": ar_cnt,
                        "GAP": p_cnt - a_cnt,
                        "% Achv": round((a_cnt / p_cnt * 100.0), 1) if p_cnt > 0 else 0.0,
                    })
                df_pv_br = pd.DataFrame(pv_rows)
                fig_vpv = go.Figure()
                fig_vpv.add_trace(go.Bar(
                    x=df_pv_br["Provinsi"], y=df_pv_br["Total Plan"],
                    name="Total Plan", marker_color="#CBD5E1",
                    text=df_pv_br["Total Plan"], textposition="outside",
                ))
                fig_vpv.add_trace(go.Bar(
                    x=df_pv_br["Provinsi"], y=df_pv_br["Actual Visit"],
                    name="Actual Visit", marker_color="#0F766E",
                    text=df_pv_br["Actual Visit"], textposition="outside",
                ))
                max_pv_y = max(int(df_pv_br[["Total Plan", "Actual Visit"]].max().max()), 5)
                fig_vpv.update_layout(
                    barmode="group", height=255, margin=dict(l=8, r=8, t=24, b=8),
                    xaxis=dict(title="", tickfont=dict(size=9)),
                    yaxis=dict(title="Site Visit", tickfont=dict(size=9), range=[0, max_pv_y * 1.22]),
                    legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=8.5)),
                    plot_bgcolor="white",
                )
                st.plotly_chart(fig_vpv, use_container_width=True)
                st.dataframe(df_pv_br, use_container_width=True, hide_index=True, height=175)

        with r1_right:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>⚙️ Breakdown Problem Category (Power, VSAT, BTS)</div>", unsafe_allow_html=True)
                cat_order = ["POWER", "VSAT", "BTS", "OTHER"]
                cat_rows = []
                for ct in cat_order:
                    sub_n = v_need_only[v_need_only["Problem_Category"] == ct]
                    sub_a = v_act_df[v_act_df["Problem_Category"] == ct]
                    sub_ar = v_auto_rec_df[v_auto_rec_df["Problem_Category"] == ct]
                    p_cnt = int(len(sub_n))
                    a_cnt = int(len(sub_a))
                    ar_cnt = int(len(sub_ar))
                    if p_cnt == 0 and a_cnt == 0 and ct == "OTHER":
                        continue
                    cat_rows.append({
                        "Category": ct,
                        "Total Plan": p_cnt,
                        "Actual Visit": a_cnt,
                        "Auto Rec": ar_cnt,
                        "GAP": p_cnt - a_cnt,
                        "% Achv": round((a_cnt / p_cnt * 100.0), 1) if p_cnt > 0 else 0.0,
                    })
                df_cat_br = pd.DataFrame(cat_rows)
                if not df_cat_br.empty:
                    fig_vcat = go.Figure()
                    fig_vcat.add_trace(go.Bar(
                        x=df_cat_br["Category"], y=df_cat_br["Total Plan"],
                        name="Total Plan", marker_color="#FCD34D",
                        text=df_cat_br["Total Plan"], textposition="outside",
                    ))
                    fig_vcat.add_trace(go.Bar(
                        x=df_cat_br["Category"], y=df_cat_br["Actual Visit"],
                        name="Actual Visit", marker_color="#F37021",
                        text=df_cat_br["Actual Visit"], textposition="outside",
                    ))
                    max_ct_y = max(int(df_cat_br[["Total Plan", "Actual Visit"]].max().max()), 5)
                    fig_vcat.update_layout(
                        barmode="group", height=255, margin=dict(l=8, r=8, t=24, b=8),
                        xaxis=dict(title="", tickfont=dict(size=9)),
                        yaxis=dict(title="Site Visit", tickfont=dict(size=9), range=[0, max_ct_y * 1.22]),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=8.5)),
                        plot_bgcolor="white",
                    )
                    st.plotly_chart(fig_vcat, use_container_width=True)
                    st.dataframe(df_cat_br, use_container_width=True, hide_index=True, height=175)

        r2_left, r2_right = st.columns([1.45, 1.05])
        with r2_left:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>🗓️ Tren Mingguan (W17–W48): Plan vs Actual & Resolved vs NY Resolved</div>", unsafe_allow_html=True)
                w_asc = sorted(all_weeks, key=lambda x: int("".join(ch for ch in str(x) if ch.isdigit()) or 0))
                wk_rows = []
                for wk in w_asc:
                    sub_w = v_base[v_base["Report_Week"] == wk]
                    sub_wn = sub_w[sub_w["Is_Need_Visit"]]
                    sub_wa = sub_w[sub_w["Is_Unique_Visit"]]
                    wk_rows.append({
                        "Week": wk,
                        "Plan": int(len(sub_wn)),
                        "Actual Visit": int(len(sub_wa)),
                        "Auto Rec": int((sub_wn["Is_Auto_Recovery"]).sum()),
                        "Resolved": int((sub_wa["Auto_3D_Status"] == "Resolved").sum()),
                        "NY Resolved": int((sub_wa["Auto_3D_Status"] == "NY Resolved").sum()),
                        "Monitoring": int((sub_wa["Auto_3D_Status"] == "Monitoring").sum()),
                    })
                df_wk_tr = pd.DataFrame(wk_rows)
                if not df_wk_tr.empty:
                    fig_vwk = go.Figure()
                    fig_vwk.add_trace(go.Bar(x=df_wk_tr["Week"], y=df_wk_tr["Plan"], name="Need / Plan Visit", marker_color="rgba(148, 163, 184, 0.55)"))
                    fig_vwk.add_trace(go.Scatter(x=df_wk_tr["Week"], y=df_wk_tr["Actual Visit"], mode="lines+markers", name="Actual On-Site", line=dict(color="#1B3281", width=2.2), marker=dict(size=5)))
                    fig_vwk.add_trace(go.Scatter(x=df_wk_tr["Week"], y=df_wk_tr["Resolved"], mode="lines+markers", name="Resolved (3D >95%)", line=dict(color="#16A34A", width=2.0), marker=dict(size=5)))
                    fig_vwk.add_trace(go.Scatter(x=df_wk_tr["Week"], y=df_wk_tr["Auto Rec"], mode="lines+markers", name="Auto Recovery", line=dict(color="#0284C7", width=1.8, dash="dot"), marker=dict(size=4)))
                    fig_vwk.update_layout(
                        height=245, margin=dict(l=8, r=8, t=24, b=8),
                        xaxis=dict(title="", tickangle=-45, tickfont=dict(size=8.5)),
                        yaxis=dict(title="Jumlah Site", tickfont=dict(size=9)),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=8.5)),
                        plot_bgcolor="white",
                    )
                    st.plotly_chart(fig_vwk, use_container_width=True)

        with r2_right:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.84rem;font-weight:700;margin-bottom:2px;'>📊 Komposisi Outcome: Visited vs Non-Visit (Auto Recovery vs NY Visit)</div>", unsafe_allow_html=True)
                status_pie_df = pd.DataFrame({
                    "Kategori": [
                        "Visited — Resolved (3D >95%)",
                        "Visited — NY Resolved (<95%)",
                        "Visited — Monitoring (3D)",
                        "Auto Recovery (No Visit)",
                        "NY Visit (True Gap)",
                    ],
                    "Jumlah": [
                        cnt_resolve,
                        cnt_ny_resolve,
                        cnt_monitoring,
                        tot_auto_rec,
                        tot_true_ny_visit,
                    ],
                })
                status_pie_df = status_pie_df[status_pie_df["Jumlah"] > 0]
                if not status_pie_df.empty:
                    fig_vpie = px.pie(
                        status_pie_df,
                        names="Kategori",
                        values="Jumlah",
                        hole=0.45,
                        color="Kategori",
                        color_discrete_map={
                            "Visited — Resolved (3D >95%)": "#16A34A",
                            "Visited — NY Resolved (<95%)": "#DC2626",
                            "Visited — Monitoring (3D)": "#D97706",
                            "Auto Recovery (No Visit)": "#0284C7",
                            "NY Visit (True Gap)": "#64748B",
                        },
                    )
                    fig_vpie.update_traces(textinfo="value+percent", textfont_size=9.5)
                    fig_vpie.update_layout(
                        height=245, margin=dict(l=5, r=5, t=10, b=10),
                        legend=dict(orientation="v", yanchor="middle", y=0.5, x=1.02, font=dict(size=8)),
                    )
                    st.plotly_chart(fig_vpie, use_container_width=True)
                else:
                    st.info("Belum ada data status visit pada filter terpilih.")

        st.markdown('<div id="visit-capture-end"></div>', unsafe_allow_html=True)

        st.divider()
        st.subheader("📋 Master Log Regional Visit & Evaluasi Post-Visit 3D (Auto Daily KPI)")

        lg_c1, lg_c2, lg_c3 = st.columns([1.3, 1.3, 1.0])
        with lg_c1:
            rec_filter = st.multiselect(
                "Filter Tipe Outcome / Recovery:",
                [
                    "Visited — Resolved",
                    "Visited — NY Resolved",
                    "Visited — Monitoring",
                    "Visited — No KPI Data",
                    "Auto Recovery (No Visit)",
                    "NY Visit (True Gap)",
                ],
                default=[
                    "Visited — Resolved",
                    "Visited — NY Resolved",
                    "Visited — Monitoring",
                    "Auto Recovery (No Visit)",
                    "NY Visit (True Gap)",
                ],
                key="vis_rec_status_filter",
            )
        with lg_c2:
            sla_filter = st.multiselect(
                "Filter Auto 3D Status:",
                ["Resolved", "NY Resolved", "Monitoring", "Auto Recovery", "NY Visit", "No KPI Data"],
                default=["Resolved", "NY Resolved", "Monitoring", "Auto Recovery", "NY Visit", "No KPI Data"],
                key="vis_sla_status_filter",
            )
        with lg_c3:
            search_site_vis = st.text_input("🔍 Cari Site ID / Nama Site:", placeholder="Contoh: KLB00111...", key="vis_site_search")

        tbl_df = v_base.copy()
        if rec_filter:
            tbl_df = tbl_df[tbl_df["Recovery_Type"].isin(rec_filter)]
        if sla_filter:
            tbl_df = tbl_df[tbl_df["Auto_3D_Status"].isin(sla_filter)]
        if search_site_vis.strip():
            q_s = search_site_vis.strip().upper()
            tbl_df = tbl_df[
                tbl_df["Site_ID_Key"].str.contains(q_s, na=False)
                | tbl_df["Site_Name"].astype(str).str.upper().str.contains(q_s, na=False)
            ]

        display_cols = [
            c for c in [
                "Report_Week", "Site_ID", "Site_Name", "Provinsi", "Problem_Category",
                "Sub_RCA", "Weekly_Avail_Avg", "Post_3D_Daily_Seq", "Post_Mon_Avg", "Avail_Delta_3D",
                "Plan_Visit_Date", "Actual_Visit_Date", "Recovery_Type", "Auto_3D_Status", "Auto_3D_Action",
            ] if c in tbl_df.columns
        ]

        dl_v1, dl_v2 = st.columns([3.2, 1.0])
        with dl_v1:
            st.caption(
                f"Menampilkan **{len(tbl_df):,}** baris log visit | "
                f"**Resolved** = Visited 3D berturut-turut > 95% | **NY Resolved** = Visited 3D berturut-turut < 95% | "
                f"**Auto Recovery** = Tidak ter-visit namun pulih > 95% | **NY Visit** = Belum ter-visit & masih < 95%."
            )
        with dl_v2:
            st.download_button(
                f"📥 Download Log Visit CSV ({len(tbl_df):,})",
                data=tbl_df[display_cols].to_csv(index=False).encode("utf-8"),
                file_name=f"Regional_Visit_EOS_Log_{v_tag}.csv",
                mime="text/csv",
                key="dl_visit_log_csv",
            )

        st.dataframe(tbl_df[display_cols], use_container_width=True, hide_index=True, height=380)




# =========================================================
# TAB 6: SITE IMPROVEMENT (PRE vs POST) — FULL ACCESS ONLY
# =========================================================


import io
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR


def _generate_imp_caption(summary_df, site_label, action_date, pre_s, pre_e, post_s, post_e):
    """Bikin automated wording / executive summary dari tabel PRE vs POST."""
    improve_list, maintain_list, degrade_list = [], [], []
    for _, r in summary_df.iterrows():
        kpi = r["KPI Indicator"]
        st_txt = str(r["Status"])
        g_txt = str(r["Growth (%)"])
        short_name = (
            kpi.replace(" (%)", "")
            .replace(" (GB)", "")
            .replace(" (Mbps)", "")
            .replace(" Utilization", " Util")
        )
        if "Improve" in st_txt:
            improve_list.append(f"{short_name} ({g_txt})")
        elif "Degrade" in st_txt:
            degrade_list.append(f"{short_name} ({g_txt})")
        elif "Maintain" in st_txt:
            maintain_list.append(short_name)

    lines = [
        f"Evaluasi Site Improvement {site_label} | Action: {action_date.strftime('%d %b %Y')} "
        f"(PRE: {pre_s.strftime('%d %b')}–{pre_e.strftime('%d %b')} vs POST: {post_s.strftime('%d %b')}–{post_e.strftime('%d %b %Y')})."
    ]
    if improve_list:
        lines.append(f"• Improve (≥5%): {', '.join(improve_list)}.")
    if maintain_list:
        lines.append(f"• Maintain (-5% s/d 5%): {', '.join(maintain_list)}.")
    if degrade_list:
        lines.append(f"• Degrade (≤-5%): {', '.join(degrade_list)} — perlu evaluasi lanjutan.")
    if not degrade_list and improve_list:
        lines.append("• Kesimpulan: Action memberikan dampak positif tanpa KPI yang mengalami degradasi signifikan.")
    elif degrade_list:
        lines.append("• Kesimpulan: Sebagian KPI mengalami penurunan ≥5%, disarankan pengecekan parameter/site condition.")
    return "\n".join(lines)


FOCUS_CAPTION_KPIS = {
    "Availability (%)",
    "Accessibility (%)",
    "Retainability (%)",
    "Max Active User",
    "Total Payload (GB)",
}


def _generate_imp_caption(summary_df, site_label, action_date, pre_s, pre_e, post_s, post_e):
    """Automated wording fokus ke SLA KPI (Avail, Access, Retain) + Max Active User & Total Payload."""
    improve_list, maintain_list, degrade_list = [], [], []
    for _, r in summary_df.iterrows():
        kpi = str(r["KPI Indicator"]).strip()
        if kpi not in FOCUS_CAPTION_KPIS:
            continue
        st_txt = str(r["Status"])
        g_txt = str(r["Growth (%)"])
        short_name = (
            kpi.replace(" (%)", "")
            .replace(" (GB)", "")
            .replace("Max Active User", "Max User")
            .replace("Total Payload", "Payload")
        )
        if "Improve" in st_txt:
            improve_list.append(f"{short_name} ({g_txt})")
        elif "Degrade" in st_txt:
            degrade_list.append(f"{short_name} ({g_txt})")
        elif "Maintain" in st_txt:
            maintain_list.append(f"{short_name} ({g_txt})")

    lines = [
        f"Evaluasi SLA & Traffic {site_label} | Action: {action_date.strftime('%d %b %Y')} "
        f"(PRE: {pre_s.strftime('%d %b')}–{pre_e.strftime('%d %b')} vs POST: {post_s.strftime('%d %b')}–{post_e.strftime('%d %b %Y')})."
    ]
    if improve_list:
        lines.append(f"• Improve (≥5%): {', '.join(improve_list)}.")
    if maintain_list:
        lines.append(f"• Maintain (-5% s/d 5%): {', '.join(maintain_list)}.")
    if degrade_list:
        lines.append(f"• Degrade (≤-5%): {', '.join(degrade_list)} — perlu pengecekan lanjutan.")
    if not degrade_list and improve_list:
        lines.append("• Kesimpulan: SLA KPI & traffic membaik tanpa degradasi signifikan.")
    elif degrade_list:
        lines.append("• Kesimpulan: Terdapat penurunan ≥5% pada SLA/traffic, disarankan audit site & parameter.")
    return "\n".join(lines)


def _render_grid_9_chart_png(df_plot, imp_suffix, action_lbl_str, sla_threshold):
    """Render 9 chart KPI menjadi 1 gambar gabungan grid 3x3 (1 attachment PNG)."""
    chart_specs = [
        ("Availability (%)", f"Avg of Availability (%) - {imp_suffix}", "line", sla_threshold),
        ("Accessibility (%)", f"Avg of Accessibility (%) - {imp_suffix}", "line", sla_threshold),
        ("Retainability (%)", f"Avg of Retainability (%) - {imp_suffix}", "line", sla_threshold),
        ("Max_Active_User", f"Max Active User - {imp_suffix}", "area", None),
        ("Total Payload (GB)", f"Total Payload (GB) - {imp_suffix}", "area", None),
        ("DL PRB (%)", f"Avg of DL PRB Utilization (%) - {imp_suffix}", "line", None),
        ("Cell_DL_Thp_Plot", f"Avg of Cell DL Thp (Mbps) - {imp_suffix}", "line", None),
        ("User_DL_Thp_Plot", f"Avg of User DL Thp (Mbps) - {imp_suffix}", "line", None),
        ("UL PRB (%)", f"Avg of UL PRB Utilization (%) - {imp_suffix}", "line", None),
    ]

    fig, axes = plt.subplots(3, 3, figsize=(12.6, 4.35), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")

    xs = list(range(len(df_plot)))
    labels = df_plot["Time_Label"].tolist()
    act_idx = labels.index(action_lbl_str) if action_lbl_str in labels else None

    for idx, (y_col, t_txt, c_type, bl) in enumerate(chart_specs):
        ax = axes[idx // 3, idx % 3]
        ax.set_facecolor("#FFFFFF")
        if not df_plot.empty and y_col in df_plot.columns:
            ys = df_plot[y_col].values
            if c_type == "area":
                ax.fill_between(xs, ys, color="#6B8EAE", alpha=0.42)
                ax.plot(xs, ys, color="#3B6998", linewidth=1.35, marker="o", markersize=2.8)
            else:
                ax.plot(xs, ys, color="#3B6998", linewidth=1.5, marker="o", markersize=3.0)

            if bl is not None:
                ax.axhline(bl, color="#E15759", linewidth=1.0, linestyle="-")
            if act_idx is not None:
                ax.axvline(act_idx, color="#F37021", linewidth=1.25, linestyle="--")

        ax.set_title(t_txt, fontsize=7.6, fontweight="bold", color="#1E293B", pad=3)
        ax.set_xticks(xs)
        ax.set_xticklabels(
            labels,
            fontsize=6.2,
            color="#64748B",
            rotation=25 if len(labels) > 6 else 0,
        )
        ax.tick_params(axis="y", labelsize=6.3, colors="#64748B")
        ax.grid(axis="y", color="#E2E8F0", linewidth=0.55)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#CBD5E1")

    fig.subplots_adjust(left=0.045, right=0.99, top=0.93, bottom=0.11, wspace=0.18, hspace=0.42)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    buf.seek(0)
    return buf


def _build_imp_pptx(
    summary_df,
    imp_ts,
    imp_suffix,
    site_title_plain,
    imp_action_date,
    pre_s,
    pre_e,
    post_s,
    post_e,
    sla_threshold,
    caption_text,
    template_path="template report.pptx",
):
    """Susun 1 slide PPTX 16:9 presisi: Header, Tabel 9 KPI (tanpa terpotong), 1 Gambar 3x3, Caption."""
    if os.path.exists(template_path):
        prs = Presentation(template_path)
        slide = prs.slides[0]
        for shp in list(slide.shapes):
            if shp.has_text_frame and shp.text_frame.text.strip():
                sp = shp._element
                sp.getparent().remove(sp)
    else:
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        slide = prs.slides.add_slide(prs.slide_layouts[6])

    # 1. Header (sisakan area kanan atas untuk logo Alita pada template)
    tb_title = slide.shapes.add_textbox(Inches(0.35), Inches(0.14), Inches(10.6), Inches(0.46))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = f"SITE IMPROVEMENT REPORT (PRE vs POST) — {site_title_plain}"
    r_t.font.size = Pt(14)
    r_t.font.bold = True
    r_t.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    p_sub = tf_t.add_paragraph()
    r_sub = p_sub.add_run()
    r_sub.text = (
        f"Action Date: {imp_action_date.strftime('%d %b %Y')}   |   "
        f"PRE: {pre_s.strftime('%d %b')}–{pre_e.strftime('%d %b %Y')}   |   "
        f"POST: {post_s.strftime('%d %b')}–{post_e.strftime('%d %b %Y')}"
    )
    r_sub.font.size = Pt(8.2)
    r_sub.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # 2. Tabel PRE vs POST (tinggi dikunci per row agar row ke-9 tidak ketutup)
    cols = list(summary_df.columns)
    n_rows = len(summary_df) + 1
    n_cols = len(cols)
    tbl_top = 0.68
    tbl_height = 1.98
    tbl_shape = slide.shapes.add_table(
        n_rows, n_cols, Inches(0.35), Inches(tbl_top), Inches(12.63), Inches(tbl_height)
    )
    tbl = tbl_shape.table

    row_h = Inches(tbl_height / max(n_rows, 1))
    for ri in range(n_rows):
        tbl.rows[ri].height = row_h

    col_widths = [2.75, 1.95, 1.95, 1.68, 1.50, 1.60]
    if n_cols == 6:
        scale = 12.63 / sum(col_widths)
        for ci, cw in enumerate(col_widths):
            tbl.columns[ci].width = Inches(cw * scale)

    for ci, col_name in enumerate(cols):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_top = cell.margin_bottom = Pt(1)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(col_name)
        r.font.size = Pt(7.2)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for ri, (_, row) in enumerate(summary_df.iterrows()):
        for ci, col_name in enumerate(cols):
            cell = tbl.cell(ri + 1, ci)
            val = str(row[col_name])
            cell.fill.solid()
            if ci == n_cols - 1:
                if "Improve" in val:
                    cell.fill.fore_color.rgb = RGBColor(0xDC, 0xFC, 0xE7)
                elif "Degrade" in val:
                    cell.fill.fore_color.rgb = RGBColor(0xFE, 0xE2, 0xE2)
                else:
                    cell.fill.fore_color.rgb = RGBColor(0xF1, 0xF5, 0xF9)
            else:
                cell.fill.fore_color.rgb = (
                    RGBColor(0xFF, 0xFF, 0xFF) if ri % 2 == 0 else RGBColor(0xF8, 0xFA, 0xFC)
                )
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_top = cell.margin_bottom = Pt(0.8)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.size = Pt(6.9)
            r.font.bold = (ci == 0 or ci == n_cols - 1)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    # 3. 1 Gambar Gabungan 9 Chart (3x3) di bawah tabel dengan jarak aman
    if not imp_ts.empty:
        action_lbl_str = imp_action_date.strftime("%d %b")
        grid_buf = _render_grid_9_chart_png(imp_ts, imp_suffix, action_lbl_str, sla_threshold)
        slide.shapes.add_picture(
            grid_buf,
            Inches(0.35),
            Inches(2.76),
            width=Inches(12.63),
            height=Inches(3.86),
        )

    # 4. Caption / Kesimpulan (fokus SLA KPI + User & Payload)
    cap_shape = slide.shapes.add_textbox(Inches(0.35), Inches(6.70), Inches(12.63), Inches(0.68))
    tf_c = cap_shape.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = Inches(0.08)
    tf_c.margin_right = Inches(0.08)
    tf_c.margin_top = Inches(0.03)
    tf_c.margin_bottom = Inches(0.03)
    cap_shape.fill.solid()
    cap_shape.fill.fore_color.rgb = RGBColor(0xF1, 0xF5, 0xF9)

    for li, line in enumerate(caption_text.split("\n")):
        p = tf_c.paragraphs[0] if li == 0 else tf_c.add_paragraph()
        p.space_after = Pt(1.0)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(7.3 if li > 0 else 7.8)
        r.font.bold = (li == 0)
        r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    out_buf = io.BytesIO()
    prs.save(out_buf)
    out_buf.seek(0)
    return out_buf


if tab_imp is not None:
    with tab_imp:
        import datetime as _imp_dt

        imp_min_d = filtered_df["Date_Parsed"].min().date()
        imp_max_d = filtered_df["Date_Parsed"].max().date()
        default_action_d = max(
            imp_min_d + _imp_dt.timedelta(days=3),
            min(imp_max_d - _imp_dt.timedelta(days=3), imp_max_d),
        )

        # --- FILTER KONTROL ---
        with st.container(border=True):
            ic1, ic2, ic3, ic4, ic5 = st.columns([1.45, 0.90, 1.05, 1.05, 0.72])
            raw_imp_labels = (
                site_meta_df["Site ID"].astype(str)
                + " | "
                + site_meta_df["Site ID Opsel"].astype(str)
                + " - "
                + site_meta_df["Site Name"].astype(str)
            ).tolist()
            imp_site_opts = ["ALL SITES (Aggregate Terfilter)"] + sorted(
                str(x) for x in raw_imp_labels if x is not None
            )

            with ic1:
                imp_sel_site = st.selectbox(
                    "🎯 Pilih Site ID Improvement:",
                    imp_site_opts,
                    index=0,
                    key="imp_site_selector",
                )
            with ic2:
                imp_action_date = st.date_input(
                    "🛠️ Tanggal Action:",
                    value=default_action_d,
                    min_value=imp_min_d,
                    max_value=imp_max_d,
                    key="imp_action_date",
                )

            # Hitung default 3 hari ke belakang & 3 hari ke depan dari Tanggal Action
            def_pre_s = max(imp_min_d, imp_action_date - _imp_dt.timedelta(days=3))
            def_pre_e = max(imp_min_d, imp_action_date - _imp_dt.timedelta(days=1))
            def_post_s = min(imp_max_d, imp_action_date + _imp_dt.timedelta(days=1))
            def_post_e = min(imp_max_d, imp_action_date + _imp_dt.timedelta(days=3))

            with ic3:
                imp_pre_range = st.date_input(
                    "⬅️ Periode PRE (Default -3 Hari):",
                    value=(def_pre_s, def_pre_e),
                    min_value=imp_min_d,
                    max_value=imp_max_d,
                    key=f"imp_pre_range_{imp_action_date}",
                )
            with ic4:
                imp_post_range = st.date_input(
                    "➡️ Periode POST (Default +3 Hari):",
                    value=(def_post_s, def_post_e),
                    min_value=imp_min_d,
                    max_value=imp_max_d,
                    key=f"imp_post_range_{imp_action_date}",
                )

            def _unpack_range(r, fb_s, fb_e):
                if isinstance(r, (tuple, list)) and len(r) == 2:
                    return r[0], r[1]
                elif isinstance(r, (tuple, list)) and len(r) == 1:
                    return r[0], r[0]
                return (r, r) if r else (fb_s, fb_e)

            pre_s, pre_e = _unpack_range(imp_pre_range, def_pre_s, def_pre_e)
            post_s, post_e = _unpack_range(imp_post_range, def_post_s, def_post_e)

            if imp_sel_site == "ALL SITES (Aggregate Terfilter)":
                imp_base_df = filtered_df
                imp_suffix = "ALL_SITES"
                imp_scope_meta = f"Scope: <b>ALL SITES ({imp_base_df['Site ID'].nunique()} Site)</b>"
            else:
                imp_sid = imp_sel_site.split(" | ")[0].strip()
                imp_base_df = filtered_df[filtered_df["Site ID"].astype(str) == imp_sid]
                imp_suffix = imp_sid
                imp_mrow = site_meta_df[site_meta_df["Site ID"] == imp_sid].iloc[0]
                imp_scope_meta = (
                    f"Site: <b>{html.escape(str(imp_mrow['Site ID']))} ({html.escape(str(imp_mrow['Site ID Opsel']))}) "
                    f"— {html.escape(str(imp_mrow['Site Name']))}</b>"
                )

            with ic5:
                render_capture_button("Site_Improvement_Report", imp_suffix, "imp-capture-start", "imp-capture-end")

        pre_df_imp = imp_base_df[
            (imp_base_df["Date_Parsed"].dt.date >= pre_s)
            & (imp_base_df["Date_Parsed"].dt.date <= pre_e)
        ]
        post_df_imp = imp_base_df[
            (imp_base_df["Date_Parsed"].dt.date >= post_s)
            & (imp_base_df["Date_Parsed"].dt.date <= post_e)
        ]

        # Gabungkan range tanggal untuk grafik tren (dari paling awal sampai paling akhir)
        chart_s = min(pre_s, post_s, imp_action_date)
        chart_e = max(pre_e, post_e, imp_action_date)
        imp_chart_src = imp_base_df[
            (imp_base_df["Date_Parsed"].dt.date >= chart_s)
            & (imp_base_df["Date_Parsed"].dt.date <= chart_e)
        ]

        st.markdown('<div id="imp-capture-start"></div>', unsafe_allow_html=True)
        st.markdown(
            render_collab_banner(
                "SITE IMPROVEMENT EVALUATION (PRE vs POST) — PAKET 6",
                f"{imp_scope_meta} &nbsp;|&nbsp; Action: <b>{imp_action_date.strftime('%d %b %Y')}</b> &nbsp;|&nbsp; "
                f"PRE: <b>{pre_s.strftime('%d %b')}–{pre_e.strftime('%d %b %Y')}</b> &nbsp;|&nbsp; "
                f"POST: <b>{post_s.strftime('%d %b')}–{post_e.strftime('%d %b %Y')}</b>",
            ),
            unsafe_allow_html=True,
        )

        # --- HELPER HITUNG 9 KPI ---
        def _calc_9_kpi(df_sub: pd.DataFrame) -> dict:
            if df_sub.empty:
                return {
                    "Availability (%)": float("nan"),
                    "Accessibility (%)": float("nan"),
                    "Retainability (%)": float("nan"),
                    "Max Active User": float("nan"),
                    "Total Payload (GB)": float("nan"),
                    "DL PRB Utilization (%)": float("nan"),
                    "DL Throughput Cell (Mbps)": float("nan"),
                    "DL Throughput User (Mbps)": float("nan"),
                    "UL PRB Utilization (%)": float("nan"),
                }
            av = (df_sub["Availability Num"].sum() / max(df_sub["Availability Denum"].sum(), 1)) * 100.0
            v_acc = df_sub[get_valid_acc_mask(df_sub)]
            if not v_acc.empty and v_acc["RRC Setup SR Denum"].sum() > 0:
                acc = (
                    (v_acc["RRC Setup SR Num"].sum() / max(v_acc["RRC Setup SR Denum"].sum(), 1))
                    * (v_acc["ERAB Setup SR Num"].sum() / max(v_acc["ERAB Setup SR Denum"].sum(), 1))
                    * (v_acc["S1 Signaling SR Num"].sum() / max(v_acc["S1 Signaling SR Denum"].sum(), 1))
                ) * 100.0
            elif not v_acc.empty and v_acc["Accessibility (%)"].notna().any():
                acc = float(v_acc["Accessibility (%)"].mean())
            else:
                acc = float("nan")

            v_ret = df_sub[get_valid_ret_mask(df_sub)]
            if not v_ret.empty and v_ret["Retainability Denum"].sum() > 0:
                ret = (v_ret["Retainability Num"].sum() / max(v_ret["Retainability Denum"].sum(), 1)) * 100.0
            elif not v_ret.empty and v_ret["Retainability (%)"].notna().any():
                ret = float(v_ret["Retainability (%)"].mean())
            else:
                ret = float("nan")

            return {
                "Availability (%)": round(float(av), 2),
                "Accessibility (%)": round(float(acc), 3) if pd.notna(acc) else float("nan"),
                "Retainability (%)": round(float(ret), 3) if pd.notna(ret) else float("nan"),
                "Max Active User": round(float(df_sub["Max Active User"].fillna(0).max()), 0),
                "Total Payload (GB)": round(float(df_sub["Traffic/Payload (MB)"].fillna(0.0).sum() / 1024.0), 2),
                "DL PRB Utilization (%)": round(float(df_sub["DL PRB Utilization (%)"].mean()), 2),
                "DL Throughput Cell (Mbps)": round(float(df_sub["Cell Throughput DL (Mbps)"].mean()), 2),
                "DL Throughput User (Mbps)": round(float(df_sub["User Throughput DL (Mbps)"].mean()), 2),
                "UL PRB Utilization (%)": round(float(df_sub["UL PRB Utilization (%)"].mean()), 2),
            }

        pre_vals = _calc_9_kpi(pre_df_imp)
        post_vals = _calc_9_kpi(post_df_imp)

        # --- TABEL PRE vs POST ---
        kpi_meta = [
            ("Availability (%)", True, ".2f"),
            ("Accessibility (%)", True, ".3f"),
            ("Retainability (%)", True, ".3f"),
            ("Max Active User", True, ",.0f"),
            ("Total Payload (GB)", True, ",.2f"),
            ("DL PRB Utilization (%)", False, ".2f"),
            ("DL Throughput Cell (Mbps)", True, ".2f"),
            ("DL Throughput User (Mbps)", True, ".2f"),
            ("UL PRB Utilization (%)", False, ".2f"),
        ]
        pct_kpis = {
            "Availability (%)",
            "Accessibility (%)",
            "Retainability (%)",
            "DL PRB Utilization (%)",
            "UL PRB Utilization (%)",
        }
        tbl_rows = []
        for k_name, higher_is_better, fmt_s in kpi_meta:
            v_pre = pre_vals[k_name]
            v_post = post_vals[k_name]
            if pd.notna(v_pre) and pd.notna(v_post):
                delta = v_post - v_pre
                is_pct_kpi = k_name in pct_kpis

                if is_pct_kpi:
                    # Metrik satuan %: pakai selisih langsung (percentage points), di-clamp [-100, 100]
                    pct_chg = max(-100.0, min(100.0, float(delta)))
                    p_str = f"{pct_chg:+.2f}%"
                else:
                    # Metrik non-% (Payload, User, Throughput): growth relatif (boleh > 100%)
                    if v_pre != 0:
                        pct_chg = (delta / abs(v_pre)) * 100.0
                        p_str = f"{pct_chg:+.2f}%"
                    else:
                        pct_chg = 100.0 if v_post > 0 else 0.0
                        p_str = "NEW" if v_post > 0 else "0.00%"

                # Arah menguntungkan: PRB turun = positif, KPI lain naik = positif
                eff_pct = pct_chg if higher_is_better else -pct_chg

                if eff_pct >= 5.0:
                    status = "🟢 Improve"
                elif eff_pct <= -5.0:
                    status = "🔴 Degrade"
                else:
                    status = "⚪ Maintain"

                d_str = f"{delta:+{fmt_s}}"
            else:
                d_str, p_str, status = "-", "-", "⚠️ No Data"

            tbl_rows.append({
                "KPI Indicator": k_name,
                f"PRE ({pre_s.strftime('%d %b')}–{pre_e.strftime('%d %b')})": f"{v_pre:{fmt_s}}" if pd.notna(v_pre) else "N/A",
                f"POST ({post_s.strftime('%d %b')}–{post_e.strftime('%d %b')})": f"{v_post:{fmt_s}}" if pd.notna(v_post) else "N/A",
                "Delta (Post - Pre)": d_str,
                "Growth (%)": p_str,
                "Status": status,
            })

        imp_summary_df = pd.DataFrame(tbl_rows)
        with st.container(border=True):
            th1, th2 = st.columns([3.5, 0.9])
            with th1:
                st.markdown(
                    "<div style='font-size:0.88rem;font-weight:700;padding-top:3px;'>"
                    "📋 Tabel Perbandingan KPI PRE vs POST</div>",
                    unsafe_allow_html=True,
                )
            with th2:
                st.download_button(
                    "📥 CSV Tabel",
                    data=imp_summary_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"Site_Improvement_PrePost_{imp_suffix}_{imp_action_date}.csv",
                    mime="text/csv",
                    key="dl_imp_prepost_csv",
                )
            st.dataframe(imp_summary_df, use_container_width=True, hide_index=True)

        st.markdown("")

        # --- 9 CHART SEPERTI DI SITE-LEVEL KPI MONITOR ---
        if imp_chart_src.empty:
            st.warning("Tidak ada data KPI harian pada rentang tanggal Pre–Post tersebut.")
        else:
            v_acc_imp = get_valid_acc_mask(imp_chart_src)
            v_ret_imp = get_valid_ret_mask(imp_chart_src)
            imp_tmp = pd.DataFrame({
                "Time_Sort": imp_chart_src["Date_Parsed"].dt.floor("D"),
                "Time_Label": imp_chart_src["Date_Parsed"].dt.strftime("%d %b"),
                "Avail_Num": imp_chart_src["Availability Num"],
                "Avail_Den": imp_chart_src["Availability Denum"],
                "RRC_Num": imp_chart_src["RRC Setup SR Num"].where(v_acc_imp, nan_val),
                "RRC_Den": imp_chart_src["RRC Setup SR Denum"].where(v_acc_imp, nan_val),
                "ERAB_Num": imp_chart_src["ERAB Setup SR Num"].where(v_acc_imp, nan_val),
                "ERAB_Den": imp_chart_src["ERAB Setup SR Denum"].where(v_acc_imp, nan_val),
                "S1_Num": imp_chart_src["S1 Signaling SR Num"].where(v_acc_imp, nan_val),
                "S1_Den": imp_chart_src["S1 Signaling SR Denum"].where(v_acc_imp, nan_val),
                "Ret_Num": imp_chart_src["Retainability Num"].where(v_ret_imp, nan_val),
                "Ret_Den": imp_chart_src["Retainability Denum"].where(v_ret_imp, nan_val),
                "Max_User": imp_chart_src["Max Active User"].fillna(0),
                "Payload": imp_chart_src["Traffic/Payload (MB)"].fillna(0.0),
                "DL_PRB": imp_chart_src["DL PRB Utilization (%)"],
                "UL_PRB": imp_chart_src["UL PRB Utilization (%)"],
                "Cell_DL": imp_chart_src["Cell Throughput DL (Mbps)"],
                "User_DL": imp_chart_src["User Throughput DL (Mbps)"],
            })
            imp_ts = imp_tmp.groupby(["Time_Sort", "Time_Label"], as_index=False, observed=True).agg(
                Avail_Num=("Avail_Num", "sum"), Avail_Den=("Avail_Den", "sum"),
                RRC_Num=("RRC_Num", "sum"), RRC_Den=("RRC_Den", "sum"),
                ERAB_Num=("ERAB_Num", "sum"), ERAB_Den=("ERAB_Den", "sum"),
                S1_Num=("S1_Num", "sum"), S1_Den=("S1_Den", "sum"),
                Ret_Num=("Ret_Num", "sum"), Ret_Den=("Ret_Den", "sum"),
                Max_Active_User=("Max_User", "max"),
                Total_Payload_GB=("Payload", lambda x: x.sum() / 1024.0),
                DL_PRB=("DL_PRB", "mean"), Cell_DL_Thp=("Cell_DL", "mean"),
                User_DL_Thp=("User_DL", "mean"), UL_PRB=("UL_PRB", "mean"),
            ).sort_values("Time_Sort")
            del imp_tmp

            imp_ts["Availability (%)"] = (imp_ts["Avail_Num"] / imp_ts["Avail_Den"].replace(0, nan_val) * 100).fillna(0.0).round(2)
            imp_ts["Accessibility (%)"] = (
                (imp_ts["RRC_Num"] / imp_ts["RRC_Den"].replace(0, nan_val))
                * (imp_ts["ERAB_Num"] / imp_ts["ERAB_Den"].replace(0, nan_val))
                * (imp_ts["S1_Num"] / imp_ts["S1_Den"].replace(0, nan_val)) * 100
            ).fillna(0.0).round(3)
            imp_ts["Retainability (%)"] = (imp_ts["Ret_Num"] / imp_ts["Ret_Den"].replace(0, nan_val) * 100).fillna(0.0).round(3)
            imp_ts["Total Payload (GB)"] = imp_ts["Total_Payload_GB"].fillna(0.0).round(2)
            imp_ts["DL PRB (%)"] = imp_ts["DL_PRB"].round(2)
            imp_ts["UL PRB (%)"] = imp_ts["UL_PRB"].round(2)
            imp_ts["Cell_DL_Thp_Plot"] = imp_ts["Cell_DL_Thp"].round(2)
            imp_ts["User_DL_Thp_Plot"] = imp_ts["User_DL_Thp"].round(2)

            action_lbl_str = imp_action_date.strftime("%d %b")

            def _render_imp_chart(df_plot, y_col, title_text, chart_type="line", baseline=None, y_fmt=".2f"):
                fig = go.Figure()
                if chart_type == "area":
                    fig.add_trace(go.Scatter(
                        x=df_plot["Time_Label"], y=df_plot[y_col],
                        mode="lines+markers", fill="tozeroy",
                        line=dict(color="#6B8EAE", width=1.8),
                        fillcolor="rgba(107, 142, 174, 0.45)",
                        hovertemplate=f"%{{x}}<br><b>%{{y:{y_fmt}}}</b><extra></extra>",
                    ))
                else:
                    fig.add_trace(go.Scatter(
                        x=df_plot["Time_Label"], y=df_plot[y_col],
                        mode="lines+markers",
                        line=dict(color="#3B6998", width=2.2),
                        marker=dict(size=6, color="#3B6998"),
                        connectgaps=True,
                        hovertemplate=f"%{{x}}<br><b>%{{y:{y_fmt}}}</b><extra></extra>",
                    ))
                if baseline is not None:
                    fig.add_hline(
                        y=baseline, line_color="#E15759", line_width=1.4,
                        annotation_text=f"Baseline ({baseline:.0f}%)",
                        annotation_position="top left",
                        annotation_font=dict(size=9.5, color="#64748B"),
                    )
                if action_lbl_str in df_plot["Time_Label"].tolist():
                    fig.add_shape(
                        type="line",
                        x0=action_lbl_str,
                        x1=action_lbl_str,
                        y0=0,
                        y1=1,
                        xref="x",
                        yref="paper",
                        line=dict(dash="dash", color="#F37021", width=1.8),
                    )
                    fig.add_annotation(
                        x=action_lbl_str,
                        y=1.0,
                        xref="x",
                        yref="paper",
                        text="Action",
                        showarrow=False,
                        yshift=10,
                        font=dict(size=9.5, color="#F37021"),
                    )
                fig.update_layout(
                    title=dict(text=title_text, font=dict(size=13, color="#1E293B"), x=0.5, xanchor="center"),
                    height=245, margin=dict(l=35, r=15, t=36, b=45),
                    plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
                    xaxis=dict(type="category", title="", tickangle=-35 if len(df_plot) > 6 else 0, tickfont=dict(size=9, color="#64748B"), showgrid=False),
                    yaxis=dict(title="", tickfont=dict(size=10, color="#64748B"), gridcolor="#F1F5F9"),
                    showlegend=False,
                )
                with st.container(border=True):
                    st.plotly_chart(fig, use_container_width=True)

            imp_chart_specs = [
                ("Availability (%)", f"Avg of Availability (%) - {imp_suffix}", "line", sla_threshold, ".2f"),
                ("Accessibility (%)", f"Avg of Accessibility (%) - {imp_suffix}", "line", sla_threshold, ".3f"),
                ("Retainability (%)", f"Avg of Retainability (%) - {imp_suffix}", "line", sla_threshold, ".3f"),
                ("Max_Active_User", f"Max Active User - {imp_suffix}", "area", None, ",.0f"),
                ("Total Payload (GB)", f"Total Payload (GB) - {imp_suffix}", "area", None, ",.2f"),
                ("DL PRB (%)", f"Avg of DL PRB Utilization (%) - {imp_suffix}", "line", None, ".2f"),
                ("Cell_DL_Thp_Plot", f"Avg of Cell DL Thp (Mbps) - {imp_suffix}", "line", None, ".2f"),
                ("User_DL_Thp_Plot", f"Avg of User DL Thp (Mbps) - {imp_suffix}", "line", None, ".2f"),
                ("UL PRB (%)", f"Avg of UL PRB Utilization (%) - {imp_suffix}", "line", None, ".2f"),
            ]
			
            for row_start in range(0, 9, 3):
                cols_r = st.columns(3)
                for cw, spec in zip(cols_r, imp_chart_specs[row_start:row_start + 3]):
                    with cw:
                        _render_imp_chart(imp_ts, *spec)

            # --- AUTOMATION WORDING / CAPTION ---
            imp_caption_text = _generate_imp_caption(
                imp_summary_df,
                imp_suffix,
                imp_action_date,
                pre_s,
                pre_e,
                post_s,
                post_e,
            )
            with st.container(border=True):
                st.markdown(
                    "<div style='font-size:0.86rem;font-weight:700;margin-bottom:4px;'>"
                    "📝 Automated Executive Summary / Caption</div>",
                    unsafe_allow_html=True,
                )
                st.text_area(
                    "Edit caption sebelum export PPTX (opsional):",
                    value=imp_caption_text,
                    height=110,
                    label_visibility="collapsed",
                    key=f"imp_cap_{imp_suffix}_{imp_action_date}",
                )

            # --- TOMBOL DOWNLOAD PPTX (1 SLIDE) ---
            with ic5:
                pptx_buf = _build_imp_pptx(
                    summary_df=imp_summary_df,
                    imp_ts=imp_ts,
                    imp_suffix=imp_suffix,
                    site_title_plain=imp_sel_site,
                    imp_action_date=imp_action_date,
                    pre_s=pre_s,
                    pre_e=pre_e,
                    post_s=post_s,
                    post_e=post_e,
                    sla_threshold=sla_threshold,
                    caption_text=st.session_state.get(
                        f"imp_cap_{imp_suffix}_{imp_action_date}", imp_caption_text
                    ),
                    template_path=str(BASE_DIR / "template report.pptx"),
                )
                st.download_button(
                    "📊 Report PPTX",
                    data=pptx_buf,
                    file_name=f"Site_Improvement_{imp_suffix}_{imp_action_date}.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    use_container_width=True,
                    key="dl_imp_pptx",
                )

            del imp_ts
            gc.collect()

        st.markdown('<div id="imp-capture-end"></div>', unsafe_allow_html=True)
