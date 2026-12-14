"""Workspace overview dashboard."""
import streamlit as st
from ui.styles import metric_card, section_heading


def render(services, workspace_id: str) -> None:
    stats = services.metadata_store.dashboard_stats(workspace_id)
    ollama_ok = services.llm.is_available()
    chroma_ok = services.vector_store.heartbeat()
    st.markdown(
        '<div class="hero"><div class="eyebrow">LOCAL AI SECURITY WORKSPACE</div>'
        '<h1>Your documents. Your model. Your perimeter.</h1>'
        '<p>Search private knowledge with local retrieval and layered safeguards against untrusted document instructions.</p></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(4)
    values = [
        ("DOCUMENTS", stats["documents"], "Uploaded to this workspace"),
        ("PROCESSED", stats["processed"], "Ready for retrieval"),
        ("INDEXED CHUNKS", stats["chunks"], "Persisted in ChromaDB"),
        ("SECURITY EVENTS", stats["security_events"], "Recorded for this workspace"),
    ]
    for column, (label, value, foot) in zip(cols, values):
        with column:
            metric_card(label, value, foot)
    st.write("")
    left, right = st.columns([1.35, 1])
    with left:
        st.markdown('<div class="surface">', unsafe_allow_html=True)
        st.subheader("System health")
        st.markdown(
            f'<div class="status-pill"><span class="status-dot {"ok" if ollama_ok else "bad"}"></span>Ollama · {"Connected" if ollama_ok else "Offline"}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="status-pill"><span class="status-dot {"ok" if chroma_ok else "bad"}"></span>ChromaDB · {"Persistent store ready" if chroma_ok else "Unavailable"}</div>',
            unsafe_allow_html=True,
        )
        st.caption(f"Model: {services.settings.ollama_model}  ·  Embeddings: {services.settings.embedding_model}")
        st.caption(f"Data directory: {services.settings.data_dir}")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="surface">', unsafe_allow_html=True)
        st.subheader("Security posture")
        st.write("**Sensitive data policy**")
        st.write(services.settings.sensitive_policy.title())
        st.write("**Prompt detection sensitivity**")
        st.write(services.settings.prompt_sensitivity.title())
        st.caption("Heuristic detection is best-effort. It does not guarantee prompt-injection prevention.")
        st.markdown('</div>', unsafe_allow_html=True)
    st.write("")
    if stats["documents"] == 0:
        st.info("Your workspace is empty. Open **Documents** to add a PDF, TXT, or Markdown file and start asking questions.")
    else:
        st.markdown("#### Suggested next step")
        st.write("Ask a focused question in **AI Chat**. SecureRAG will show the retrieved source references beside the answer.")
