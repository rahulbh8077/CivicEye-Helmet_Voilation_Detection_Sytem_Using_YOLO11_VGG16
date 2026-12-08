"""Shared Midnight Black + Platinum application shell."""

from html import escape

import plotly.graph_objects as go
import streamlit as st


COLORS = {
    "background": "#08090a", "surface": "#111315", "elevated": "#191b1e",
    "border": "#303236", "text": "#f1f0ec", "muted": "#a5a6a5",
    "platinum": "#d5d4ce", "silver": "#a5a8ac", "slate": "#71767c",
}


def apply():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { color-scheme: dark; }
html, body, [data-testid="stApp"] { font-family: 'DM Sans', sans-serif; }
[data-testid="stApp"] { background: #08090a; color: #f1f0ec; }
[data-testid="stAppViewContainer"] { position: relative; isolation: isolate; }
[data-testid="stAppViewContainer"]::before {
  content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
  opacity: .9; background-image: radial-gradient(circle, #898b8d 0.7px, transparent 1px);
  background-size: 158px 158px; background-position: 40px 30px;
  animation: civic-drift 38s linear infinite;
}
@keyframes civic-drift { to { background-position: 95px -65px; } }
@media (prefers-reduced-motion: reduce) { [data-testid="stAppViewContainer"]::before { animation: none; } }
[data-testid="stMain"] { position: relative; z-index: 1; background: transparent; }
[data-testid="stHeader"] { background: #08090aef; border-bottom: 1px solid #222426; }
[data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stSidebar"] { background: #0d0f11; border-right: 1px solid #2e3032; }
[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding: 1.15rem .8rem .8rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: .14rem; width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] > div { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(5),
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(8) { margin-top: .9rem; padding-top: .8rem; border-top: 1px solid #27292b; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  position: relative; display: flex; align-items: center; width: 100%; min-height: 39px;
  padding: .42rem .7rem; border-radius: 6px; cursor: pointer; border: 1px solid transparent;
  transition: background .15s, color .15s;
}
[data-testid="stSidebar"] [role="radiogroup"] label > div { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #171c24; }
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] { background: linear-gradient(90deg, rgba(56, 189, 248, 0.14), rgba(52, 211, 153, 0.06)); border-color: rgba(56, 189, 248, 0.45); box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.14), 0 0 14px rgba(56, 189, 248, 0.12); }
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"]::before {
  content: ""; position: absolute; left: 0; top: 7px; bottom: 7px; width: 3px; border-radius: 2px; background: linear-gradient(180deg, #38bdf8, #34d399);
}
[data-testid="stSidebar"] [role="radiogroup"] label:focus-within { outline: 1px solid #38bdf8; outline-offset: 1px; }
[data-testid="stSidebar"] [role="radiogroup"] label p { margin: 0; font-size: .83rem; font-weight: 500; color: #a6a8aa; }
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] p { color: #f8fafc; font-weight: 700; }
.block-container { max-width: 1500px; padding: 2.3rem 2rem 3rem; }
h1, h2, h3 { font-family: Manrope, sans-serif; color: #f1f0ec; letter-spacing: -.035em; }
[data-testid="stCaptionContainer"], .stCaption { color: #a5a6a5; }
[data-testid="stMetric"] { background: #141619; border: 1px solid #f1f0ec; border-radius: 9px; padding: 1.1rem 1.2rem; min-height: 126px; }
[data-testid="stMetricLabel"] p { color: #aaa9a4; font-size: .71rem; text-transform: uppercase; letter-spacing: .12em; font-weight: 700; }
[data-testid="stMetricValue"] { color: #f1f0ec; font-family: Manrope, sans-serif; font-weight: 700; letter-spacing: -.05em; }
div[data-testid="stVerticalBlockBorderWrapper"] > div { border-color: #f1f0ec; border-radius: 9px; }
div[data-testid="stExpander"] { background: #141619; border: 1px solid #f1f0ec; border-radius: 8px; }
div[data-testid="stFileUploader"] section { background: #141619; border: 1px dashed #f1f0ec; border-radius: 8px; }
div[data-testid="stAlert"] { border-radius: 8px; }
div[data-testid="stDataFrame"] { border: 1px solid #f1f0ec; border-radius: 8px; overflow: hidden; }
div[data-testid="stPlotlyChart"] { border: 1px solid #f1f0ec; border-radius: 9px; overflow: hidden; background: #111315; box-shadow: inset 0 1px 0 #ffffff91, 0 0 14px #ffffff18; }
.stButton > button, .stDownloadButton > button { border-radius: 6px; border-color: #484a4c; background: #191b1e; color: #e6e5e1; font-weight: 600; }
.stButton > button:hover, .stDownloadButton > button:hover { border-color: #c1c1bc; background: #25272a; color: #fff; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] { background: #deddd7; color: #111315; border: 1px solid #deddd7; }
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover { background: #f1f0ec; color: #08090a; }
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, textarea { background: #191b1e !important; border-color: #484a4c !important; border-radius: 6px !important; }
.ti-brand { display: flex; align-items: center; gap: .78rem; margin: .15rem .45rem 1.75rem; padding-bottom: 1.25rem; border-bottom: 1px solid #262e3a; }
.ti-mark { width: 38px; height: 38px; display: grid; place-items: center; border: 1px solid rgba(56, 189, 248, 0.55); border-radius: 9px; background: linear-gradient(145deg, #121c2b, #0d131d); box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.2), 0 0 16px rgba(56, 189, 248, 0.18); flex-shrink: 0; }
.ti-brand-name { font-family: Manrope, sans-serif; font-size: .96rem; font-weight: 800; letter-spacing: .12em; line-height: 1.05; background: linear-gradient(120deg, #f8fafc 10%, #38bdf8 60%, #34d399 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.ti-brand-sub { color: #94a3b8; font-size: .52rem; font-weight: 700; letter-spacing: .08em; margin-top: .32rem; line-height: 1.25; }
.ce-intro { position: fixed; inset: 0; z-index: 999999; display: grid; place-items: center;
  background: radial-gradient(circle at 50% 42%, #132038 0%, #090e18 55%, #05070b 100%);
  pointer-events: all; animation: ce-exit 2s cubic-bezier(0.22, 1, 0.36, 1) forwards; }
.ce-intro-inner { position: relative; display: flex; flex-direction: column; align-items: center;
  gap: .85rem; padding: 2.5rem 3rem; overflow: hidden; text-align: center; }
.ce-intro-mark { width: 112px; height: 112px; filter: drop-shadow(0 0 24px rgba(56, 189, 248, 0.35)); }
.ce-intro-mark .ce-eye { transform-box: fill-box; transform-origin: center;
  animation: ce-blink 1.2s ease-in-out .15s forwards; }
.ce-intro-word { font: 800 clamp(2.1rem, 7vw, 4.4rem)/1 Manrope, sans-serif;
  letter-spacing: .24em; padding-left: .24em; white-space: nowrap;
  background: linear-gradient(120deg, #f8fafc 0%, #38bdf8 48%, #34d399 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.ce-intro-line { height: 2px; width: 100%; border-radius: 2px;
  background: linear-gradient(90deg, transparent, #38bdf8, #34d399, transparent); }
.ce-intro-sub { color: #cbd5e1; font: 700 .72rem/1.4 'DM Sans',sans-serif;
  letter-spacing: .24em; text-transform: uppercase; }
.ce-intro-progress { width: 200px; height: 3px; border-radius: 999px; background: rgba(148, 163, 184, 0.18); overflow: hidden; margin-top: .35rem; }
.ce-intro-progress::after { content: ""; display: block; height: 100%; width: 100%; border-radius: 999px;
  background: linear-gradient(90deg, #38bdf8, #34d399); transform: scaleX(0); transform-origin: left;
  animation: ce-load 1.6s cubic-bezier(0.22, 1, 0.36, 1) forwards; }
.ce-intro-sweep { position: absolute; inset: 0; width: 26%;
  background: linear-gradient(90deg, transparent, rgba(56, 189, 248, 0.25), rgba(52, 211, 153, 0.18), transparent);
  transform: translateX(-180%) skewX(-20deg); animation: ce-sweep .9s ease-in-out .45s forwards; }
.ce-ready { display: none; }
@keyframes ce-sweep { to { transform: translateX(650%) skewX(-20deg); } }
@keyframes ce-load { to { transform: scaleX(1); } }
@keyframes ce-blink { 0%,24%,36%,64%,76%,100% { transform: scaleY(1); }
  30%,70% { transform: scaleY(.07); } }
@keyframes ce-exit { 0%,80% { opacity: 1; visibility: visible; } 100% { opacity: 0; visibility: hidden; pointer-events: none; } }
@media (prefers-reduced-motion: reduce) { .ce-intro { display: none; } }
.ti-nav-label { margin: 0 .65rem .6rem; color: #76797b; font-size: .61rem; font-weight: 700; letter-spacing: .18em; }
.ti-footer { border-top: 1px solid #262e3a; color: #a4a6a6; font-size: .7rem; padding: 1rem .55rem; margin-top: 1.6rem; }
.ti-footer-dot, .ti-status-dot { display: inline-block; width: 7px; height: 7px; background: #34d399; box-shadow: 0 0 8px rgba(52, 211, 153, 0.7); border-radius: 50%; margin-right: .45rem; vertical-align: middle; }
.ti-footer-version { display: block; color: #6e7173; font-size: .65rem; margin-top: .42rem; letter-spacing: .08em; }
.ti-page-header { display: flex; align-items: end; justify-content: space-between; gap: 1rem; border-bottom: 1px solid #303236; padding: .12rem 0 1.1rem; margin-bottom: 1.25rem; }
.ti-breadcrumb { color: #38bdf8; font-size: .66rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase; }
.ti-page-header h1 { font-size: clamp(1.42rem, 2.3vw, 1.85rem); margin: .4rem 0 .15rem; font-weight: 700; }
.ti-page-sub { color: #a5a6a5; font-size: .78rem; }
.ti-page-meta { color: #cbd5e1; font-size: .68rem; letter-spacing: .08em; text-transform: uppercase; white-space: nowrap; }
.ti-hero { background: linear-gradient(135deg, #111827 0%, #141619 60%, #0f1b24 100%); border: 1px solid rgba(56, 189, 248, 0.4); border-radius: 9px; padding: 1.15rem 1.4rem; margin: .15rem 0 1.15rem; }
.ti-hero-kicker { color: #38bdf8; font-size: .66rem; font-weight: 800; letter-spacing: .18em; text-transform: uppercase; }
.ti-hero h2 { margin: .3rem 0 .2rem; font-size: 1.22rem; font-weight: 700; }
.ti-hero p { margin: 0; color: #a5a6a5; font-size: .8rem; }
.ti-section-title { color: #e8e7e2; font-family: Manrope, sans-serif; font-size: .91rem; font-weight: 700; margin: 1.3rem 0 .55rem; }
.ti-section-sub { color: #858789; font-size: .68rem; margin-top: -.4rem; margin-bottom: .7rem; }
.ti-panel { background: #141619; border: 1px solid #f1f0ec; border-radius: 9px; padding: 1.05rem 1.2rem; min-height: 190px; }
.ti-hero, .ti-panel, [data-testid="stMetric"], div[data-testid="stExpander"],
div[data-testid="stDataFrame"], div[data-testid="stFileUploader"] section,
div[data-testid="stVerticalBlockBorderWrapper"] > div {
  box-shadow: inset 0 1px 0 #ffffff91, inset 1px 0 0 #ffffff29, 0 0 14px #ffffff18;
}
.ti-hero, .ti-panel, [data-testid="stMetric"] { position: relative; overflow: hidden; }
.ti-hero::after, .ti-panel::after, [data-testid="stMetric"]::after {
  content: ""; position: absolute; top: 0; left: 12%; width: 34%; height: 1px;
  background: #fff; box-shadow: 0 0 10px 2px #ffffff7a; pointer-events: none;
}
.ti-panel-title { font-size: .82rem; color: #e6e5e1; font-weight: 700; margin-bottom: .8rem; }
.ti-detail { display: flex; justify-content: space-between; gap: 1rem; padding: .55rem 0; border-top: 1px solid #292b2e; color: #a5a6a5; font-size: .75rem; }
.ti-detail strong { color: #deddd8; font-weight: 600; text-align: right; }
@media (max-width: 850px) { .block-container { padding: 1rem; } .ti-page-header { align-items: start; flex-direction: column; } [data-testid="stMetric"] { min-height: 100px; } }
</style>
""", unsafe_allow_html=True)


def brand():
    st.sidebar.markdown(f'<div class="ti-brand"><div class="ti-mark">{_mark(22)}</div><div><div class="ti-brand-name">CIVIC EYE</div><div class="ti-brand-sub">HELMET VIOLATION DETECTION SYSTEM</div></div></div><div class="ti-nav-label">WORKSPACE</div>', unsafe_allow_html=True)


def _mark(size):
    gid = f"ceGrad{size}"
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" fill="none" aria-hidden="true">'
        f'<defs><linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#38bdf8"/><stop offset="100%" stop-color="#34d399"/>'
        f'</linearGradient></defs>'
        f'<circle cx="50" cy="50" r="40" stroke="url(#{gid})" stroke-width="3.5"/>'
        f'<g class="ce-eye"><path d="M7 50c12-17 26-26 43-26s31 9 43 26C81 67 67 76 50 76S19 67 7 50Z" stroke="#f8fafc" stroke-width="4"/>'
        f'<circle cx="50" cy="50" r="14" stroke="url(#{gid})" stroke-width="4"/>'
        f'<circle cx="50" cy="50" r="5" fill="#34d399"/></g></svg>'
    )


def intro():
    if st.session_state.get("_civic_intro_seen"):
        return
    st.session_state["_civic_intro_seen"] = True
    st.markdown(f'<div class="ce-intro" aria-hidden="true"><div class="ce-intro-inner"><div class="ce-intro-sweep"></div><div class="ce-intro-mark">{_mark(112)}</div><div class="ce-intro-word">CIVIC EYE</div><div class="ce-intro-line"></div><div class="ce-intro-sub">HELMET VIOLATION DETECTION SYSTEM</div><div class="ce-intro-progress"></div></div></div>', unsafe_allow_html=True)


def ready():
    st.markdown('<span class="ce-ready" aria-hidden="true"></span>', unsafe_allow_html=True)


def sidebar_footer():
    st.sidebar.markdown('<div class="ti-footer"><span class="ti-footer-dot"></span>Local system<span class="ti-footer-version">CIVIC EYE · v1.0</span></div>', unsafe_allow_html=True)


def page_header(title, description):
    st.markdown(f'<div class="ti-page-header"><div><div class="ti-breadcrumb">CIVIC EYE / {escape(title)}</div><h1>{escape(title)}</h1><div class="ti-page-sub">{escape(description)}</div></div><div class="ti-page-meta"><span class="ti-status-dot"></span>LOCAL SYSTEM</div></div>', unsafe_allow_html=True)


def style_chart(fig: go.Figure):
    fig.update_layout(template="plotly_dark", paper_bgcolor=COLORS["surface"],
        plot_bgcolor=COLORS["surface"], font=dict(family="DM Sans, sans-serif", color=COLORS["muted"], size=11),
        title_font=dict(size=14, color=COLORS["text"]),
        colorway=["#38bdf8", "#34d399", "#a78bfa", "#f59e0b", "#f43f5e", "#94a3b8"],
        margin=dict(l=20, r=20, t=44, b=20), legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=COLORS["elevated"], font_color=COLORS["text"]),
    )
    fig.update_xaxes(gridcolor="#292b2e", zerolinecolor="#292b2e", showline=False)
    fig.update_yaxes(gridcolor="#292b2e", zerolinecolor="#292b2e", showline=False)
    return fig
