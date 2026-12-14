#!/usr/bin/env bash
set -euo pipefail
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/check_environment.py || true
printf '\nNext: install Ollama, run `ollama pull qwen3:4b`, then `streamlit run app.py`.\n'
