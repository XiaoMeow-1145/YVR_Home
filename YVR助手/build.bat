@echo off
chcp 65001 >nul
echo ============================================
echo    YVR 助手 - 打包构建脚本
echo ============================================
echo.

REM 检查 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

echo [1/4] 安装依赖...
pip install -r requirements.txt
pip install pyinstaller

echo.
echo [2/4] 清理旧构建...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del /q "*.spec"

echo.
echo [3/4] 开始打包...
pyinstaller --noconfirm ^
    --name="YVR助手" ^
    --windowed ^
    --icon=NONE ^
    --add-data="adb;adb" ^
    --add-data="core;core" ^
    --add-data="ui;ui" ^
    --hidden-import=customtkinter ^
    --hidden-import=PIL ^
    --hidden-import=darkdetect ^
    --hidden-import=packaging ^
    --collect-all=customtkinter ^
    main.py

if %errorlevel% neq 0 (
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo [4/4] 打包完成!
echo.
echo 输出目录: dist\YVR助手\
echo 可执行文件: dist\YVR助手\YVR助手.exe
echo.
echo 可以将整个 dist\YVR助手 文件夹分发给用户。
echo ============================================
pause