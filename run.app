@echo off
cd /d "%~dp0"
set "SMTP_HOST=mail.healthvalors.com"
set "SMTP_PORT=465"
set "SMTP_USER=inquiry@healthvalors.com"
set /p "SMTP_PASSWORD=Enter mailbox password: Sep@2026$ "
py "enquiry form.py"
pause