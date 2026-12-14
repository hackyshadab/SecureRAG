"""Settings UI. Saved values are persisted and loaded by the app on rerun."""
import json
import streamlit as st
from config.settings import save_local_settings


def render(settings) -> None:
    st.markdown('<div class="eyebrow">LOCAL CONFIGURATION</div>', unsafe_allow_html=True)
    st.title("Settings")
    st.markdown('<p class="muted">Changes are written to config/local_settings.json and applied after the app reloads. Environment variables take precedence.</p>', unsafe_allow_html=True)
    with st.form("settings_form"):
        st.subheader("Local model runtime")
        ollama_url = st.text_input("Ollama URL (loopback only)", value=settings.ollama_base_url)
        ollama_model = st.text_input("Ollama model", value=settings.ollama_model)
        embedding_model = st.text_input("Embedding model", value=settings.embedding_model)
        embedding_download = st.checkbox("Allow initial embedding-model download", value=settings.embedding_download_enabled)
        st.divider()
        st.subheader("Retrieval configuration")
        c1, c2 = st.columns(2)
        with c1:
            chunk_size = st.number_input("Chunk size (characters)", min_value=200, max_value=5000, value=settings.chunk_size, step=100)
            chunk_overlap = st.number_input("Chunk overlap", min_value=0, max_value=4999, value=settings.chunk_overlap, step=20)
        with c2:
            top_k = st.number_input("Retrieved chunks (top-k)", min_value=1, max_value=20, value=settings.retrieval_top_k)
            distance = st.slider("Maximum cosine distance", min_value=0.2, max_value=2.0, value=float(settings.retrieval_distance_threshold), step=0.05)
        st.divider()
        st.subheader("Security controls")
        sensitive_policy = st.selectbox("Sensitive-data policy", ["redact", "block", "allow"], index=["redact", "block", "allow"].index(settings.sensitive_policy))
        extra_patterns_text = st.text_area(
            "Additional sensitive identifiers (JSON category → regex)",
            value=json.dumps(settings.extra_sensitive_patterns, indent=2),
            height=110,
            help='Example: {"internal_ticket": "TICKET-[0-9]{6}"}. Patterns are applied during ingestion and retrieval.',
        )
        prompt_sensitivity = st.select_slider("Prompt-injection heuristic sensitivity", options=["low", "medium", "high"], value=settings.prompt_sensitivity)
        max_file_mb = st.number_input("Maximum upload size per file (MB)", min_value=1, max_value=100, value=settings.max_file_mb)
        st.divider()
        data_dir = st.text_input("Local data directory", value=str(settings.data_dir))
        submitted = st.form_submit_button("Save settings", type="primary")
        if submitted:
            try:
                extra_patterns = json.loads(extra_patterns_text or "{}")
                if not isinstance(extra_patterns, dict):
                    raise ValueError("Additional sensitive identifiers must be a JSON object")
            except (json.JSONDecodeError, ValueError) as exc:
                st.error(f"Invalid custom pattern JSON: {exc}")
                return
            values = {
                "ollama_base_url": ollama_url, "ollama_model": ollama_model,
                "embedding_model": embedding_model, "embedding_download_enabled": embedding_download,
                "chunk_size": int(chunk_size), "chunk_overlap": int(chunk_overlap),
                "retrieval_top_k": int(top_k), "retrieval_distance_threshold": float(distance),
                "sensitive_policy": sensitive_policy, "extra_sensitive_patterns": extra_patterns,
                "prompt_sensitivity": prompt_sensitivity,
                "max_file_mb": int(max_file_mb), "data_dir": data_dir,
            }
            try:
                path = save_local_settings(values)
                st.success(f"Settings saved to {path}. Reloading application…")
                st.session_state.pop("services", None)
                st.rerun()
            except Exception as exc:
                st.error(f"Settings were not saved: {exc}")
    st.caption("Storage note: changing the data directory points the app at a different local metadata database, document store, Chroma collection and logs. Existing data is not moved automatically.")
