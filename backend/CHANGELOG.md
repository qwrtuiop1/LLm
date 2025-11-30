# 更新日志

## [1.0.0] - 2024-XX-XX

### 新增功能

#### 认证系统
- ✅ 实现JWT认证功能（token生成、验证）
- ✅ 添加用户登录接口 (`POST /api/v1/auth/login`)
- ✅ 添加用户注册接口 (`POST /api/v1/auth/register`)
- ✅ 添加获取当前用户信息接口 (`GET /api/v1/auth/me`)
- ✅ 实现密码哈希加密（bcrypt）
- ✅ 支持可选认证（允许匿名访问，开发阶段）

#### OPC UA客户端
- ✅ 完善OPC UA客户端实现
- ✅ 支持连接OPC UA服务器
- ✅ 支持订阅传感器数据
- ✅ 支持读取/写入节点值
- ✅ 支持浏览节点
- ✅ 优雅的错误处理和连接管理

#### 数据查询
- ✅ 实现完整的历史数据查询功能
- ✅ 支持基于时间范围的历史数据查询
- ✅ 自动计算统计信息（最小值、最大值、平均值、标准差）

#### LLM服务
- ✅ 完善LLM服务的实际模型加载逻辑
- ✅ 支持加载Qwen模型（通过transformers库）
- ✅ 支持GPU/CPU自动选择
- ✅ 实现流式生成功能
- ✅ 保留mock模式作为后备（当模型未配置或加载失败时）

#### 数据库
- ✅ 添加数据库初始化脚本 (`scripts/init_db.py`)
- ✅ 自动创建所有数据库表
- ✅ 自动创建默认管理员用户（username: admin, password: admin123）

### 新增功能（续）

#### 系统管理
- ✅ 实现系统管理与日志查看API
- ✅ 添加系统日志查看接口 (`GET /api/v1/admin/logs`)
- ✅ 添加交互日志查询接口 (`GET /api/v1/admin/interaction-logs`)
- ✅ 添加系统统计信息接口 (`GET /api/v1/admin/stats`)
- ✅ 所有管理接口需要管理员权限验证

#### 用户管理
- ✅ 实现用户管理API
- ✅ 添加用户列表查询接口 (`GET /api/v1/users`)
- ✅ 添加用户信息查询接口 (`GET /api/v1/users/{user_id}`)
- ✅ 添加用户信息更新接口 (`PUT /api/v1/users/{user_id}`)
- ✅ 添加用户删除接口 (`DELETE /api/v1/users/{user_id}`)
- ✅ 支持权限控制（普通用户只能管理自己，管理员可管理所有用户）

#### 反馈与历史
- ✅ 添加反馈统计接口 (`GET /api/v1/feedback/stats`)
- ✅ 添加交互历史查询接口 (`GET /api/v1/history/{session_id}`)
- ✅ 完善知识图谱查询中的component查询功能

### 改进

- ✅ 改进错误处理和日志记录
- ✅ 完善API依赖注入（支持可选认证）
- ✅ 优化代码结构和文档
- ✅ 添加权限验证装饰器（require_admin）

### 技术栈

- JWT认证: python-jose, passlib
- OPC UA: asyncua (可选)
- LLM: transformers, torch (可选)

### 注意事项

1. **JWT密钥**: 生产环境请务必修改 `JWT_SECRET_KEY` 为强随机密钥
2. **默认管理员密码**: 生产环境请立即修改默认管理员密码
3. **可选依赖**: OPC UA和LLM功能需要安装额外依赖：
   - OPC UA: `pip install asyncua`
   - LLM: `pip install transformers torch`

