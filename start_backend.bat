@echo off
echo 启动多模态AI后端服务...

cd /d "%~dp0backend"

echo 检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo Python未安装或未添加到PATH
    pause
    exit /b 1
)

echo 安装依赖包...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo 依赖包安装失败
    pause
    exit /b 1
)

echo 启动Flask服务器...
python -m app.main
if %errorlevel% neq 0 (
    echo Flask服务器启动失败
    pause
    exit /b 1
)

pause