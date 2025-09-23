@echo off
echo 启动大模型Agent完整应用...
echo.

echo 正在启动后端服务...
start "后端服务" cmd /k "cd /d %~dp0 && start_backend.bat"

echo 等待后端服务启动...
timeout /t 5 /nobreak > nul

echo 正在启动前端应用...
start "前端应用" cmd /k "cd /d %~dp0 && start_frontend.bat"

echo.
echo 应用启动完成！
echo 后端API: http://localhost:8000
echo 前端应用: http://localhost:5173
echo API文档: http://localhost:8000/docs
echo.
echo 请在浏览器中访问 http://localhost:5173 使用应用
echo.

pause