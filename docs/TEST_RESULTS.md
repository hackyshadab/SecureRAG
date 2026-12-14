# SecureRAG Verification Report

**Verification date:** 14 December 2026 (Asia/Kolkata)  
**Runtime used:** Python 3.13.5, pytest 9.0.2, PyMuPDF 1.26.7, Requests 2.32.5  
**Project environment:** container runtime with network access unavailable

## Results

| Check | Result | Notes |
| --- | --- | --- |
| Offline automated tests | **PASS — 41 passed** | `pytest -q`; fake Ollama, vector and embedding adapters where appropriate |
| Python compilation | **PASS** | `python -m compileall -q .` |
| File parsing tests | **PASS** | Includes generated text-based PDF and malformed/mismatched input cases |
| Access isolation tests | **PASS** | Workspace mismatch and SQLite ownership re-validation |
| Security logging tests | **PASS** | Sensitive values are excluded from structured event output |
| Dependency installation | **NOT VERIFIED** | `pip install -r requirements.txt` could not reach the package index because DNS/network access was unavailable |
| Streamlit startup | **NOT RUN** | Streamlit is not installed in this verification runtime |
| Live ChromaDB persistence | **NOT RUN** | ChromaDB is not installed in this verification runtime |
| Live Sentence Transformers inference | **NOT RUN** | Sentence Transformers is not installed; no model download was possible |
| Live Ollama/Qwen3 integration | **NOT RUN** | No Ollama service is listening at `127.0.0.1:11434` |

## Reproduction

From the project root in an environment with dependencies installed:

```bash
pytest -q
python -m compileall -q .
python scripts/check_environment.py
streamlit run app.py
```

The **PASS** status applies only to the commands that were actually executed above. Live model, database and browser integration checks remain to be run on the target machine after installation.
