# SecureRAG Architecture Notes

## Runtime boundaries

- **Presentation:** Streamlit pages in `ui/` render only; ingestion and access decisions stay in backend services.
- **Application services:** `DocumentService` coordinates validation, extraction, scanning, chunking, embedding, indexing, metadata and deletion.
- **RAG core:** the query pipeline scans the question, embeds it locally, retrieves workspace-scoped chunks, re-checks ownership, constructs untrusted context and calls the local Ollama API.
- **Persistence:** SQLite stores authoritative document/workspace ownership and audit events. ChromaDB stores vectors and source metadata. Extracted text is stored under a hash of the workspace identifier.
- **Model boundary:** Ollama is required to be loopback-only. The embedding model runs inside the Python process after local initialization.

## Workspace model

A workspace identifier is a random high-entropy capability string. It is passed to backend methods and stored in document and vector metadata. The identifier is validated before backend operations. Document management queries include both document ID and workspace ID. Retrieval always sends a ChromaDB `where` filter and then validates every returned document ID against SQLite. This is defense in depth against mistakes or stale vector metadata.

This capability model is appropriate for an isolated local demo, not a shared multi-user deployment. SecureRAG does not include an identity provider, login flow, browser cookie hardening, CSRF controls or administrator role model. A stable identifier placed in `.env` is for a single-user local workspace only.

## Ingestion consistency

The service creates a sanitized extracted-text file and a metadata record, then adds vectors and marks the record `processed`. If a later operation fails, it attempts to delete vectors, metadata and the extracted-text file. SQLite and ChromaDB do not share a transaction, so this is compensating cleanup rather than a distributed atomic transaction.

## Content lifecycle

1. Upload bytes are received in memory by Streamlit.
2. Type, size, signature and encoding are checked.
3. PDF or UTF-8 text is extracted.
4. Sensitive values are blocked or redacted according to policy.
5. Prompt-injection findings are logged as signals; the text remains untrusted.
6. Only the sanitized extracted text is persisted and chunked.
7. Chunk embeddings and document metadata are stored locally.

## Failure handling

The UI displays errors at the user boundary. Services raise typed errors for duplicate files, sensitive-content policy blocks and unauthorized access. Ollama and model initialization failures are converted into actionable runtime errors. The app does not silently switch to a cloud service or another LLM.
