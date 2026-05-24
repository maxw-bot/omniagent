@echo off
chcp 65001 >nul
echo ============================================
echo   OmniAgent Platform — 启动中...
echo ============================================

echo.
echo [1/2] 启动后端 (FastAPI)...
start "OmniAgent Backend" cmd /k "cd /d %~dp0backend && uvicorn app.main:app --reload --port 8000"

echo [2/2] 启动前端 (Next.js)...
start "OmniAgent Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ============================================
echo   启动完成！请等待两个窗口加载完毕。
echo.
echo   后端 API 文档: http://localhost:8000/docs
echo   前端界面:     http://localhost:3000
echo ============================================
echo.
echo   如果浏览器没有自动打开，请手动访问:
echo   http://localhost:3000
echo.
timeout /t 5 >nul
start http://localhost:3000
