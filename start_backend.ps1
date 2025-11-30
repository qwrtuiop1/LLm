# 后端启动脚本
Write-Host "正在启动后端服务..." -ForegroundColor Green

cd backend

# 检查虚拟环境
if (-not (Test-Path "venv\Scripts\activate.ps1")) {
    Write-Host "创建虚拟环境..." -ForegroundColor Yellow
    python -m venv venv
}

# 激活虚拟环境
Write-Host "激活虚拟环境..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# 安装依赖
Write-Host "检查依赖..." -ForegroundColor Yellow
if (Test-Path "requirements-minimal.txt") {
    Write-Host "使用最小依赖集安装..." -ForegroundColor Yellow
    pip install -q -r requirements-minimal.txt
} else {
    Write-Host "安装完整依赖（可能需要较长时间）..." -ForegroundColor Yellow
    pip install -q -r requirements.txt
}

# 检查uvicorn是否安装
$uvicornInstalled = pip show uvicorn 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "uvicorn未安装，尝试单独安装..." -ForegroundColor Yellow
    pip install -q uvicorn[standard]
}

# 检查数据库是否已初始化（可选）
Write-Host "提示: 如果首次运行，请先执行: python scripts/init_db.py" -ForegroundColor Cyan

# 启动服务
Write-Host "启动后端服务 (http://localhost:8000)..." -ForegroundColor Green
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

