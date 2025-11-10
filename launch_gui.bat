@echo off
echo.
echo ============================================================
echo    COBOL Compiler ^& Decompiler - M.Tech Project
echo ============================================================
echo.
echo Available interfaces:
echo 1. Visual GUI (requires working tkinter)
echo 2. Console GUI (always works)
echo 3. Command Line Interface
echo.

cd /d "%~dp0"

:MENU
set /p choice="Select interface (1/2/3): "

if "%choice%"=="1" goto VISUAL_GUI
if "%choice%"=="2" goto CONSOLE_GUI  
if "%choice%"=="3" goto CLI_HELP
echo Invalid choice. Please enter 1, 2, or 3.
goto MENU

:VISUAL_GUI
echo.
echo Launching Visual GUI...
echo (Note: Requires working tkinter installation)
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" gui_main.py
) else (
    python gui_main.py
)
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ Visual GUI failed to start - likely tkinter issue
    echo 💡 Try option 2 (Console GUI) which always works
    echo.
    pause
)
goto END

:CONSOLE_GUI
echo.
echo Launching Interactive Console GUI...
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" console_gui.py
) else (
    python console_gui.py
)
goto END

:CLI_HELP
echo.
echo Command Line Interface Usage:
echo   python main.py compile input.cob output.load
echo   python main.py decompile input.load output.cob
echo   python main.py verify input.load
echo   python main.py info
echo   python main.py sample
echo.
pause
goto END

:END
echo.
echo Application closed.
pause