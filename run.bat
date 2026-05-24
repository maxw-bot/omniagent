@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo ============================================
echo   OmniAgent — 多模型协同智能代理平台
echo ============================================
echo.
echo [1/2] 检查依赖...
python -c "import openai, rich, chromadb" 2>nul
if %errorlevel% neq 0 (
    echo 正在安装依赖...
    pip install -r requirements.txt -q
)
echo.
echo [2/2] 启动...
echo.
python main.py
pause
