@echo off
echo Starting COBOL Compiler - Streamlit Web Interface...
echo.

cd /d "%~dp0"

echo Activating Python Environment...
call .venv\Scripts\activate.bat

echo Launching Streamlit Application...
streamlit run streamlit_app.py

echo.
echo Press any key to exit...
pause >nul