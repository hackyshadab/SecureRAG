@echo off
setlocal
py -3 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts\check_environment.py
if errorlevel 1 echo Some optional dependencies or Ollama are not available yet.
echo.
echo Next: install Ollama, run ollama pull qwen3:4b, then streamlit run app.py
endlocal
