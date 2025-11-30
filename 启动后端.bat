@echo off
chcp 65001 >nul
echo 启动后端服务...
cd /d %~dp0backend
call venv\Scripts\activate.bat
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause






