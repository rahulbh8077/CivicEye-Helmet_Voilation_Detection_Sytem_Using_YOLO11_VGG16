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
[data-testid="stSidebar"] { background: #0a0b0d; border-right: 1px solid #22252a; box-shadow: inset -1px 0 0 #141619; }
[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding: 1.15rem .85rem .9rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: .18rem; width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] > div { width: 100%; position: relative; }
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(1)::before,
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(5)::before,
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(8)::before {
  display: block; font-size: .58rem; font-weight: 700; letter-spacing: .16em;
  color: #6b6f75; padding: 0 .65rem .38rem; text-transform: uppercase;
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(1)::before { content: "SURVEILLANCE"; }
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(5)::before { content: "ANALYTICS & EVIDENCE"; }
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(8)::before { content: "ADMINISTRATION"; }
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(5),
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(8) {
  margin-top: .85rem; padding-top: .85rem; border-top: 1px solid #1e2125;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
  position: relative; display: flex; align-items: center; width: 100%; min-height: 38px;
  padding: .42rem .72rem; border-radius: 7px; cursor: pointer; border: 1px solid transparent;
  transition: background .16s ease, border-color .16s ease, box-shadow .16s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label > div { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #141619; border-color: #26292e; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover p { color: #e6e5e0; }
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {
  background: #1b1d21; border-color: #3a3d42;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.14), 0 4px 12px rgba(0, 0, 0, 0.35);
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"]::before {
  content: ""; position: absolute; left: 0; top: 7px; bottom: 7px; width: 3px;
  border-radius: 0 3px 3px 0; background: #f1f0ec;
}
[data-testid="stSidebar"] [role="radiogroup"] label:focus-within { outline: 1px solid #d5d4ce; outline-offset: 1px; }
[data-testid="stSidebar"] [role="radiogroup"] label p {
  margin: 0; font-size: .82rem; font-weight: 500; color: #9ea1a6;
  display: flex; align-items: center; gap: .62rem; letter-spacing: -.01em;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] p { color: #f1f0ec; font-weight: 700; }
[data-testid="stSidebar"] [role="radiogroup"] label p::before {
  content: ""; width: 15px; height: 15px; flex-shrink: 0; background-color: currentColor; opacity: .78;
  -webkit-mask-repeat: no-repeat; -webkit-mask-position: center; -webkit-mask-size: contain;
  mask-repeat: no-repeat; mask-position: center; mask-size: contain;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] p::before { opacity: 1; }
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(1) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='3' width='7' height='7' rx='1'/%3E%3Crect x='14' y='3' width='7' height='7' rx='1'/%3E%3Crect x='14' y='14' width='7' height='7' rx='1'/%3E%3Crect x='3' y='14' width='7' height='7' rx='1'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='3' width='7' height='7' rx='1'/%3E%3Crect x='14' y='3' width='7' height='7' rx='1'/%3E%3Crect x='14' y='14' width='7' height='7' rx='1'/%3E%3Crect x='3' y='14' width='7' height='7' rx='1'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(2) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M23 7l-7 5 7 5V7z'/%3E%3Crect x='1' y='5' width='15' height='14' rx='2'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M23 7l-7 5 7 5V7z'/%3E%3Crect x='1' y='5' width='15' height='14' rx='2'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(3) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='2' y='2' width='20' height='20' rx='2.18'/%3E%3Cpolygon points='10 8 16 12 10 16 10 8'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='2' y='2' width='20' height='20' rx='2.18'/%3E%3Cpolygon points='10 8 16 12 10 16 10 8'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(4) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='3' width='18' height='18' rx='2'/%3E%3Ccircle cx='8.5' cy='8.5' r='1.5'/%3E%3Cpath d='M21 15l-5-5L5 21'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='3' width='18' height='18' rx='2'/%3E%3Ccircle cx='8.5' cy='8.5' r='1.5'/%3E%3Cpath d='M21 15l-5-5L5 21'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(5) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cline x1='18' y1='20' x2='18' y2='10'/%3E%3Cline x1='12' y1='20' x2='12' y2='4'/%3E%3Cline x1='6' y1='20' x2='6' y2='14'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cline x1='18' y1='20' x2='18' y2='10'/%3E%3Cline x1='12' y1='20' x2='12' y2='4'/%3E%3Cline x1='6' y1='20' x2='6' y2='14'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(6) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z'/%3E%3Cline x1='12' y1='8' x2='12' y2='12'/%3E%3Cline x1='12' y1='16' x2='12.01' y2='16'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z'/%3E%3Cline x1='12' y1='8' x2='12' y2='12'/%3E%3Cline x1='12' y1='16' x2='12.01' y2='16'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(7) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='11' width='18' height='11' rx='2'/%3E%3Cpath d='M7 11V7a5 5 0 0 1 10 0v4'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='11' width='18' height='11' rx='2'/%3E%3Cpath d='M7 11V7a5 5 0 0 1 10 0v4'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(8) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'/%3E%3Cpolyline points='14 2 14 8 20 8'/%3E%3Cline x1='16' y1='13' x2='8' y2='13'/%3E%3Cline x1='16' y1='17' x2='8' y2='17'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'/%3E%3Cpolyline points='14 2 14 8 20 8'/%3E%3Cline x1='16' y1='13' x2='8' y2='13'/%3E%3Cline x1='16' y1='17' x2='8' y2='17'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(9) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cline x1='4' y1='21' x2='4' y2='14'/%3E%3Cline x1='4' y1='10' x2='4' y2='3'/%3E%3Cline x1='12' y1='21' x2='12' y2='12'/%3E%3Cline x1='12' y1='8' x2='12' y2='3'/%3E%3Cline x1='20' y1='21' x2='20' y2='16'/%3E%3Cline x1='20' y1='12' x2='20' y2='3'/%3E%3Cline x1='1' y1='14' x2='7' y2='14'/%3E%3Cline x1='9' y1='8' x2='15' y2='8'/%3E%3Cline x1='17' y1='16' x2='23' y2='16'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cline x1='4' y1='21' x2='4' y2='14'/%3E%3Cline x1='4' y1='10' x2='4' y2='3'/%3E%3Cline x1='12' y1='21' x2='12' y2='12'/%3E%3Cline x1='12' y1='8' x2='12' y2='3'/%3E%3Cline x1='20' y1='21' x2='20' y2='16'/%3E%3Cline x1='20' y1='12' x2='20' y2='3'/%3E%3Cline x1='1' y1='14' x2='7' y2='14'/%3E%3Cline x1='9' y1='8' x2='15' y2='8'/%3E%3Cline x1='17' y1='16' x2='23' y2='16'/%3E%3C/svg%3E");
}
[data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(10) label p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='3'/%3E%3Cpath d='M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='3'/%3E%3Cpath d='M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z'/%3E%3C/svg%3E");
}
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
.ti-brand { display: flex; align-items: center; gap: .75rem; margin: .15rem .45rem 1.5rem; padding-bottom: 1.2rem; border-bottom: 1px solid #303236; }
.ti-mark { width: 36px; height: 36px; display: grid; place-items: center; border: 1px solid #f1f0ec; border-radius: 7px; background: #17191b; box-shadow: inset 0 1px 0 #ffffff66, 0 0 12px #ffffff1f; flex-shrink: 0; }
.ti-brand-name { font-family: Manrope, sans-serif; font-size: .95rem; font-weight: 800; letter-spacing: .12em; line-height: 1.05; color: #f1f0ec; }
.ti-brand-sub { color: #989a9b; font-size: .52rem; font-weight: 700; letter-spacing: .08em; margin-top: .32rem; line-height: 1.25; }
.ce-intro { position: fixed; inset: 0; z-index: 999999; display: grid; place-items: center;
  background: radial-gradient(circle at 50% 42%, #181a1e 0%, #0b0c0e 55%, #050607 100%);
  pointer-events: all; animation: ce-exit 2s cubic-bezier(0.22, 1, 0.36, 1) forwards; }
.ce-intro-inner { position: relative; display: flex; flex-direction: column; align-items: center;
  gap: .85rem; padding: 2.5rem 3rem; overflow: hidden; text-align: center; }
.ce-intro-mark { width: 112px; height: 112px; filter: drop-shadow(0 0 18px rgba(241, 240, 236, 0.16)); }
.ce-intro-mark .ce-eye { transform-box: fill-box; transform-origin: center;
  animation: ce-blink 1.2s ease-in-out .15s forwards; }
.ce-intro-word { color: #f1f0ec; font: 800 clamp(2.1rem, 7vw, 4.4rem)/1 Manrope, sans-serif;
  letter-spacing: .24em; padding-left: .24em; white-space: nowrap; }
.ce-intro-line { height: 1px; width: 100%; background: linear-gradient(90deg, transparent, #d5d4ce, transparent); }
.ce-intro-sub { color: #b5b6b3; font: 700 .7rem/1.4 'DM Sans',sans-serif;
  letter-spacing: .22em; text-transform: uppercase; }
.ce-intro-progress { width: 180px; height: 2px; border-radius: 999px; background: rgba(213, 212, 206, 0.18); overflow: hidden; margin-top: .35rem; }
.ce-intro-progress::after { content: ""; display: block; height: 100%; width: 100%; border-radius: 999px;
  background: #f1f0ec; transform: scaleX(0); transform-origin: left;
  animation: ce-load 1.6s cubic-bezier(0.22, 1, 0.36, 1) forwards; }
.ce-intro-sweep { position: absolute; inset: 0; width: 24%; background: #f1f0ec; opacity: .14;
  transform: translateX(-180%) skewX(-20deg); animation: ce-sweep .9s ease-in-out .45s forwards; }
.ce-ready { display: none; }
@keyframes ce-sweep { to { transform: translateX(650%) skewX(-20deg); } }
@keyframes ce-load { to { transform: scaleX(1); } }
@keyframes ce-blink { 0%,24%,36%,64%,76%,100% { transform: scaleY(1); }
  30%,70% { transform: scaleY(.07); } }
@keyframes ce-exit { 0%,80% { opacity: 1; visibility: visible; } 100% { opacity: 0; visibility: hidden; pointer-events: none; } }
@media (prefers-reduced-motion: reduce) { .ce-intro { display: none; } }
.ti-nav-label { margin: 0 .65rem .6rem; color: #76797b; font-size: .61rem; font-weight: 700; letter-spacing: .18em; }
.ti-footer { border: 1px solid #24272c; border-radius: 8px; background: #111316; color: #b5b6b3; font-size: .71rem; padding: .78rem .85rem; margin-top: 1.4rem; }
.ti-footer-dot, .ti-status-dot { display: inline-block; width: 6px; height: 6px; background: #f1f0ec; box-shadow: 0 0 8px rgba(241, 240, 236, 0.55); border-radius: 50%; margin-right: .45rem; vertical-align: middle; }
.ti-footer-version { display: block; color: #74787e; font-size: .63rem; margin-top: .38rem; letter-spacing: .09em; text-transform: uppercase; }
.ti-page-header { display: flex; align-items: end; justify-content: space-between; gap: 1rem; border-bottom: 1px solid #303236; padding: .12rem 0 1.1rem; margin-bottom: 1.25rem; }
.ti-breadcrumb { color: #858789; font-size: .66rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase; }
.ti-page-header h1 { font-size: clamp(1.42rem, 2.3vw, 1.85rem); margin: .4rem 0 .15rem; font-weight: 700; }
.ti-page-sub { color: #a5a6a5; font-size: .78rem; }
.ti-page-meta { color: #b5b6b3; font-size: .68rem; letter-spacing: .08em; text-transform: uppercase; white-space: nowrap; }
.ti-hero { background: #141619; border: 1px solid #f1f0ec; border-radius: 9px; padding: 1.15rem 1.4rem; margin: .15rem 0 1.15rem; }
.ti-hero-kicker { color: #c7c7c1; font-size: .65rem; font-weight: 700; letter-spacing: .17em; text-transform: uppercase; }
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
    st.sidebar.markdown(f'<div class="ti-brand"><div class="ti-mark">{_mark(22)}</div><div><div class="ti-brand-name">CIVIC EYE</div><div class="ti-brand-sub">HELMET VIOLATION DETECTION SYSTEM</div></div></div>', unsafe_allow_html=True)


def _mark(size):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" fill="none" aria-hidden="true"><circle cx="50" cy="50" r="40" stroke="#d5d4ce" stroke-width="3"/><g class="ce-eye"><path d="M7 50c12-17 26-26 43-26s31 9 43 26C81 67 67 76 50 76S19 67 7 50Z" stroke="#f1f0ec" stroke-width="4"/><circle cx="50" cy="50" r="14" stroke="#f1f0ec" stroke-width="4"/><circle cx="50" cy="50" r="5" fill="#d5d4ce"/></g></svg>'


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
        colorway=[COLORS["platinum"], COLORS["silver"], COLORS["slate"], "#54585c"],
        margin=dict(l=20, r=20, t=44, b=20), legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=COLORS["elevated"], font_color=COLORS["text"]),
    )
    fig.update_xaxes(gridcolor="#292b2e", zerolinecolor="#292b2e", showline=False)
    fig.update_yaxes(gridcolor="#292b2e", zerolinecolor="#292b2e", showline=False)
    return fig
