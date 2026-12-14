"""Document library with real ingestion and deletion actions."""
import logging
import streamlit as st
from utils.helpers import format_timestamp


def render(services, workspace_id: str) -> None:
    st.markdown('<div class="eyebrow">KNOWLEDGE BASE</div>', unsafe_allow_html=True)
    st.title("Document library")
    st.markdown('<p class="muted">Upload PDF, TXT or Markdown files. Original uploads are processed in memory; only sanitized extracted text is persisted.</p>', unsafe_allow_html=True)
    uploads = st.file_uploader(
        "Drop documents here or browse files",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
        help=f"Maximum file size: {services.settings.max_file_mb} MB per file. Supported formats: PDF, TXT and MD.",
    )
    if uploads and st.button("Process selected documents", type="primary", key="ingest_docs"):
        for upload in uploads:
            try:
                with st.spinner(f"Processing {upload.name}…"):
                    document = services.document_service.ingest(workspace_id, upload.name, upload.getvalue())
                st.success(f"{upload.name} indexed · {document['chunks']} chunks")
            except Exception as exc:
                # Log a safe error category only; never log uploaded bytes or extracted text.
                logging.getLogger("securerag.app").warning(
                    "document_ingestion_failed filename=%s error_type=%s", upload.name, type(exc).__name__
                )
                st.error(f"Could not process {upload.name}: {exc}")
        st.rerun()

    st.divider()
    filter_cols = st.columns([3, 1, 1])
    with filter_cols[0]:
        search = st.text_input("Search document names", placeholder="Filter your library…")
    with filter_cols[1]:
        type_filter = st.selectbox("File type", ["All types", "PDF", "TXT", "MD"])
    with filter_cols[2]:
        status_filter = st.selectbox("Status", ["All statuses", "Processed", "Processing", "Failed"])
    documents = services.metadata_store.list_documents(workspace_id, search)
    if type_filter != "All types":
        documents = [document for document in documents if document["file_type"].upper() == type_filter]
    if status_filter != "All statuses":
        documents = [document for document in documents if document["status"].lower() == status_filter.lower()]
    st.markdown(f"#### Your files · {len(documents)}")
    if not documents:
        st.markdown('<div class="surface"><strong>No documents found</strong><p class="muted">Uploaded files will appear here after successful processing.</p></div>', unsafe_allow_html=True)
        return
    for document in documents:
        with st.container(border=True):
            left, middle, right = st.columns([4, 2, 1])
            with left:
                st.markdown(f"**{document['filename']}**")
                st.caption(f"{document['file_type'].upper()} · Added {format_timestamp(document['created_at'])}")
            with middle:
                status = document["status"].title()
                st.caption(f"Status: {status}")
                st.caption(f"{document['chunks']} indexed chunks")
            with right:
                if st.button("Delete", key=f"delete_{document['id']}", type="secondary"):
                    try:
                        services.document_service.delete(workspace_id, document["id"])
                        st.toast(f"Deleted {document['filename']}")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Delete failed: {exc}")
