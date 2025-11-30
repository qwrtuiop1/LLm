# 启动所有服务脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  光伏设备故障诊断系统 - 启动脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Docker是否运行
$dockerRunning = docker ps 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "检测到Docker正在运行，尝试启动数据库服务..." -ForegroundColor Yellow
    docker-compose up -d postgres neo4j influxdb minio
    Start-Sleep -Seconds 5
    Write-Host "数据库服务已启动" -ForegroundColor Green
} else {
    Write-Host "警告: Docker未运行，将使用本地开发模式" -ForegroundColor Yellow
    Write-Host "请确保PostgreSQL、Neo4j、InfluxDB和MinIO已安装并运行" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "启动后端服务..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-File", "start_backend.ps1"

Write-Host "等待后端启动..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

Write-Host "启动前端服务..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-File", "start_frontend.ps1"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "服务启动中..." -ForegroundColor Green
Write-Host "后端API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "API文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "前端: http://localhost:5173" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan






