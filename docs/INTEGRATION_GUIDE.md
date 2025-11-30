# 系统集成指南

本文档提供详细的系统集成指南，帮助第三方系统快速接入。

## 目录

- [快速开始](#快速开始)
- [认证流程](#认证流程)
- [核心功能集成](#核心功能集成)
- [错误处理](#错误处理)
- [最佳实践](#最佳实践)

---

## 快速开始

### 1. 获取访问凭证

```bash
# 登录获取token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

响应：
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 2. 使用Token访问API

```bash
# 在请求头中添加token
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {access_token}" \
  -d '{"query":"印刷机错位怎么办？","user_id":"123"}'
```

---

## 认证流程

### 标准流程

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Auth
    
    Client->>API: POST /api/v1/auth/login
    API->>Auth: 验证用户名密码
    Auth-->>API: 验证成功
    API-->>Client: 返回access_token
    
    Client->>API: 请求（带token）
    API->>Auth: 验证token
    Auth-->>API: token有效
    API-->>Client: 返回数据
```

### Token刷新

当前版本token有效期为30分钟（可配置）。建议：

1. **客户端缓存token**：避免频繁登录
2. **实现自动刷新**：在token过期前刷新
3. **错误重试**：401错误时自动重新登录

### 示例：自动刷新token

```python
class APIClient:
    def __init__(self):
        self.token = None
        self.token_expires_at = None
    
    def _is_token_expired(self):
        if not self.token_expires_at:
            return True
        return datetime.now() >= self.token_expires_at
    
    def _ensure_token(self):
        if self._is_token_expired():
            self.login(self.username, self.password)
    
    def chat(self, query, user_id):
        self._ensure_token()  # 确保token有效
        # ... 发送请求
```

---

## 核心功能集成

### 1. 智能问答集成

**场景：** 在您的系统中嵌入故障诊断功能

```python
def diagnose_fault(device_name, fault_description):
    """故障诊断"""
    client = APIClient()
    client.login("system_user", "password")
    
    query = f"{device_name}出现{fault_description}，可能是什么原因？"
    result = client.chat(query, "system_user")
    
    return {
        "diagnosis": result["answer"],
        "confidence": result["confidence"],
        "suggested_actions": result["suggested_actions"]
    }
```

### 2. 知识图谱集成

**场景：** 查询设备故障知识

```python
def get_fault_knowledge(device_name, fault_keywords):
    """获取故障知识"""
    client = APIClient()
    client.login("system_user", "password")
    
    entities = [device_name] + fault_keywords
    result = client.query_knowledge(entities, "fault")
    
    return {
        "faults": result["faults"],
        "solutions": result["solutions"],
        "total": result["total_count"]
    }
```

### 3. 实时数据监控集成

**场景：** 监控设备状态

```python
def monitor_device(device_id, sensors):
    """监控设备"""
    client = APIClient()
    client.login("system_user", "password")
    
    data = client.get_realtime_data(device_id, sensors)
    
    # 检查告警
    alerts = []
    for sensor in data["sensors"]:
        if sensor["status"] == 2:  # 报警
            alerts.append({
                "sensor": sensor["name"],
                "value": sensor["value"],
                "message": f"{sensor['name']}报警：{sensor['value']} {sensor.get('unit', '')}"
            })
    
    return {
        "device_id": device_id,
        "sensors": data["sensors"],
        "alerts": alerts,
        "timestamp": data["timestamp"]
    }
```

---

## 错误处理

### 错误码说明

| 状态码 | 含义 | 处理建议 |
|--------|------|----------|
| 200 | 成功 | 正常处理响应数据 |
| 400 | 请求参数错误 | 检查请求参数格式和内容 |
| 401 | 未认证 | 重新登录获取token |
| 403 | 权限不足 | 检查用户权限或联系管理员 |
| 404 | 资源不存在 | 检查资源ID是否正确 |
| 422 | 参数验证失败 | 检查必填参数和参数格式 |
| 500 | 服务器内部错误 | 记录错误信息，联系技术支持 |
| 503 | 服务不可用 | 检查数据库连接，稍后重试 |

### 重试策略

```python
import time
from functools import wraps

def retry_on_error(max_retries=3, delay=1):
    """重试装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except requests.exceptions.HTTPError as e:
                    if e.response.status_code == 503:
                        # 服务不可用，等待后重试
                        if attempt < max_retries - 1:
                            time.sleep(delay * (attempt + 1))
                            continue
                    raise
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(delay * (attempt + 1))
                        continue
                    raise
            return None
        return wrapper
    return decorator

# 使用
@retry_on_error(max_retries=3, delay=2)
def query_with_retry():
    return client.query_knowledge(["设备"], "fault")
```

---

## 最佳实践

### 1. 连接池管理

```python
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()

# 配置重试策略
retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[500, 502, 503, 504]
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("http://", adapter)
session.mount("https://", adapter)
```

### 2. 异步请求

```python
import asyncio
import aiohttp

async def async_chat(session, query, user_id):
    """异步发送聊天请求"""
    async with session.post(
        "http://localhost:8000/api/v1/chat",
        json={"query": query, "user_id": user_id},
        headers={"Authorization": f"Bearer {token}"}
    ) as response:
        return await response.json()

# 批量处理
async def batch_chat(queries):
    async with aiohttp.ClientSession() as session:
        tasks = [async_chat(session, q, "123") for q in queries]
        results = await asyncio.gather(*tasks)
        return results
```

### 3. 缓存策略

```python
from functools import lru_cache
import time

class CachedAPIClient(APIClient):
    def __init__(self, cache_ttl=300):
        super().__init__()
        self.cache = {}
        self.cache_ttl = cache_ttl
    
    def _get_cache_key(self, endpoint, params):
        return f"{endpoint}:{hash(str(params))}"
    
    def query_knowledge(self, entities, query_type="fault"):
        cache_key = self._get_cache_key("knowledge/query", {
            "entities": entities,
            "query_type": query_type
        })
        
        # 检查缓存
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if time.time() - cached_time < self.cache_ttl:
                return cached_data
        
        # 调用API
        result = super().query_knowledge(entities, query_type)
        
        # 更新缓存
        self.cache[cache_key] = (result, time.time())
        
        return result
```

### 4. 日志记录

```python
import logging

logger = logging.getLogger(__name__)

class LoggedAPIClient(APIClient):
    def chat(self, query, user_id, session_id=None):
        logger.info(f"发送聊天请求: user_id={user_id}, query={query[:50]}...")
        try:
            result = super().chat(query, user_id, session_id)
            logger.info(f"请求成功: session_id={result.get('session_id')}, confidence={result.get('confidence')}")
            return result
        except Exception as e:
            logger.error(f"请求失败: {str(e)}", exc_info=True)
            raise
```

---

## Webhook集成（未来功能）

系统计划支持Webhook，当特定事件发生时主动通知外部系统。

### 事件类型

- `chat.completed` - 聊天完成
- `fault.detected` - 故障检测
- `alert.triggered` - 告警触发

### 配置示例（未来）

```json
{
  "webhook_url": "https://your-system.com/webhook",
  "events": ["chat.completed", "fault.detected"],
  "secret": "your-webhook-secret"
}
```

---

## 性能优化建议

### 1. 批量请求

避免频繁的单次请求，尽量批量处理：

```python
# 不推荐：循环请求
for device_id in device_ids:
    data = client.get_realtime_data(device_id)

# 推荐：批量请求（如果API支持）
# 或使用异步并发
import asyncio
tasks = [async_get_data(device_id) for device_id in device_ids]
results = await asyncio.gather(*tasks)
```

### 2. 数据缓存

对于不经常变化的数据（如知识图谱），使用缓存：

```python
@lru_cache(maxsize=100)
def get_cached_knowledge(entities, query_type):
    return client.query_knowledge(entities, query_type)
```

### 3. 连接复用

使用连接池复用HTTP连接：

```python
# 使用session复用连接
session = requests.Session()
session.headers.update({"Authorization": f"Bearer {token}"})

# 所有请求使用同一个session
response1 = session.get(url1)
response2 = session.post(url2, json=data)
```

---

## 安全建议

### 1. Token安全

- ✅ 使用HTTPS传输token
- ✅ 不要在日志中记录完整token
- ✅ Token过期后及时刷新
- ❌ 不要将token提交到版本控制系统

### 2. 输入验证

在调用API前验证输入：

```python
def validate_query(query):
    if not query or len(query) > 1000:
        raise ValueError("查询内容无效")
    return query

def safe_chat(query, user_id):
    query = validate_query(query)
    return client.chat(query, user_id)
```

### 3. 错误信息处理

不要向用户暴露敏感错误信息：

```python
try:
    result = client.chat(query, user_id)
except Exception as e:
    # 记录详细错误（用于调试）
    logger.error(f"API调用失败: {e}", exc_info=True)
    # 向用户显示友好消息
    return {"error": "服务暂时不可用，请稍后重试"}
```

---

## 测试

### 单元测试示例

```python
import unittest
from unittest.mock import Mock, patch
from api_client import APIClient

class TestAPIClient(unittest.TestCase):
    def setUp(self):
        self.client = APIClient()
    
    @patch('requests.Session.post')
    def test_login(self, mock_post):
        mock_post.return_value.json.return_value = {
            "access_token": "test_token",
            "token_type": "bearer",
            "expires_in": 1800
        }
        mock_post.return_value.status_code = 200
        
        result = self.client.login("admin", "admin123")
        
        self.assertEqual(result["access_token"], "test_token")
        self.assertEqual(self.client.token, "test_token")
    
    def test_chat_validation(self):
        with self.assertRaises(ValueError):
            self.client.chat("", "123")  # 空查询
```

---

## 支持与反馈

如有集成问题，请联系：
- 技术支持: ZZZ (英发德耀科技有限公司)
- 项目负责人: XXX (成都工业学院)

或提交Issue到项目仓库。






