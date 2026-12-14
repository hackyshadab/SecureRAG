"""Premium dark UI styling for Streamlit."""
import streamlit as st


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        :root { --bg:#090b10; --panel:#11151d; --panel2:#151b25; --line:rgba(180,195,218,.12); --muted:#8994a7; --ink:#edf2fa; --accent:#9bb8ff; --green:#7ee0bd; }
        html, body, [class*="css"] { font-family:'Inter', 'Segoe UI', Arial, sans-serif; }
        .stApp { background: radial-gradient(ellipse at 15% -10%, rgba(89,117,184,.12), transparent 34%), var(--bg); color:var(--ink); }
        [data-testid="stHeader"] { background:rgba(9,11,16,.72); }
        [data-testid="stSidebar"] { background:#0d1118; border-right:1px solid var(--line); }
        [data-testid="stSidebar"] > div:first-child { padding-top:1.5rem; }
        .block-container { max-width:1320px; padding-top:2.4rem; padding-bottom:4rem; }
        h1,h2,h3 { letter-spacing:-.04em; color:var(--ink); }
        h1 { font-weight:800!important; font-size:2.25rem!important; }
        h2 { font-size:1.35rem!important; font-weight:750!important; }
        h3 { font-size:1.02rem!important; font-weight:700!important; }
        p,li,label { color:#c5cedb; }
        .eyebrow { color:#91a8d2; letter-spacing:.13em; font-size:.68rem; font-weight:800; text-transform:uppercase; }
        .muted { color:var(--muted); font-size:.87rem; }
        .brand-lockup { font-size:1.28rem; font-weight:800; letter-spacing:-.055em; color:#f2f6ff; padding:.15rem 0 1.4rem; }
        .brand-lockup span { color:#98b6ff; }
        .brand-mark { display:inline-flex; width:30px; height:30px; align-items:center; justify-content:center; border:1px solid rgba(154,183,255,.35); border-radius:10px; color:#a8c1ff; margin-right:9px; background:linear-gradient(145deg,rgba(99,133,205,.24),rgba(99,133,205,.04)); }
        .hero { padding:1.55rem 1.7rem; border:1px solid var(--line); border-radius:18px; background:linear-gradient(120deg,rgba(30,40,59,.93),rgba(17,21,29,.9)); margin-bottom:1.25rem; }
        .hero h1 { margin:.28rem 0 .38rem; }
        .hero p { margin:0; color:#aab6ca; max-width:720px; }
        .metric-card { padding:1.15rem 1.2rem; border:1px solid var(--line); border-radius:15px; background:linear-gradient(160deg,#151b25,#10141c); min-height:116px; }
        .metric-label { color:#98a4b7; font-size:.78rem; font-weight:650; }
        .metric-value { color:#f0f4fc; font-size:1.9rem; letter-spacing:-.06em; font-weight:800; margin:.32rem 0 .08rem; }
        .metric-foot { color:#7f8a9d; font-size:.7rem; }
        .surface { border:1px solid var(--line); border-radius:16px; background:rgba(17,21,29,.86); padding:1.1rem 1.2rem; }
        .status-pill { display:inline-flex; align-items:center; gap:7px; border:1px solid var(--line); border-radius:999px; padding:5px 10px; color:#b4c1d4; font-size:.72rem; font-weight:650; background:rgba(255,255,255,.025); }
        .status-dot { width:7px; height:7px; border-radius:50%; background:#e5b66e; display:inline-block; }
        .status-dot.ok { background:#70d5ae; box-shadow:0 0 12px rgba(112,213,174,.45); }
        .status-dot.bad { background:#ee7f85; }
        .source-card { border:1px solid var(--line); background:rgba(21,27,37,.72); border-radius:12px; padding:.7rem .85rem; margin:.35rem 0; }
        .source-id { color:#9bb8ff; font-family:'Cascadia Code',Consolas,monospace; font-size:.73rem; }
        .source-name { color:#e1e8f4; font-size:.86rem; font-weight:700; }
        .source-meta { color:#8793a7; font-size:.72rem; }
        .security-note { border-left:3px solid #d7a85e; padding:.65rem .85rem; background:rgba(215,168,94,.07); color:#d8c39e; border-radius:0 9px 9px 0; font-size:.82rem; margin:.55rem 0; }
        .stButton > button { border:1px solid rgba(154,183,255,.26); border-radius:10px; background:#263652; color:#eef3ff; font-weight:700; transition:all .18s ease; }
        .stButton > button:hover { border-color:rgba(154,183,255,.6); background:#30466c; color:#fff; transform:translateY(-1px); }
        .stButton > button[kind="secondary"] { background:#151b25; border-color:var(--line); }
        .stTextInput input, .stTextArea textarea, .stNumberInput input, .stSelectbox div[data-baseweb="select"] { background:#10151e!important; border-color:#293344!important; color:#e8eef8!important; border-radius:10px!important; }
        [data-testid="stFileUploader"] { border:1px dashed rgba(152,182,255,.34); background:rgba(21,28,40,.56); border-radius:14px; padding:.5rem; }
        [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
        [data-testid="stChatMessage"] { background:rgba(20,26,36,.74); border:1px solid var(--line); border-radius:14px; padding:.35rem .7rem; }
        .stAlert { border-radius:12px; }
        hr { border-color:var(--line); }
        footer { visibility:hidden; }
        @media(max-width:700px) { .block-container{padding:1.2rem .9rem 3rem;} h1{font-size:1.8rem!important;} .hero{padding:1.15rem;} }
        </style>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str | int, foot: str) -> None:
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-foot">{foot}</div></div>',
        unsafe_allow_html=True,
    )


def section_heading(eyebrow: str, title: str, subtitle: str | None = None) -> None:
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    if subtitle:
        st.markdown(f'<p class="muted">{subtitle}</p>', unsafe_allow_html=True)
