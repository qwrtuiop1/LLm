# API快速参考

## 基础URL

```
http://localhost:8000
```

## 认证

大部分接口需要JWT认证：

```
Authorization: Bearer {access_token}
```

获取token：
```bash
POST /api/v1/auth/login
```

## 接口列表

### 认证
- `POST /api/v1/auth/login` - 登录
- `POST /api/v1/auth/register` - 注册
- `GET /api/v1/auth/me` - 获取当前用户

### 聊天
- `POST /api/v1/chat` - 智能问答

### 知识图谱
- `POST /api/v1/knowledge/query` - 查询知识图谱
- `GET /api/v1/knowledge/graph` - 获取可视化数据
- `GET /api/v1/knowledge/search?keyword=xxx` - 搜索节点
- `GET /api/v1/knowledge/node/{node_id}` - 获取节点详情
- `GET /api/v1/knowledge/statistics` - 获取统计信息
- `POST /api/v1/knowledge/node` - 创建节点（管理员）
- `PUT /api/v1/knowledge/node/{node_id}` - 更新节点（管理员）
- `DELETE /api/v1/knowledge/node/{node_id}` - 删除节点（管理员）
- `POST /api/v1/knowledge/relationship` - 创建关系（管理员）
- `DELETE /api/v1/knowledge/relationship/{rel_id}` - 删除关系（管理员）

### 数据查询
- `GET /api/v1/data/realtime?device_id=xxx&sensors=xxx` - 实时数据
- `POST /api/v1/data/historical` - 历史数据

### 反馈
- `POST /api/v1/feedback` - 提交反馈
- `GET /api/v1/feedback/stats?days=30` - 反馈统计

### 交互历史
- `GET /api/v1/history/{session_id}?limit=50` - 获取历史

### 用户管理
- `GET /api/v1/users?page=1&page_size=20` - 用户列表（管理员）
- `GET /api/v1/users/{user_id}` - 用户信息
- `PUT /api/v1/users/{user_id}` - 更新用户
- `DELETE /api/v1/users/{user_id}` - 删除用户（管理员）

### 系统管理
- `GET /api/v1/admin/logs?lines=100&level=ERROR` - 系统日志（管理员）
- `GET /api/v1/admin/interaction-logs?page=1&page_size=20` - 交互日志（管理员）
- `GET /api/v1/admin/stats?days=7` - 系统统计（管理员）
- `GET /api/v1/admin/config` - 系统配置（管理员）
- `GET /api/v1/admin/health` - 健康检查（管理员）

## 常见错误码

- `200` - 成功
- `400` - 请求参数错误
- `401` - 未认证
- `403` - 权限不足
- `404` - 资源不存在
- `500` - 服务器错误
- `503` - 服务不可用

## 完整文档

详细文档请参考：`docs/API_DOCUMENTATION.md`






