@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 启动 YVR 助手...
python main.py
pause