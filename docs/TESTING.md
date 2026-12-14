# SecureRAG Test Plan

## Offline tests

Run from the project root with the project environment activated:

```bash
pytest -q
python -m compileall -q .
```

The unit suite avoids paid APIs and live model calls. It uses fake model/vector/LLM adapters for deterministic tests.

## Test coverage map

| Test module | Areas covered |
| --- | --- |
| `test_documents.py` | Extension/content mismatch, UTF-8, empty/oversize/binary input, PDF extraction and bounds, filename normalization |
| `test_chunking.py` | Chunk size, overlap, page provenance, invalid configuration |
| `test_embeddings.py` | Embedding adapter output shape and query path using a fake local model |
| `test_vector_store.py` | Chroma adapter metadata, workspace filter, scoped deletion and heartbeat using a fake client |
| `test_rag.py` | Retrieval, relevance threshold, no-evidence behavior, source IDs, injection block, sensitive query policy |
| `test_prompt_injection.py` | Heuristic detection and untrusted-context serialization |
| `test_sensitive_data.py` | Pattern categories, redaction and configurable patterns |
| `test_access_control.py` | Workspace validation, document ownership and retrieval defense in depth |
| `test_document_service.py` | Sanitized ingestion, duplicate detection, sensitive block, document deletion and event logging |
| `test_logging.py` | SQLite and JSONL event persistence; sensitive values are not logged |
| `test_llm_client.py` | Loopback-only Ollama URL validation |
| `test_settings.py` | Settings validation and persistence |

## Live integration checks

These require installed application dependencies and local model assets; they are not part of the offline test suite:

1. `python scripts/check_environment.py` — dependency and Ollama reachability report.
2. `ollama list` — verify `qwen3:4b` is installed.
3. `streamlit run app.py` — verify Streamlit starts.
4. Upload a text fixture and a small text-based PDF — verify parsing and Chroma persistence.
5. Ask a question with a known answer — inspect retrieved source filename and page.
6. Restart Streamlit and verify persistent vector/metadata data for a stable workspace.
7. Upload a synthetic prompt-injection sample — verify security event and context warning.
8. Upload a synthetic email/token sample under `redact` and `block` policies — verify configured behavior.
9. Create two isolated workspaces and confirm one cannot retrieve/delete the other's document.

A live integration check must be run on the target computer before describing the app as fully operational there. The offline tests do not prove the correctness or safety of model-generated answers.
