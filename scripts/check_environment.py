"""Report local prerequisites without changing the environment."""
from __future__ import annotations

import importlib.util
import platform
import urllib.request

REQUIRED_MODULES = {
    "streamlit": "streamlit",
    "chromadb": "chromadb",
    "sentence_transformers": "sentence-transformers",
    "fitz": "PyMuPDF",
    "requests": "requests",
    "pytest": "pytest",
}


def main() -> int:
    print(f"Python: {platform.python_version()} ({platform.system()})")
    missing = []
    for module, package in REQUIRED_MODULES.items():
        present = importlib.util.find_spec(module) is not None
        print(f"{'[OK]' if present else '[MISSING]'} {package}")
        if not present:
            missing.append(package)
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=2) as response:
            print(f"[OK] Ollama API reachable (HTTP {response.status})")
    except Exception:
        print("[INFO] Ollama API is not reachable at http://127.0.0.1:11434")
    if missing:
        print("\nInstall missing Python packages with: pip install -r requirements.txt")
        return 1
    print("\nPython dependencies are available. Pull qwen3:4b and start Ollama before live chat.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
