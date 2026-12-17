
@echo off
title Healthvalors AI Agent

cd /d "%~dp0"

echo Starting Healthvalors AI Agent...

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    py -m venv .venv
    if errorlevel 1 goto :error
)

"%CD%\.venv\Scripts\python.exe" -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Installing Python dependencies...
    "%CD%\.venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto :error
)

set "SMTP_HOST=mail.healthvalors.com"
set "SMTP_PORT=465"
set "SMTP_USER=inquiry@healthvalors.com"

set /p "SMTP_PASSWORD=Enter mailbox password: "

echo.
echo Starting application...

"%CD%\.venv\Scripts\python.exe" app.py
goto :end

:error
echo Could not prepare the Python environment.
:end
echo.
echo Application stopped or encountered an error.
pause
