"""SecureRAG Streamlit entry point."""
from __future__ import annotations

import logging
import os
import secrets
import streamlit as st

from config.settings import load_settings
from services.factory import build_services
from ui import chat, dashboard, documents, security_center, settings as settings_page
from ui.styles import apply_styles
from utils.helpers import ensure_data_directories

st.set_page_config(
    page_title="SecureRAG · Local AI Security",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:
    app_settings = load_settings()
    ensure_data_directories(app_settings.data_dir)
    logging.basicConfig(
        filename=str(app_settings.logs_dir / "application.log"),
        level=getattr(logging, app_settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
except Exception as exc:
    st.error(f"Configuration error: {exc}")
    st.stop()

apply_styles()

if "workspace_id" not in st.session_state:
    # Optional stable token is intended only for a single-user local installation.
    st.session_state.workspace_id = os.getenv("SECURERAG_WORKSPACE_ID") or secrets.token_urlsafe(24)
workspace_id = st.session_state.workspace_id

if "services" not in st.session_state:
    try:
        with st.spinner("Initializing local vector database and application services…"):
            st.session_state.services = build_services(app_settings, workspace_id)
    except Exception as exc:
        logging.getLogger("securerag.app").error("initialization_failed error_type=%s", type(exc).__name__)
        st.error(f"SecureRAG could not initialize: {exc}")
        st.markdown("""
        **Check the local setup**
        1. Activate the project virtual environment.
        2. Run `pip install -r requirements.txt`.
        3. Review `SETUP.md` and verify the configured data directory is writable.
        4. Restart with `streamlit run app.py`.
        """)
        st.stop()
services = st.session_state.services

with st.sidebar:
    st.markdown('<div class="brand-lockup"><span class="brand-mark">◈</span>Secure<span>RAG</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">PRIVATE KNOWLEDGE SYSTEM</div>', unsafe_allow_html=True)
    page = st.radio(
        "Navigation",
        ["Overview", "Documents", "AI Chat", "Security Center", "Settings"],
        label_visibility="collapsed",
        format_func=lambda value: {
            "Overview": "◫   Overview",
            "Documents": "▤   Documents",
            "AI Chat": "✳   AI Chat",
            "Security Center": "⬡   Security Center",
            "Settings": "⚙   Settings",
        }[value],
    )
    st.divider()
    st.caption("LOCAL-FIRST · ON-DEVICE INFERENCE")
    st.caption(f"Workspace · …{workspace_id[-6:]}")
    st.caption(f"Model · {services.settings.ollama_model}")
    if st.button("Refresh system status", use_container_width=True):
        st.rerun()

if page == "Overview":
    dashboard.render(services, workspace_id)
elif page == "Documents":
    documents.render(services, workspace_id)
elif page == "AI Chat":
    chat.render(services, workspace_id)
elif page == "Security Center":
    security_center.render(services, workspace_id)
else:
    settings_page.render(services.settings)

st.caption("SecureRAG is a local portfolio project. Heuristic security checks reduce risk but do not guarantee prevention of prompt injection or data disclosure.")
