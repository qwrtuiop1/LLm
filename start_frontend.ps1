# 前端启动脚本
Write-Host "正在启动前端服务..." -ForegroundColor Green

cd frontend

# 检查node_modules
if (-not (Test-Path "node_modules")) {
    Write-Host "安装依赖..." -ForegroundColor Yellow
    npm install
}

# 启动开发服务器
Write-Host "启动前端服务 (http://localhost:5173)..." -ForegroundColor Green
npm run dev






