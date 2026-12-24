@echo off
chcp 65001 > nul
cd /d "%~dp0"
start "Aletheion Core Server" cmd /c "cd /d %~dp0\..\.. && python -m uvicorn core_server.main:app --host 127.0.0.1 --port 8080"
timeout /t 2 /nobreak > nul
python app.py
