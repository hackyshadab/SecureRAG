<div align="center">

#  SecureRAG

### A Local-First RAG Application with Practical AI Security Controls

<p align="center">
<img src="assets/banner.png" alt="SecureRAG Architecture" width="100%" />
</p>

**Private document question-answering · Local Qwen3 inference · Workspace-scoped retrieval**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black)
![ChromaDB](https://img.shields.io/badge/Vector_DB-ChromaDB-6B4FBB)
![Tests](https://img.shields.io/badge/Tests-Pytest-0A9EDC?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

> SecureRAG is an educational and portfolio-oriented application for exploring practical security controls around retrieval-augmented generation. Documents are processed locally, indexed in a persistent ChromaDB collection, and queried through a local Ollama instance running `qwen3:4b`.

## Table of contents

- [Project overview](#project-overview)
- [Key features](#key-features)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Document ingestion flow](#document-ingestion-flow)
- [RAG question-answering flow](#rag-question-answering-flow)
- [Security architecture](#security-architecture)
- [Data flow](#data-flow)
- [Project structure](#project-structure)
- [Installation](#installation)
- [Screenshots](#screenshots)
- [Security controls](#security-controls)
- [Automated testing](#automated-testing)
- [Privacy considerations](#privacy-considerations)
- [Known limitations](#known-limitations)
- [Future improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)

## Project overview

SecureRAG provides a local document library and a chat interface that answers questions using retrieved document chunks. It combines a conventional RAG pipeline with defense-in-depth controls:

1. Upload validation and safe text extraction.
2. Workspace-scoped metadata and vector retrieval.
3. Heuristic prompt-injection detection for queries and uploaded content.
4. Explicit untrusted-context boundaries in the LLM prompt.
5. Sensitive-pattern detection with allow, redact, or block policies.
6. Structured security event logs and offline unit tests.

The original uploaded file bytes are processed in memory and discarded. SecureRAG persists extracted text after the configured sensitive-data policy is applied, together with metadata and vectors. This is a local application design, not a claim that prompt injection or data leakage can be eliminated.

## Key features

| Area | Implementation |
| --- | --- |
| Document library | Multiple PDF, TXT and MD uploads; extension/content checks; size and page limits; duplicate detection; delete and search |
| Ingestion | PyMuPDF text extraction, text cleaning, configurable overlapping chunks, MiniLM embeddings |
| Vector storage | Persistent ChromaDB collection with `workspace_id`, `document_id`, source filename, page and chunk metadata |
| Document QA | Local Qwen3 4B via Ollama; relevance threshold; source references; insufficient-evidence response |
| Prompt-injection defense | Query blocking heuristics, ingestion and retrieval warnings, trusted system prompt, JSON-encoded untrusted context |
| Sensitive data | Detection for common key/token/password/email/phone patterns; configurable allow/redact/block policy |
| Access isolation | Server-side ownership checks plus mandatory Chroma workspace filters and metadata re-validation |
| Audit | SQLite security events, JSONL security log and application log; no raw document content in security events |
| UI | Dark Streamlit dashboard, library, chat, security center and settings |

## Technology stack

| Component | Technology |
| --- | --- |
| Language | Python 3.10–3.12 recommended |
| UI | Streamlit + custom CSS |
| LLM inference | Ollama · `qwen3:4b` |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector database | ChromaDB persistent client |
| Document extraction | PyMuPDF; UTF-8 file handling |
| Metadata and audit | SQLite + Python logging / JSONL |
| Tests | Pytest; fake embedding, vector and LLM adapters for offline coverage |

## Architecture

The UI calls application services; services enforce security and ownership before invoking retrieval or local model inference. ChromaDB and Ollama are local components.

```mermaid
flowchart LR
    U[User] --> UI[Streamlit UI]
    UI --> APP[Application Services]
    APP --> SEC[Security Layer]
    SEC --> RET[Workspace-aware Retrieval]
    RET --> VDB[(ChromaDB)]
    RET --> CTX[Untrusted Context Guard]
    CTX --> LLM[Ollama / Qwen3 4B]
    LLM --> UI
    APP --> META[(SQLite Metadata)]
    SEC --> AUDIT[(Security Events / Logs)]
    APP --> EMB[MiniLM Embeddings]
    EMB --> VDB
```

### Component diagram

```mermaid
flowchart TB
    subgraph UI[ui/ · Presentation]
      DASH[dashboard.py]
      DOCUI[documents.py]
      CHAT[chat.py]
      SECUI[security_center.py]
      SETUI[settings.py]
      STYLE[styles.py]
    end
    subgraph SERVICES[services/ · Application services]
      FACTORY[factory.py]
      DOCS[document_service.py]
      META[metadata_store.py]
    end
    subgraph CORE[core/ · RAG components]
      LOADER[document_loader.py]
      CHUNK[text_chunker.py]
      EMBED[embeddings.py]
      VEC[vector_store.py]
      RETRIEVE[retriever.py]
      RAG[rag_pipeline.py]
      OLLAMA[llm_client.py]
    end
    subgraph SECURITY[security/ · Controls]
      INJECT[prompt_injection.py]
      CONTEXT[context_guard.py]
      SENSITIVE[sensitive_data.py]
      ACCESS[access_control.py]
      LOGGER[security_logger.py]
    end
    UI --> SERVICES
    FACTORY --> DOCS
    DOCS --> LOADER --> CHUNK --> EMBED --> VEC
    DOCS --> META
    DOCS --> INJECT
    DOCS --> SENSITIVE
    RETRIEVE --> VEC
    RETRIEVE --> ACCESS
    RAG --> RETRIEVE
    RAG --> INJECT
    RAG --> SENSITIVE
    RAG --> CONTEXT --> OLLAMA
    SECURITY --> LOGGER
    ACCESS --> META
```

## Document ingestion flow

```mermaid
flowchart TD
    A[Upload PDF / TXT / MD] --> B[Extension, size and signature validation]
    B --> C[Extract text in memory]
    C --> D[Prompt-injection and sensitive-pattern scans]
    D --> E{Sensitive-data policy}
    E -->|Block| X[Reject upload and log event]
    E -->|Redact or Allow| F[Clean text and preserve page metadata]
    F --> G[Chunk with configurable overlap]
    G --> H[MiniLM embedding generation]
    H --> I[(Persistent ChromaDB)]
    I --> J[(SQLite document metadata)]
```

## RAG question-answering flow

```mermaid
flowchart TD
    A[User question] --> B[Prompt-injection scan]
    B --> C{Suspicious query?}
    C -->|Yes| X[Block and log]
    C -->|No| D[Sensitive-data policy]
    D --> E[Embed question locally]
    E --> F[Chroma query with workspace filter]
    F --> G[Backend ownership re-validation]
    G --> H[Relevance threshold]
    H --> I[Context Guard: JSON-encoded untrusted source data]
    I --> J[Local Ollama / Qwen3]
    J --> K[Validate source ID references]
    K --> L[Answer + retrieved source references]
```

## Security architecture

```mermaid
flowchart LR
    INPUT[Input Validation] --> PI[Prompt Injection Detection]
    PI --> SENSITIVE[Sensitive Data Checks]
    SENSITIVE --> ACCESS[Workspace Access Control]
    ACCESS --> CONTEXT[Untrusted Context Handling]
    CONTEXT --> LOG[Security Event Logging]
    LOG --> STORE[(SQLite + JSONL)]
```

## Data flow

```mermaid
flowchart TB
    FILE[Local upload bytes] --> PARSE[PyMuPDF / UTF-8 parser]
    PARSE --> POLICY[Sensitive policy and sanitization]
    POLICY --> TEXT[Sanitized extracted text file]
    TEXT --> CHUNK[Text chunks]
    CHUNK --> EMB[Local MiniLM vectors]
    EMB --> CHROMA[(ChromaDB persistent collection)]
    META[SQLite: workspace, filename, digest, status, path] --- CHROMA
    QUESTION[Question] --> QEMB[Local query embedding]
    QEMB --> CHROMA
    CHROMA --> RET[Workspace-filtered retrieved chunks]
    RET --> GUARD[Untrusted context envelope]
    GUARD --> OLLAMA[Loopback Ollama API]
    OLLAMA --> ANSWER[Answer and known source IDs]
```

## Project structure

```text
SecureRAG/
├── app.py
├── requirements.txt
├── README.md
├── SETUP.md
├── LICENSE
├── .env.example
├── .gitignore
├── config/
│   ├── settings.py
│   └── security_config.py
├── core/
│   ├── document_loader.py
│   ├── text_chunker.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── rag_pipeline.py
│   └── llm_client.py
├── security/
│   ├── prompt_injection.py
│   ├── context_guard.py
│   ├── sensitive_data.py
│   ├── access_control.py
│   └── security_logger.py
├── services/
│   ├── factory.py
│   ├── document_service.py
│   └── metadata_store.py
├── ui/
│   ├── dashboard.py
│   ├── documents.py
│   ├── chat.py
│   ├── security_center.py
│   └── settings.py
├── utils/
├── tests/
├── docs/
├── scripts/
├── sample_documents/
├── data/                 # runtime data; excluded from Git and ZIP
├── assets/
└── screenshots/          # add local screenshots here
```

## Installation

See **[SETUP.md](SETUP.md)** for the complete Windows, Linux and macOS instructions. The quick path is:

```bash
python -m venv .venv
# Activate the environment first, then:
pip install -r requirements.txt
ollama pull qwen3:4b
streamlit run app.py
```

The first embedding-model initialization may download `all-MiniLM-L6-v2` from its model host when `EMBEDDING_DOWNLOAD_ENABLED=true`. After that initial download, embedding inference runs locally. Document content is not sent to the model host; only the model artifacts are downloaded. Ollama is restricted to loopback URLs by configuration validation. The Chroma collection records the embedding model name and refuses an incompatible model change; create a fresh data directory and re-upload documents to re-index with a different embedding model.

## Screenshots

Explore the SecureRAG application through its core interfaces. Each panel demonstrates a different part of the local-first RAG workflow and its security controls.

### 1. Overview Dashboard

The central dashboard provides an overview of the SecureRAG workspace, document library and application status.

![SecureRAG Overview Dashboard](screenshots/1st.png)

### 2. Document Library

Upload, manage, search and remove PDF, TXT and Markdown documents. Uploaded files pass through validation, text extraction and configured security checks before indexing.

![SecureRAG Document Library](screenshots/2nd.png)

### 3. AI Chat & Source References

Ask questions about uploaded documents and receive AI-generated answers powered by local Qwen3 inference. Retrieved source references help identify the documents used to construct an answer.

![SecureRAG AI Chat](screenshots/3rd.png)

### 4. Security Center

Monitor security events, suspicious prompt patterns, sensitive-data detections and access-control activity through a centralized security interface.

![SecureRAG Security Center](screenshots/4rd.png)

### 5. Application Settings

Configure workspace behavior, sensitive-data handling policies, embedding and retrieval parameters, and other application-level settings.

![SecureRAG Settings](screenshots/5th.png)

## Security controls

- File extension, actual PDF signature, UTF-8 validity and upload size are checked before extraction.
- PDF parsing is bounded by a configurable page limit.
- Original upload bytes are not stored. The processed text file contains extracted content after the selected sensitive-data policy is applied.
- Workspace IDs are validated before backend operations. Metadata reads/deletes require both document ID and workspace ID.
- Vector queries always include a workspace filter. Results are independently re-validated against SQLite ownership metadata before they reach the LLM.
- Suspicious query patterns are blocked; suspicious uploaded/retrieved text is logged and treated as untrusted data.
- The LLM receives an explicit system trust boundary and JSON-encoded document context. Retrieved text is never executed.
- Sensitive values can be allowed, redacted or used to block ingestion/query processing. Additional category-to-regex patterns are configurable in Settings.
- Logs retain allow-listed event metadata, not document text or matched secret values.
- The Ollama client rejects non-loopback hosts to avoid sending documents to a remote inference endpoint.

**Important:** These controls are layered mitigations, not a formal security proof. Heuristic prompt-injection detection can miss attacks and can produce false positives. A model can still misinterpret malicious text. Do not use this portfolio application for regulated or highly sensitive production data without a formal threat model, independent security review, hardened authentication, backups, encryption-at-rest policy and operational controls.

## Automated testing

Tests are designed to run offline and use fake adapters for embeddings, Chroma and LLM generation where appropriate.

```bash
pytest -q
python -m compileall -q .
```

Coverage includes file validation, PDF extraction, chunk provenance, embedding adapter behavior, Chroma workspace filters, RAG response source validation, prompt-injection detection, context escaping, sensitive-data scanning/redaction, access isolation and security logging. See [docs/TESTING.md](docs/TESTING.md).

## Privacy considerations

- Inference requests go to `http://127.0.0.1:11434` by default.
- Document parsing and text embeddings run locally after required Python packages/model weights are installed.
- A first-time Sentence Transformers model download requires internet access to retrieve public model files. No document text is uploaded as part of this download.
- The Streamlit app disables usage-stat collection and does not load remote fonts or JavaScript assets.
- Data is stored under `data/` (or `SECURERAG_DATA_DIR`). Protect this directory with operating-system permissions and disk encryption where appropriate.
- By default each Streamlit session receives a random workspace capability. Set `SECURERAG_WORKSPACE_ID` to a private random token when you want a stable single-user local workspace across sessions. Do not share this token.

## Known limitations

1. Prompt-injection checks are regex heuristics; they are not semantic detection and do not guarantee defense.
2. SecureRAG has no login or multi-user identity provider. Session workspace tokens separate workspace data in the backend, but this is not a hardened shared-host authentication design.
3. A random workspace created for a browser session may not be recoverable after that session expires. Configure a private `SECURERAG_WORKSPACE_ID` for a stable local single-user workspace.
4. Text extraction does not OCR scanned PDFs or images. PDF pages with no embedded text are not searchable.
5. Sensitive-pattern matching is incomplete and may miss proprietary identifiers or unusual secret formats. Add custom patterns to `config/security_config.py` for your environment.
6. Redaction is pattern-based. It can miss secrets, redact benign strings, and cannot guarantee de-identification.
7. Model answers can still be wrong. The app filters unknown citation labels and shows actual retrieved sources, but it does not prove every generated sentence is entailed by a source.
8. Streaming output is intentionally not enabled; responses are returned after local generation completes.
9. Browser session history is in Streamlit session state and is not persisted as a chat transcript.
10. The application has not undergone a third-party penetration test or production deployment review.

## Future improvements

- Add local password-based workspace login with secure password hashing and CSRF/session hardening.
- Add OCR for scanned PDFs with explicit opt-in local OCR dependencies.
- Add semantic and classifier-assisted prompt-injection detection, evaluated against a documented red-team corpus.
- Add retrieval evaluation, groundedness checks and document-level citation spans.
- Add encryption-at-rest options and secure key management for persistent data.
- Add exportable audit reports and configurable retention policies.
- Add support for per-document access groups and role-based authorization.

## Contributing

1. Open an issue describing the change and threat-model impact.
2. Keep document content and secrets out of fixtures, logs and commits.
3. Add focused unit tests for new security-sensitive behavior.
4. Run `pytest -q` and `python -m compileall -q .` before opening a pull request.
5. Update architecture and security documentation when data flows or trust boundaries change.

## License

Released under the MIT License. See [LICENSE](LICENSE).
