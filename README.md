# 光伏电池片制造设备故障诊断与维护决策智能体系统

## 项目简介

本项目是一套面向光伏电池片制造行业的故障诊断与维护决策智能体系统。系统深度融合大语言模型的自然语言理解能力与知识图谱的结构化推理能力，通过分析设备实时数据、历史工单与领域知识，为现场工程师提供精准、可执行的故障诊断与维护建议。

## 技术架构

### 后端
- **框架**: FastAPI 0.104+
- **数据库**: PostgreSQL (关系型), Neo4j (图数据库), InfluxDB (时序数据库)
- **对象存储**: MinIO
- **LLM**: Qwen-1.8B-Chat (支持LoRA微调)
- **认证**: JWT

### 前端
- **框架**: Vue 3 (Composition API)
- **UI组件**: Element Plus
- **图表**: ECharts 5+
- **状态管理**: Pinia
- **构建工具**: Vite

## 项目结构

```
.
├── backend/          # 后端服务
│   ├── app/         # 应用代码
│   ├── tests/       # 测试文件
│   └── scripts/     # 脚本工具
├── frontend/         # 前端应用
│   └── src/         # 源代码
└── docker-compose.yml # Docker编排配置
```

## 快速开始

### 前置要求

- Docker & Docker Compose
- Python 3.11+ (本地开发)
- Node.js 18+ (本地开发)

### 使用Docker Compose启动

1. 克隆项目
```bash
git clone <repository-url>
cd LLm
```

2. 配置环境变量
```bash
# 复制后端环境变量模板（如果存在）
# 创建 backend/.env 文件并配置必要的环境变量
# 参考 backend/app/config.py 中的配置项
```

3. 初始化数据库
```bash
cd backend
python scripts/init_db.py
```

4. 启动所有服务
```bash
docker-compose up -d
```

5. 访问应用
- 前端: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs
- Neo4j浏览器: http://localhost:7474
- MinIO控制台: http://localhost:9001

### 本地开发

#### 后端开发

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 启动开发服务器
uvicorn app.main:app --reload
```

#### 前端开发

```bash
cd frontend
npm install
npm run dev
```

## API接口

### 核心接口

#### 认证相关
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/register` - 用户注册
- `GET /api/v1/auth/me` - 获取当前用户信息

#### 核心功能
- `POST /api/v1/chat` - 智能问答接口
- `POST /api/v1/knowledge/query` - 知识图谱查询
- `GET /api/v1/data/realtime` - 实时数据查询
- `POST /api/v1/data/historical` - 历史数据查询
- `POST /api/v1/feedback` - 反馈收集
- `GET /api/v1/feedback/stats` - 反馈统计
- `GET /api/v1/history/{session_id}` - 获取交互历史

#### 用户管理（需要认证）
- `GET /api/v1/users` - 获取用户列表（管理员）
- `GET /api/v1/users/{user_id}` - 获取用户信息
- `PUT /api/v1/users/{user_id}` - 更新用户信息
- `DELETE /api/v1/users/{user_id}` - 删除用户（管理员）

#### 系统管理（需要管理员权限）
- `GET /api/v1/admin/logs` - 查看系统日志
- `GET /api/v1/admin/interaction-logs` - 查看交互日志
- `GET /api/v1/admin/stats` - 系统统计信息

详细API文档：
- 在线文档: http://localhost:8000/docs (Swagger UI)
- 详细文档: [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)
- 快速参考: [docs/API_QUICK_REFERENCE.md](docs/API_QUICK_REFERENCE.md)

## 功能特性

### 阶段一核心功能

- ✅ 智能问答（自然语言交互）
- ✅ 知识图谱查询
- ✅ 实时数据查询
- ✅ 设备健康状态仪表盘
- ✅ 反馈收集机制

### 已完成功能

- ✅ 用户认证与权限管理（JWT认证、登录、注册）
- ✅ OPC UA数据采集客户端
- ✅ 历史数据查询功能
- ✅ LLM服务实际模型加载支持（保留mock模式作为后备）

### 已完成功能（新增）

- ✅ 知识图谱查询中的component查询功能
- ✅ 系统管理与日志查看API
- ✅ 反馈统计API
- ✅ 交互历史查询API
- ✅ 用户管理API（列表、查看、更新、删除）

### 待开发功能

- 知识图谱可视化编辑器（前端）
- 模型增量训练流水线

## 开发规范

### 代码规范

- 后端: 遵循PEP 8，使用Black格式化
- 前端: 遵循Vue 3风格指南，使用ESLint

### 提交规范

- feat: 新功能
- fix: 修复bug
- docs: 文档更新
- style: 代码格式调整
- refactor: 代码重构
- test: 测试相关

## 许可证

[待定]

## 联系方式

- 项目负责人: XXX (成都工业学院)
- 技术支持: ZZZ (英发德耀科技有限公司)

