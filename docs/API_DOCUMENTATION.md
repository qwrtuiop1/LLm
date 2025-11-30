# API接口文档

## 目录

- [认证接口](#认证接口)
- [聊天接口](#聊天接口)
- [知识图谱接口](#知识图谱接口)
- [数据查询接口](#数据查询接口)
- [反馈接口](#反馈接口)
- [交互历史接口](#交互历史接口)
- [用户管理接口](#用户管理接口)
- [系统管理接口](#系统管理接口)

---

## 认证接口

### 1. 用户登录

**接口地址：** `POST /api/v1/auth/login`

**接口描述：** 用户登录，获取JWT访问令牌

**请求头：**
```
Content-Type: application/json
```

**请求体：**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | string | 是 | 用户名，长度1-50 |
| password | string | 是 | 密码，长度6-100 |

**响应示例：**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| access_token | string | JWT访问令牌 |
| token_type | string | 令牌类型，固定为"bearer" |
| expires_in | integer | 过期时间（秒） |

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 401 | 用户名或密码错误 |
| 422 | 请求参数验证失败 |
| 500 | 服务器内部错误 |

**使用示例：**

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

---

### 2. 用户注册

**接口地址：** `POST /api/v1/auth/register`

**接口描述：** 注册新用户

**请求体：**
```json
{
  "username": "engineer01",
  "email": "engineer01@example.com",
  "password": "password123",
  "role": "engineer"
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | string | 是 | 用户名，长度1-50，唯一 |
| email | string | 否 | 邮箱地址 |
| password | string | 是 | 密码，长度6-100 |
| role | string | 否 | 角色：engineer（默认）或admin |

**响应示例：**
```json
{
  "id": 2,
  "username": "engineer01",
  "email": "engineer01@example.com",
  "role": "engineer"
}
```

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 400 | 用户名已存在或角色无效 |
| 422 | 请求参数验证失败 |
| 500 | 服务器内部错误 |

---

### 3. 获取当前用户信息

**接口地址：** `GET /api/v1/auth/me`

**接口描述：** 获取当前登录用户信息（需要认证）

**请求头：**
```
Authorization: Bearer {access_token}
```

**响应示例：**
```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "role": "admin"
}
```

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 401 | 未认证或令牌无效 |
| 500 | 服务器内部错误 |

---

## 聊天接口

### 1. 智能问答

**接口地址：** `POST /api/v1/chat`

**接口描述：** 核心问答接口，处理用户自然语言查询并返回诊断结果

**请求头：**
```
Content-Type: application/json
Authorization: Bearer {access_token}  # 可选，开发阶段允许匿名
```

**请求体：**
```json
{
  "query": "印刷机最近总是出现错位，可能是什么原因？",
  "user_id": "123",
  "session_id": "abc-123-def-456"  // 可选，用于上下文关联
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| query | string | 是 | 用户查询内容，长度1-1000 |
| user_id | string | 是 | 用户ID，长度1-50 |
| session_id | string | 否 | 会话ID，用于上下文关联 |

**响应示例：**
```json
{
  "answer": "**根本原因分析：**\n根据提供的信息，可能的原因包括：\n1. 导轨磨损或松动\n2. 编码器故障\n3. 机械传动部件异常\n\n**建议维护步骤：**\n1. 检查导轨的物理状态和固定情况\n2. 校准编码器\n3. 检查传动部件\n\n**所需备件及库存状态：**\n- 导轨：库存充足\n- 编码器：需要订购\n\n**紧急程度：**\n中\n\n**注意事项：**\n建议尽快安排维护，避免影响生产。",
  "sources": [
    {
      "type": "knowledge_graph",
      "content": "知识图谱查询结果",
      "confidence": 0.8
    },
    {
      "type": "realtime_data",
      "content": "实时传感器数据",
      "confidence": 0.9
    }
  ],
  "confidence": 0.85,
  "suggested_actions": [
    "检查导轨的物理状态和固定情况",
    "校准编码器",
    "检查传动部件"
  ],
  "session_id": "abc-123-def-456",
  "timestamp": "2024-11-27T12:00:00Z"
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| answer | string | AI回答内容（Markdown格式） |
| sources | array | 信息来源列表 |
| sources[].type | string | 来源类型：knowledge_graph, realtime_data, historical_case, manual |
| sources[].content | string | 来源内容描述 |
| sources[].confidence | float | 来源置信度（0-1） |
| confidence | float | 整体置信度（0-1） |
| suggested_actions | array | 建议操作列表 |
| session_id | string | 会话ID |
| timestamp | string | 响应时间（ISO 8601格式） |

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 400 | 请求参数无效 |
| 401 | 未认证（如果配置了强制认证） |
| 500 | 服务器内部错误 |
| 503 | 服务不可用（如数据库未连接） |

**使用示例：**

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {token}" \
  -d '{
    "query": "印刷机错位怎么办？",
    "user_id": "123"
  }'
```

---

## 知识图谱接口

### 1. 知识图谱查询

**接口地址：** `POST /api/v1/knowledge/query`

**接口描述：** 根据实体列表查询知识图谱中的故障、解决方案或部件信息

**请求体：**
```json
{
  "entities": ["丝网印刷机", "偏移", "导轨"],
  "query_type": "fault"
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| entities | array[string] | 是 | 实体列表，至少1个 |
| query_type | string | 否 | 查询类型：fault（故障，默认）、solution（解决方案）、component（部件） |

**响应示例：**
```json
{
  "faults": [
    {
      "id": "F001",
      "description": "印刷偏移",
      "components": ["导轨", "编码器"],
      "solutions": ["S001", "S002"],
      "frequency": 15
    }
  ],
  "solutions": [],
  "components": [],
  "total_count": 1
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| faults | array | 故障列表 |
| faults[].id | string | 故障ID |
| faults[].description | string | 故障描述 |
| faults[].components | array | 相关部件列表 |
| faults[].solutions | array | 解决方案ID列表 |
| faults[].frequency | integer | 发生频率（可选） |
| solutions | array | 解决方案列表 |
| components | array | 部件列表 |
| total_count | integer | 总结果数 |

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 400 | 实体列表为空 |
| 500 | 服务器内部错误 |
| 503 | Neo4j服务未连接 |

---

### 2. 获取图谱可视化数据

**接口地址：** `GET /api/v1/knowledge/graph`

**接口描述：** 获取知识图谱的可视化数据，用于前端图表渲染

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| center_node_id | string | 否 | 中心节点ID，如果提供则以此节点为中心展开 |
| depth | integer | 否 | 查询深度，1-5，默认2 |
| limit | integer | 否 | 节点数量限制，1-200，默认50 |

**响应示例：**
```json
{
  "nodes": [
    {
      "id": 123,
      "label": "Device",
      "properties": {
        "id": "PECVD_01",
        "type": "PECVD",
        "name": "PECVD设备"
      }
    },
    {
      "id": 124,
      "label": "Component",
      "properties": {
        "id": "GasValve_01",
        "name": "工艺气体阀"
      }
    }
  ],
  "edges": [
    {
      "id": 456,
      "type": "HAS_COMPONENT",
      "start": 123,
      "end": 124,
      "properties": {}
    }
  ]
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| nodes | array | 节点列表 |
| nodes[].id | integer | 节点内部ID（Neo4j） |
| nodes[].label | string | 节点标签（类型） |
| nodes[].properties | object | 节点属性字典 |
| edges | array | 关系列表 |
| edges[].id | integer | 关系内部ID |
| edges[].type | string | 关系类型 |
| edges[].start | integer | 起始节点ID |
| edges[].end | integer | 结束节点ID |
| edges[].properties | object | 关系属性字典 |

**使用示例：**

```bash
# 获取全部图谱数据
curl "http://localhost:8000/api/v1/knowledge/graph?depth=2&limit=50"

# 以指定节点为中心展开
curl "http://localhost:8000/api/v1/knowledge/graph?center_node_id=PECVD_01&depth=2"
```

---

### 3. 搜索节点

**接口地址：** `GET /api/v1/knowledge/search`

**接口描述：** 在知识图谱中搜索节点

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | string | 是 | 搜索关键词（匹配节点名称、ID或描述） |
| node_type | string | 否 | 节点类型过滤（如Device、Component、Fault） |
| limit | integer | 否 | 返回数量限制，1-100，默认20 |

**响应示例：**
```json
{
  "nodes": [
    {
      "id": 123,
      "label": "Device",
      "properties": {
        "id": "PECVD_01",
        "name": "PECVD设备",
        "type": "PECVD"
      }
    }
  ],
  "total": 1
}
```

---

### 4. 获取节点详情

**接口地址：** `GET /api/v1/knowledge/node/{node_id}`

**接口描述：** 获取指定节点的详细信息，包括所有连接关系

**路径参数：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| node_id | integer | 节点内部ID（Neo4j） |

**响应示例：**
```json
{
  "id": 123,
  "labels": ["Device"],
  "properties": {
    "id": "PECVD_01",
    "type": "PECVD",
    "name": "PECVD设备"
  },
  "connections": [
    {
      "relationship": "HAS_COMPONENT",
      "direction": "out",
      "node": {
        "id": 124,
        "label": "Component",
        "properties": {
          "id": "GasValve_01",
          "name": "工艺气体阀"
        }
      }
    }
  ]
}
```

---

### 5. 获取图谱统计信息

**接口地址：** `GET /api/v1/knowledge/statistics`

**接口描述：** 获取知识图谱的统计信息

**响应示例：**
```json
{
  "nodes": [
    {"label": "Device", "count": 10},
    {"label": "Component", "count": 50},
    {"label": "Fault", "count": 100},
    {"label": "Solution", "count": 80}
  ],
  "relationships": [
    {"type": "HAS_COMPONENT", "count": 50},
    {"type": "HAS_FAULT", "count": 100},
    {"type": "RESOLVES", "count": 80}
  ]
}
```

---

### 6. 创建节点（管理员）

**接口地址：** `POST /api/v1/knowledge/node`

**接口描述：** 创建新节点（需要管理员权限）

**请求头：**
```
Authorization: Bearer {access_token}
```

**请求体：**
```json
{
  "label": "Device",
  "properties": {
    "id": "PECVD_02",
    "type": "PECVD",
    "name": "PECVD设备2"
  }
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| label | string | 是 | 节点标签（如Device、Component、Fault） |
| properties | object | 是 | 节点属性字典 |

**响应示例：**
```json
{
  "status": "success",
  "node": {
    "id": 125,
    "label": "Device",
    "properties": {
      "id": "PECVD_02",
      "type": "PECVD",
      "name": "PECVD设备2"
    }
  }
}
```

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 401 | 未认证 |
| 403 | 需要管理员权限 |
| 500 | 服务器内部错误 |
| 503 | Neo4j服务未连接 |

---

### 7. 更新节点（管理员）

**接口地址：** `PUT /api/v1/knowledge/node/{node_id}`

**接口描述：** 更新节点属性（需要管理员权限）

**路径参数：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| node_id | integer | 节点内部ID |

**请求体：**
```json
{
  "properties": {
    "name": "更新后的设备名称",
    "status": "active"
  }
}
```

---

### 8. 删除节点（管理员）

**接口地址：** `DELETE /api/v1/knowledge/node/{node_id}`

**接口描述：** 删除节点（需要管理员权限）

**路径参数：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| node_id | integer | 节点内部ID |

**响应示例：**
```json
{
  "status": "success",
  "message": "节点已删除"
}
```

---

### 9. 创建关系（管理员）

**接口地址：** `POST /api/v1/knowledge/relationship`

**接口描述：** 创建节点之间的关系（需要管理员权限）

**请求体：**
```json
{
  "start_id": 123,
  "end_id": 124,
  "rel_type": "HAS_COMPONENT",
  "properties": {
    "installed_date": "2024-01-01"
  }
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| start_id | integer | 是 | 起始节点ID |
| end_id | integer | 是 | 结束节点ID |
| rel_type | string | 是 | 关系类型（如HAS_COMPONENT、HAS_FAULT） |
| properties | object | 否 | 关系属性字典 |

---

### 10. 删除关系（管理员）

**接口地址：** `DELETE /api/v1/knowledge/relationship/{rel_id}`

**接口描述：** 删除关系（需要管理员权限）

**路径参数：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| rel_id | integer | 关系内部ID |

---

## 数据查询接口

### 1. 实时数据查询

**接口地址：** `GET /api/v1/data/realtime`

**接口描述：** 查询设备的实时传感器数据

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| device_id | string | 是 | 设备ID |
| sensors | string | 否 | 传感器名称列表，逗号分隔（如"pressure,temp"） |
| time_range | string | 否 | 时间范围，如"1h"、"24h"、"7d"，默认"1h" |

**响应示例：**
```json
{
  "device_id": "DEK_01",
  "timestamp": "2024-11-27T12:00:00Z",
  "sensors": [
    {
      "name": "pressure",
      "value": 45.2,
      "status": 0,
      "unit": "Pa",
      "timestamp": "2024-11-27T12:00:00Z"
    },
    {
      "name": "temperature",
      "value": 25.5,
      "status": 0,
      "unit": "°C",
      "timestamp": "2024-11-27T12:00:00Z"
    }
  ],
  "trends": {
    "pressure": [45.0, 45.1, 45.2, 45.3, 45.2]
  }
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| device_id | string | 设备ID |
| timestamp | string | 数据时间戳 |
| sensors | array | 传感器数据列表 |
| sensors[].name | string | 传感器名称 |
| sensors[].value | float | 传感器值 |
| sensors[].status | integer | 状态：0-正常，1-警告，2-报警 |
| sensors[].unit | string | 单位 |
| sensors[].timestamp | string | 数据时间戳 |
| trends | object | 历史趋势数据，key为传感器名称，value为数值数组 |

**使用示例：**

```bash
# 查询所有传感器
curl "http://localhost:8000/api/v1/data/realtime?device_id=DEK_01"

# 查询指定传感器
curl "http://localhost:8000/api/v1/data/realtime?device_id=DEK_01&sensors=pressure,temp&time_range=1h"
```

---

### 2. 历史数据查询

**接口地址：** `POST /api/v1/data/historical`

**接口描述：** 查询设备的历史传感器数据

**请求体：**
```json
{
  "device_id": "DEK_01",
  "sensor": "pressure",
  "start_time": "2024-11-27T00:00:00Z",
  "end_time": "2024-11-27T23:59:59Z",
  "interval": "1m"
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| device_id | string | 是 | 设备ID |
| sensor | string | 是 | 传感器名称 |
| start_time | string | 是 | 开始时间（ISO 8601格式） |
| end_time | string | 是 | 结束时间（ISO 8601格式） |
| interval | string | 否 | 采样间隔：1m、5m、1h等，默认"1m" |

**响应示例：**
```json
{
  "device_id": "DEK_01",
  "sensor": "pressure",
  "data_points": [
    {
      "timestamp": "2024-11-27T00:00:00Z",
      "value": 45.0
    },
    {
      "timestamp": "2024-11-27T00:01:00Z",
      "value": 45.1
    }
  ],
  "statistics": {
    "min": 44.5,
    "max": 46.0,
    "avg": 45.2,
    "std": 0.3
  }
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| device_id | string | 设备ID |
| sensor | string | 传感器名称 |
| data_points | array | 数据点列表 |
| data_points[].timestamp | string | 时间戳 |
| data_points[].value | float | 数据值 |
| statistics | object | 统计信息 |
| statistics.min | float | 最小值 |
| statistics.max | float | 最大值 |
| statistics.avg | float | 平均值 |
| statistics.std | float | 标准差 |

---

## 反馈接口

### 1. 提交反馈

**接口地址：** `POST /api/v1/feedback`

**接口描述：** 提交用户反馈（点赞/点踩）

**请求体：**
```json
{
  "session_id": "abc-123-def-456",
  "rating": 1,
  "comment": "回答很有帮助"
}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| session_id | string | 是 | 会话ID，长度10-100 |
| rating | integer | 是 | 评分：1-点赞，-1-点踩 |
| comment | string | 否 | 文字反馈，最大长度500 |

**响应示例：**
```json
{
  "status": "success",
  "message": "反馈提交成功",
  "feedback_id": null
}
```

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 400 | 会话ID格式无效或评分无效 |
| 404 | 未找到对应的会话记录 |
| 500 | 服务器内部错误 |

---

### 2. 获取反馈统计

**接口地址：** `GET /api/v1/feedback/stats`

**接口描述：** 获取反馈统计信息

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| days | integer | 否 | 统计天数，默认30 |

**响应示例：**
```json
{
  "total_feedback": 100,
  "positive_count": 85,
  "negative_count": 15,
  "positive_rate": 0.85,
  "average_rating": 0.7
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| total_feedback | integer | 总反馈数 |
| positive_count | integer | 点赞数 |
| negative_count | integer | 点踩数 |
| positive_rate | float | 好评率（0-1） |
| average_rating | float | 平均评分（-1到1） |

---

## 交互历史接口

### 1. 获取交互历史

**接口地址：** `GET /api/v1/history/{session_id}`

**接口描述：** 获取指定会话的完整交互历史

**路径参数：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| session_id | string | 会话ID |

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| limit | integer | 否 | 返回记录数限制，1-200，默认50 |

**响应示例：**
```json
{
  "session_id": "abc-123-def-456",
  "messages": [
    {
      "role": "user",
      "content": "印刷机错位怎么办？",
      "timestamp": "2024-11-27T12:00:00Z",
      "sources": null,
      "rating": null
    },
    {
      "role": "assistant",
      "content": "根据分析，可能的原因包括...",
      "timestamp": "2024-11-27T12:00:05Z",
      "sources": [
        {
          "type": "knowledge_graph",
          "content": "知识图谱查询结果"
        }
      ],
      "rating": 1
    }
  ],
  "total": 2
}
```

---

## 用户管理接口

### 1. 获取用户列表

**接口地址：** `GET /api/v1/users`

**接口描述：** 获取用户列表（需要管理员权限）

**请求头：**
```
Authorization: Bearer {access_token}
```

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | integer | 否 | 页码，默认1 |
| page_size | integer | 否 | 每页数量，1-100，默认20 |
| role | string | 否 | 角色过滤（engineer或admin） |

**响应示例：**
```json
{
  "users": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "role": "admin"
    }
  ],
  "total": 10,
  "page": 1,
  "page_size": 20
}
```

**错误码：**

| 状态码 | 说明 |
|--------|------|
| 401 | 未认证 |
| 403 | 需要管理员权限 |
| 500 | 服务器内部错误 |

---

### 2. 获取用户信息

**接口地址：** `GET /api/v1/users/{user_id}`

**接口描述：** 获取指定用户信息（普通用户只能查看自己）

**路径参数：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| user_id | integer | 用户ID |

---

### 3. 更新用户信息

**接口地址：** `PUT /api/v1/users/{user_id}`

**接口描述：** 更新用户信息（普通用户只能更新自己，不能修改角色）

**请求体：**
```json
{
  "email": "newemail@example.com",
  "role": "admin",  // 仅管理员可修改
  "password": "newpassword123"  // 可选
}
```

---

### 4. 删除用户

**接口地址：** `DELETE /api/v1/users/{user_id}`

**接口描述：** 删除用户（需要管理员权限，不能删除自己）

---

## 系统管理接口

### 1. 查看系统日志

**接口地址：** `GET /api/v1/admin/logs`

**接口描述：** 获取系统日志（需要管理员权限）

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| lines | integer | 否 | 返回的行数，1-1000，默认100 |
| level | string | 否 | 日志级别过滤：DEBUG、INFO、WARNING、ERROR |

**响应示例：**
```json
{
  "logs": [
    "2024-11-27 12:00:00 - pv_diagnosis - INFO - 应用启动中...",
    "2024-11-27 12:00:01 - pv_diagnosis - INFO - LLM服务初始化完成"
  ],
  "total_lines": 1000,
  "returned_lines": 100
}
```

---

### 2. 查看交互日志

**接口地址：** `GET /api/v1/admin/interaction-logs`

**接口描述：** 获取交互日志列表（需要管理员权限）

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | integer | 否 | 页码，默认1 |
| page_size | integer | 否 | 每页数量，1-100，默认20 |
| start_date | string | 否 | 开始日期（ISO 8601格式） |
| end_date | string | 否 | 结束日期（ISO 8601格式） |
| user_id | integer | 否 | 用户ID过滤 |
| rating | integer | 否 | 评分过滤：1或-1 |

**响应示例：**
```json
{
  "logs": [
    {
      "id": 1,
      "session_id": "abc-123",
      "user_id": 1,
      "query": "印刷机错位怎么办？",
      "answer": "根据分析...",
      "rating": 1,
      "comment": "很有帮助",
      "created_at": "2024-11-27T12:00:00Z"
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "total_pages": 5
}
```

---

### 3. 系统统计信息

**接口地址：** `GET /api/v1/admin/stats`

**接口描述：** 获取系统统计信息（需要管理员权限）

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| days | integer | 否 | 统计天数，1-365，默认7 |

**响应示例：**
```json
{
  "total_users": 10,
  "total_interactions": 500,
  "feedback_stats": {
    "total": 100,
    "positive": 85,
    "negative": 15,
    "positive_rate": 0.85
  },
  "daily_interactions": [
    {
      "date": "2024-11-20",
      "count": 50
    },
    {
      "date": "2024-11-21",
      "count": 60
    }
  ],
  "period_days": 7
}
```

---

### 4. 获取系统配置

**接口地址：** `GET /api/v1/admin/config`

**接口描述：** 获取系统配置信息（需要管理员权限，不包含敏感信息）

**响应示例：**
```json
{
  "app_name": "光伏设备故障诊断智能体系统",
  "app_version": "1.0.0",
  "debug": true,
  "max_concurrent_requests": 50,
  "request_timeout": 30,
  "llm_model_name": "Qwen-1.8B-Chat",
  "llm_model_path": "已配置",
  "databases": {
    "postgresql": "已配置",
    "neo4j": "已连接",
    "influxdb": "已连接",
    "minio": "已配置"
  }
}
```

---

### 5. 系统健康检查

**接口地址：** `GET /api/v1/admin/health`

**接口描述：** 获取系统健康状态（需要管理员权限）

**响应示例：**
```json
{
  "status": "healthy",
  "timestamp": "2024-11-27T12:00:00Z",
  "services": {
    "postgresql": {
      "status": "healthy",
      "message": "连接正常"
    },
    "neo4j": {
      "status": "healthy",
      "message": "连接正常"
    },
    "influxdb": {
      "status": "unhealthy",
      "message": "未连接"
    }
  }
}
```

**响应字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| status | string | 整体状态：healthy（健康）、degraded（降级） |
| timestamp | string | 检查时间 |
| services | object | 各服务状态 |
| services[].status | string | 服务状态：healthy或unhealthy |
| services[].message | string | 状态消息 |

---

## 通用说明

### 认证方式

大部分接口需要JWT认证，在请求头中添加：

```
Authorization: Bearer {access_token}
```

开发阶段部分接口允许匿名访问，生产环境建议启用强制认证。

### 错误响应格式

所有错误响应统一格式：

```json
{
  "detail": "错误描述信息"
}
```

或自定义异常：

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "错误消息",
    "details": {}
  }
}
```

### 状态码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未认证或令牌无效 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 422 | 请求参数验证失败 |
| 500 | 服务器内部错误 |
| 503 | 服务不可用（如数据库未连接） |

### 分页响应格式

所有分页接口统一格式：

```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "total_pages": 5
}
```

### 时间格式

所有时间字段使用ISO 8601格式：

```
2024-11-27T12:00:00Z
```

### 速率限制

当前版本未实现速率限制，生产环境建议添加：
- 认证接口：5次/分钟
- 其他接口：100次/分钟

---

## 接入示例

### JavaScript/TypeScript

```javascript
// 使用axios
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json'
  }
})

// 添加认证token
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 登录
async function login(username, password) {
  const response = await api.post('/api/v1/auth/login', {
    username,
    password
  })
  localStorage.setItem('token', response.data.access_token)
  return response.data
}

// 发送聊天消息
async function sendChatMessage(query, userId) {
  const response = await api.post('/api/v1/chat', {
    query,
    user_id: userId
  })
  return response.data
}

// 查询知识图谱
async function queryKnowledge(entities, queryType = 'fault') {
  const response = await api.post('/api/v1/knowledge/query', {
    entities,
    query_type: queryType
  })
  return response.data
}
```

### Python

```python
import requests

BASE_URL = "http://localhost:8000"

class APIClient:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.token = None
    
    def login(self, username, password):
        """登录获取token"""
        response = requests.post(
            f"{self.base_url}/api/v1/auth/login",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        self.token = response.json()["access_token"]
        return response.json()
    
    def _headers(self):
        """获取请求头"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def chat(self, query, user_id, session_id=None):
        """发送聊天消息"""
        response = requests.post(
            f"{self.base_url}/api/v1/chat",
            json={
                "query": query,
                "user_id": user_id,
                "session_id": session_id
            },
            headers=self._headers()
        )
        response.raise_for_status()
        return response.json()
    
    def query_knowledge(self, entities, query_type="fault"):
        """查询知识图谱"""
        response = requests.post(
            f"{self.base_url}/api/v1/knowledge/query",
            json={
                "entities": entities,
                "query_type": query_type
            },
            headers=self._headers()
        )
        response.raise_for_status()
        return response.json()

# 使用示例
client = APIClient()
client.login("admin", "admin123")
result = client.chat("印刷机错位怎么办？", "123")
print(result["answer"])
```

### cURL示例

```bash
# 1. 登录
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  | jq -r '.access_token')

# 2. 发送聊天消息
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "query": "印刷机错位怎么办？",
    "user_id": "123"
  }'

# 3. 查询知识图谱
curl -X POST "http://localhost:8000/api/v1/knowledge/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "entities": ["印刷机", "错位"],
    "query_type": "fault"
  }'
```

---

## 更新日志

- **v1.0.0** (2024-11-27): 初始版本，包含所有核心接口
- 详细更新记录请参考 `backend/CHANGELOG.md`

---

## 技术支持

如有问题或建议，请联系：
- 项目负责人: XXX (成都工业学院)
- 技术支持: ZZZ (英发德耀科技有限公司)






