# 简化版启动脚本（不检查依赖）
Write-Host "启动后端服务..." -ForegroundColor Green

cd $PSScriptRoot

# 激活虚拟环境
if (Test-Path "venv\Scripts\activate.ps1") {
    & .\venv\Scripts\Activate.ps1
} else {
    Write-Host "错误: 虚拟环境不存在！" -ForegroundColor Red
    Write-Host "请先运行: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# 直接启动（不检查依赖）
Write-Host "启动服务 (http://localhost:8000)..." -ForegroundColor Green
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000






