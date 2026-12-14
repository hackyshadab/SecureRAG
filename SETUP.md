# SecureRAG · Complete Local Setup Guide

This guide installs SecureRAG on a personal Windows, Linux or macOS machine. The recommended setup is Python 3.10–3.12, Ollama with `qwen3:4b`, and a local Sentence Transformers model cache.

## 1. Prerequisites

| Requirement | Purpose |
| --- | --- |
| Python 3.10–3.12 | Runs the Streamlit app, backend and tests |
| Git (optional) | Clone or update the repository |
| Ollama | Local Qwen3 4B inference |
| 8 GB RAM recommended | Practical starting point for the app, model and OS; model memory needs vary by quantization and concurrent load |
| Disk space | Python dependencies, the Qwen3 model, embedding weights and local document/vector data |

Python 3.13 may work as dependencies catch up, but the combination of ML wheels varies by platform. Use a supported Python version if installation fails.

## 2. Get the project

Extract the delivered ZIP archive, then open a terminal in the `SecureRAG` directory. If using Git:

```bash
git clone <your-repository-url>
cd SecureRAG
```

## 3. Install Python

- **Windows:** Install Python 3.11 or 3.12 from the official Python installer. Enable **Add Python to PATH**.
- **Ubuntu/Debian:** Install a supported Python version and venv support using your distribution package manager.
- **macOS:** Install Python 3.11 or 3.12 using the official installer or your preferred package manager.

Verify:

```bash
python --version
```

On some Linux systems use `python3 --version`; on Windows the Python launcher `py -3.11 --version` may be available.

## 4. Create and activate a virtual environment

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If PowerShell blocks activation, use a terminal with an approved execution policy or activate from Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

## 5. Install project dependencies

With the virtual environment active:

```bash
python -m pip install -r requirements.txt
```

This installs Streamlit, ChromaDB, Sentence Transformers, PyMuPDF, Requests, python-dotenv and Pytest. PyTorch is a transitive dependency of Sentence Transformers; the package installer selects a compatible wheel for your Python/platform. For GPU-specific PyTorch builds, follow the official PyTorch installation selector rather than copying a command for a different CUDA version.

## 6. Install and start Ollama

1. Install Ollama from its official download page: <https://ollama.com/download>.
2. Open a new terminal after installation if needed.
3. Pull the requested model:

```bash
ollama pull qwen3:4b
```

4. Start the local Ollama service if it did not start automatically:

```bash
ollama serve
```

5. In another terminal, confirm the model is present:

```bash
ollama list
```

6. Optional smoke test:

```bash
ollama run qwen3:4b
```

Enter a short question, then type `/bye` to exit the interactive session.

SecureRAG connects to `http://127.0.0.1:11434` and rejects non-loopback Ollama URLs. If the service listens on a different local port, update `OLLAMA_BASE_URL` to a loopback address.

## 7. Configure SecureRAG

Copy `.env.example` to `.env`.

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

The defaults already use `qwen3:4b` and `sentence-transformers/all-MiniLM-L6-v2`. Open `.env` to adjust local settings if necessary:

```dotenv
SECURERAG_DATA_DIR=./data
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3:4b
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DOWNLOAD_ENABLED=true
CHUNK_SIZE=900
CHUNK_OVERLAP=120
RETRIEVAL_TOP_K=5
SENSITIVE_POLICY=redact
PROMPT_SENSITIVITY=medium
# Optional custom identifier patterns as JSON:
# EXTRA_SENSITIVE_PATTERNS_JSON={"internal_ticket":"TICKET-[0-9]{6}"}
```

The app loads `.env` values, then applies recognized settings. Environment variables take precedence over `config/local_settings.json`. Settings saved in the Settings page are written to `config/local_settings.json` and apply after rerun. Chunk-size/overlap changes apply to documents ingested after the change; existing chunks are not silently rebuilt. Changing the embedding model is guarded by Chroma metadata: use the existing model or choose a fresh data directory and re-upload documents to rebuild the index.

### Stable local workspace (optional)

By default, each Streamlit browser session receives a fresh random workspace capability. For a stable **single-user local installation** across browser sessions, generate a private token and add it to `.env`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(24))"
```

Set the output as `SECURERAG_WORKSPACE_ID`. Keep it private. Anyone who can use the same configured workspace context can access its documents. This is not a replacement for authentication on a shared server.

## 8. Initialize the embedding model

On the first document ingestion or chat retrieval, Sentence Transformers initializes the configured MiniLM model. With `EMBEDDING_DOWNLOAD_ENABLED=true`, the model is downloaded and cached locally if it is not already present.

- The initial model-weight download requires internet access.
- Document content is not uploaded to the model host.
- After the weights are cached, set `EMBEDDING_DOWNLOAD_ENABLED=false` to require offline local loading.
- If using offline mode before the model is cached, initialization fails with an explicit missing-cache message.

You can also initialize the model by running this from the project environment:

```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

## 9. Check your environment

```bash
python scripts/check_environment.py
```

The script checks Python modules and whether the local Ollama API is reachable. It does not download the model or modify your system.

## 10. Run SecureRAG

Make sure Ollama is running and the model has been pulled. From the SecureRAG project directory:

```bash
streamlit run app.py
```

Streamlit prints a local address, usually `http://localhost:8501`. Open it in your browser.

### First-use walkthrough

1. Open **Documents** and upload one of the safe sample files in `sample_documents/`.
2. Click **Process selected documents**. The first embedding call may initialize or download MiniLM weights.
3. Open **AI Chat** and ask a question answered in the sample file.
4. Check the source filename and page reference displayed with the answer.
5. Open **Security Center** to inspect real recorded events.
6. Open **Settings** to change chunk size, overlap, retrieval count, sensitive-data policy or model configuration.

## 11. Run automated tests

The offline test suite uses mocks/fakes for Ollama, ChromaDB and embeddings where practical. It does not require Ollama to be running and does not download model weights.

```bash
pytest -q
python -m compileall -q .
```

For a verbose test list:

```bash
pytest -v
```

For coverage reporting (optional):

```bash
python -m pip install pytest-cov
pytest --cov=core --cov=security --cov=services --cov-report=term-missing
```

## 12. Data storage locations

By default, runtime data is stored under `data/`:

| Path | Contents |
| --- | --- |
| `data/metadata.sqlite3` | Document metadata, workspace ownership and security events |
| `data/documents/<workspace-hash>/` | Sanitized extracted text only; original upload bytes are discarded |
| `data/chroma_db/` | Persistent ChromaDB collection and vector index files |
| `data/logs/application.log` | Application runtime log |
| `data/logs/security_events.jsonl` | Structured security events; no full document text or matched secret values |

Set `SECURERAG_DATA_DIR` or change **Settings → Local data directory** to use another local path. Changing the path does not migrate data. Stop the app and copy the full data directory yourself if you intend to migrate a workspace.

## 13. Reset local data

**This permanently deletes local metadata, vectors, extracted documents and logs. Back up first. Stop Streamlit before resetting.**

### Windows PowerShell

```powershell
Remove-Item -Recurse -Force .\data
New-Item -ItemType Directory -Force .\data\documents, .\data\chroma_db, .\data\logs | Out-Null
```

### Linux / macOS

```bash
rm -rf ./data
mkdir -p ./data/documents ./data/chroma_db ./data/logs
```

This does not remove Ollama model weights or the Sentence Transformers cache. To clear those caches, use the respective tool's own model/cache management process.

## 14. Troubleshooting

| Symptom | What to check |
| --- | --- |
| `ModuleNotFoundError` | Confirm `.venv` is active, then rerun `pip install -r requirements.txt`. |
| ChromaDB startup error | Confirm its version installed correctly and that the configured data directory is writable. Remove a corrupt local Chroma directory only after backing it up. |
| Ollama shows Offline | Start `ollama serve`; verify `ollama list`; confirm `OLLAMA_BASE_URL` uses `127.0.0.1` and the expected port. |
| Model not found | Run `ollama pull qwen3:4b` and verify the exact tag with `ollama list`. |
| Embedding model unavailable in offline mode | Set `EMBEDDING_DOWNLOAD_ENABLED=true` while online for the initial download, then switch it off. |
| Slow first document upload | The first model initialization can take time; later embedding calls reuse the in-process model. |
| PDF uploads but no text is found | The PDF may be scanned/image-only. OCR is not included in this version. |
| File rejected | Check that it is a real PDF, UTF-8 TXT/MD, under the configured size limit, and not encrypted. |
| No answer or no sources | Confirm a document is marked Processed; rephrase the question; check retrieval threshold and whether the fact is present in the document. |
| `AccessDenied` after browser session reset | The default session workspace capability may have changed. Configure a private `SECURERAG_WORKSPACE_ID` for a stable local workspace. |
| Port 8501 is occupied | Run `streamlit run app.py --server.port 8502`. |

## 15. Safe operating guidance

Use synthetic or non-sensitive sample documents for demonstrations. Do not assume pattern-based redaction is complete. Restrict OS access to `data/`, keep workspace tokens private, and do not expose the Streamlit port to an untrusted network. The application has not been security-certified for production use.
