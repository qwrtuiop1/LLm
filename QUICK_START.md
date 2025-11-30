# 快速启动指南

## ✅ 当前状态

- ✅ 前端服务已启动：http://localhost:5173
- ⚠️ 后端服务可能需要检查依赖

## 🚀 立即启动

### 方法1：使用启动脚本

```powershell
# 在项目根目录执行
.\start_backend.ps1    # 新窗口启动后端
.\start_frontend.ps1   # 新窗口启动前端
```

### 方法2：手动启动

#### 启动后端

```powershell
cd backend
.\venv\Scripts\Activate.ps1

# 如果依赖未安装，先安装基础依赖
pip install fastapi uvicorn sqlalchemy[asyncio] asyncpg pydantic pydantic-settings python-jose passlib python-multipart python-dotenv

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 启动前端（已运行）

前端服务已在 http://localhost:5173 运行

## 📍 访问地址

- **前端**: http://localhost:5173 ✅
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

## 🔧 如果后端启动失败

### 1. 检查依赖

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip list | findstr fastapi
```

### 2. 安装最小依赖集

```powershell
pip install fastapi uvicorn[standard] sqlalchemy asyncpg pydantic pydantic-settings
```

### 3. 检查数据库连接

确保PostgreSQL已运行（如果使用Docker）：
```powershell
docker ps | findstr postgres
```

## 📝 首次运行

如果是首次运行，需要初始化数据库：

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python scripts/init_db.py
```

默认管理员账户：
- 用户名: `admin`
- 密码: `admin123`

## 🛑 停止服务

在运行服务的终端窗口按 `Ctrl+C`






