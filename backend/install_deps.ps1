# 分步安装依赖脚本
Write-Host "开始安装后端依赖..." -ForegroundColor Green

# 激活虚拟环境
& .\venv\Scripts\Activate.ps1

# 第一步：安装最核心的依赖
Write-Host "`n[1/5] 安装核心框架..." -ForegroundColor Yellow
pip install -q fastapi uvicorn[standard] pydantic pydantic-settings
if ($LASTEXITCODE -ne 0) {
    Write-Host "核心框架安装失败！" -ForegroundColor Red
    exit 1
}

# 第二步：安装数据库相关
Write-Host "`n[2/5] 安装数据库驱动..." -ForegroundColor Yellow
pip install -q sqlalchemy asyncpg
if ($LASTEXITCODE -ne 0) {
    Write-Host "数据库驱动安装失败！" -ForegroundColor Red
    exit 1
}

# 第三步：安装认证相关
Write-Host "`n[3/5] 安装认证库..." -ForegroundColor Yellow
pip install -q python-jose passlib python-multipart
if ($LASTEXITCODE -ne 0) {
    Write-Host "认证库安装失败，继续..." -ForegroundColor Yellow
}

# 第四步：安装其他数据库（可选）
Write-Host "`n[4/5] 安装其他数据库驱动（可选）..." -ForegroundColor Yellow
pip install -q neo4j influxdb-client minio 2>&1 | Out-Null

# 第五步：安装工具库
Write-Host "`n[5/5] 安装工具库..." -ForegroundColor Yellow
pip install -q httpx python-dotenv 2>&1 | Out-Null

Write-Host "`n依赖安装完成！" -ForegroundColor Green
Write-Host "检查uvicorn..." -ForegroundColor Yellow
$uvicornCheck = pip show uvicorn 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ uvicorn 已安装" -ForegroundColor Green
} else {
    Write-Host "✗ uvicorn 未安装，尝试单独安装..." -ForegroundColor Red
    pip install uvicorn[standard]
}






