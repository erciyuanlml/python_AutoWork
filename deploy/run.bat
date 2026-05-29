@echo off
REM ============================================================
REM  MailAuto Framework — Internal Deployment Launcher
REM  Double-click to use. Edit configs\ before first run.
REM ============================================================
setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
set "PROJECT_DIR=%SCRIPT_DIR%.."

REM --- Check for Python ---
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not on PATH.
    echo         Install Python 3.10+ from https://python.org
    echo         Make sure "Add Python to PATH" is checked during install.
    pause
    exit /b 1
)

REM --- Check for Excel ---
where excel.exe >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Microsoft Excel not found on PATH.
    echo           VBS template filling will not work without Excel Desktop.
    echo.
)

REM --- Check for templates ---
set "TPL_COUNT=0"
for %%f in ("%SCRIPT_DIR%templates\*.xlsx") do set /a TPL_COUNT+=1
for %%f in ("%SCRIPT_DIR%templates\*.xls") do set /a TPL_COUNT+=1
if !TPL_COUNT! equ 0 (
    echo [ERROR] No template files found in deploy\templates\
    echo         Place your .xlsx or .xls template files there.
    pause
    exit /b 1
)
echo [ OK ] Found !TPL_COUNT! template file(s)

REM --- Run launcher ---
echo [ OK ] Starting MailAuto Framework...
echo.
python "%PROJECT_DIR%\examples\demo_parser.py"
echo.
echo Done.
pause
