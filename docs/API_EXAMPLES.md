# API使用示例

本文档提供各种编程语言的API调用示例，方便快速接入。

## 目录

- [JavaScript/TypeScript](#javascripttypescript)
- [Python](#python)
- [cURL](#curl)
- [Postman集合](#postman集合)

---

## JavaScript/TypeScript

### 基础客户端类

```typescript
// api-client.ts
import axios, { AxiosInstance } from 'axios'

export class APIClient {
  private client: AxiosInstance
  private token: string | null = null

  constructor(baseURL: string = 'http://localhost:8000') {
    this.client = axios.create({
      baseURL,
      headers: {
        'Content-Type': 'application/json'
      }
    })

    // 请求拦截器：添加token
    this.client.interceptors.request.use(config => {
      if (this.token) {
        config.headers.Authorization = `Bearer ${this.token}`
      }
      return config
    })

    // 响应拦截器：处理错误
    this.client.interceptors.response.use(
      response => response.data,
      error => {
        const message = error.response?.data?.detail || error.message
        throw new Error(message)
      }
    )
  }

  // 登录
  async login(username: string, password: string) {
    const response = await this.client.post('/api/v1/auth/login', {
      username,
      password
    })
    this.token = response.access_token
    localStorage.setItem('token', response.access_token)
    return response
  }

  // 注册
  async register(username: string, password: string, email?: string, role: string = 'engineer') {
    return this.client.post('/api/v1/auth/register', {
      username,
      password,
      email,
      role
    })
  }

  // 获取当前用户
  async getCurrentUser() {
    return this.client.get('/api/v1/auth/me')
  }

  // 发送聊天消息
  async chat(query: string, userId: string, sessionId?: string) {
    return this.client.post('/api/v1/chat', {
      query,
      user_id: userId,
      session_id: sessionId
    })
  }

  // 查询知识图谱
  async queryKnowledge(entities: string[], queryType: string = 'fault') {
    return this.client.post('/api/v1/knowledge/query', {
      entities,
      query_type: queryType
    })
  }

  // 获取图谱可视化数据
  async getGraphData(centerNodeId?: string, depth: number = 2, limit: number = 50) {
    return this.client.get('/api/v1/knowledge/graph', {
      params: {
        center_node_id: centerNodeId,
        depth,
        limit
      }
    })
  }

  // 搜索节点
  async searchNodes(keyword: string, nodeType?: string, limit: number = 20) {
    return this.client.get('/api/v1/knowledge/search', {
      params: {
        keyword,
        node_type: nodeType,
        limit
      }
    })
  }

  // 获取实时数据
  async getRealtimeData(deviceId: string, sensors?: string[], timeRange: string = '1h') {
    return this.client.get('/api/v1/data/realtime', {
      params: {
        device_id: deviceId,
        sensors: sensors?.join(','),
        time_range: timeRange
      }
    })
  }

  // 提交反馈
  async submitFeedback(sessionId: string, rating: number, comment?: string) {
    return this.client.post('/api/v1/feedback', {
      session_id: sessionId,
      rating,
      comment
    })
  }

  // 获取交互历史
  async getHistory(sessionId: string, limit: number = 50) {
    return this.client.get(`/api/v1/history/${sessionId}`, {
      params: { limit }
    })
  }
}

// 使用示例
const client = new APIClient()

// 登录
await client.login('admin', 'admin123')

// 发送消息
const response = await client.chat('印刷机错位怎么办？', '123')
console.log(response.answer)

// 查询知识图谱
const knowledge = await client.queryKnowledge(['印刷机', '错位'], 'fault')
console.log(knowledge.faults)
```

---

## Python

### 完整客户端类

```python
# api_client.py
import requests
from typing import Optional, List, Dict, Any
from datetime import datetime

class APIClient:
    """API客户端"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def login(self, username: str, password: str) -> Dict[str, Any]:
        """登录"""
        response = self.session.post(
            f"{self.base_url}/api/v1/auth/login",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        self.token = data["access_token"]
        return data
    
    def register(self, username: str, password: str, email: Optional[str] = None, 
                 role: str = "engineer") -> Dict[str, Any]:
        """注册"""
        response = self.session.post(
            f"{self.base_url}/api/v1/auth/register",
            json={
                "username": username,
                "password": password,
                "email": email,
                "role": role
            },
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_current_user(self) -> Dict[str, Any]:
        """获取当前用户"""
        response = self.session.get(
            f"{self.base_url}/api/v1/auth/me",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def chat(self, query: str, user_id: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """发送聊天消息"""
        response = self.session.post(
            f"{self.base_url}/api/v1/chat",
            json={
                "query": query,
                "user_id": user_id,
                "session_id": session_id
            },
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def query_knowledge(self, entities: List[str], query_type: str = "fault") -> Dict[str, Any]:
        """查询知识图谱"""
        response = self.session.post(
            f"{self.base_url}/api/v1/knowledge/query",
            json={
                "entities": entities,
                "query_type": query_type
            },
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_graph_data(self, center_node_id: Optional[str] = None, 
                      depth: int = 2, limit: int = 50) -> Dict[str, Any]:
        """获取图谱可视化数据"""
        params = {"depth": depth, "limit": limit}
        if center_node_id:
            params["center_node_id"] = center_node_id
        
        response = self.session.get(
            f"{self.base_url}/api/v1/knowledge/graph",
            params=params,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def search_nodes(self, keyword: str, node_type: Optional[str] = None, 
                    limit: int = 20) -> Dict[str, Any]:
        """搜索节点"""
        params = {"keyword": keyword, "limit": limit}
        if node_type:
            params["node_type"] = node_type
        
        response = self.session.get(
            f"{self.base_url}/api/v1/knowledge/search",
            params=params,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_realtime_data(self, device_id: str, sensors: Optional[List[str]] = None,
                         time_range: str = "1h") -> Dict[str, Any]:
        """获取实时数据"""
        params = {
            "device_id": device_id,
            "time_range": time_range
        }
        if sensors:
            params["sensors"] = ",".join(sensors)
        
        response = self.session.get(
            f"{self.base_url}/api/v1/data/realtime",
            params=params,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_historical_data(self, device_id: str, sensor: str,
                           start_time: datetime, end_time: datetime,
                           interval: str = "1m") -> Dict[str, Any]:
        """获取历史数据"""
        response = self.session.post(
            f"{self.base_url}/api/v1/data/historical",
            json={
                "device_id": device_id,
                "sensor": sensor,
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "interval": interval
            },
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def submit_feedback(self, session_id: str, rating: int, 
                       comment: Optional[str] = None) -> Dict[str, Any]:
        """提交反馈"""
        response = self.session.post(
            f"{self.base_url}/api/v1/feedback",
            json={
                "session_id": session_id,
                "rating": rating,
                "comment": comment
            },
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_history(self, session_id: str, limit: int = 50) -> Dict[str, Any]:
        """获取交互历史"""
        response = self.session.get(
            f"{self.base_url}/api/v1/history/{session_id}",
            params={"limit": limit},
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()

# 使用示例
if __name__ == "__main__":
    client = APIClient()
    
    # 登录
    client.login("admin", "admin123")
    
    # 发送消息
    result = client.chat("印刷机错位怎么办？", "123")
    print(result["answer"])
    
    # 查询知识图谱
    knowledge = client.query_knowledge(["印刷机", "错位"], "fault")
    print(f"找到 {knowledge['total_count']} 个结果")
```

---

## cURL

### 完整示例脚本

```bash
#!/bin/bash

# 配置
BASE_URL="http://localhost:8000"
USERNAME="admin"
PASSWORD="admin123"

# 1. 登录获取token
echo "=== 登录 ==="
TOKEN=$(curl -s -X POST "${BASE_URL}/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"${USERNAME}\",\"password\":\"${PASSWORD}\"}" \
  | jq -r '.access_token')

echo "Token: ${TOKEN:0:50}..."

# 2. 发送聊天消息
echo -e "\n=== 发送聊天消息 ==="
curl -X POST "${BASE_URL}/api/v1/chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${TOKEN}" \
  -d '{
    "query": "印刷机错位怎么办？",
    "user_id": "123"
  }' | jq '.'

# 3. 查询知识图谱
echo -e "\n=== 查询知识图谱 ==="
curl -X POST "${BASE_URL}/api/v1/knowledge/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${TOKEN}" \
  -d '{
    "entities": ["印刷机", "错位"],
    "query_type": "fault"
  }' | jq '.'

# 4. 获取图谱可视化数据
echo -e "\n=== 获取图谱数据 ==="
curl -X GET "${BASE_URL}/api/v1/knowledge/graph?depth=2&limit=50" \
  -H "Authorization: Bearer ${TOKEN}" \
  | jq '.nodes | length'

# 5. 搜索节点
echo -e "\n=== 搜索节点 ==="
curl -X GET "${BASE_URL}/api/v1/knowledge/search?keyword=印刷机" \
  -H "Authorization: Bearer ${TOKEN}" \
  | jq '.nodes[] | {id, label, name: .properties.name}'

# 6. 获取实时数据
echo -e "\n=== 获取实时数据 ==="
curl -X GET "${BASE_URL}/api/v1/data/realtime?device_id=DEK_01&sensors=pressure,temp" \
  -H "Authorization: Bearer ${TOKEN}" \
  | jq '.'

# 7. 提交反馈
echo -e "\n=== 提交反馈 ==="
curl -X POST "${BASE_URL}/api/v1/feedback" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${TOKEN}" \
  -d '{
    "session_id": "abc-123-def-456",
    "rating": 1,
    "comment": "很有帮助"
  }' | jq '.'

# 8. 获取系统统计（管理员）
echo -e "\n=== 系统统计 ==="
curl -X GET "${BASE_URL}/api/v1/admin/stats?days=7" \
  -H "Authorization: Bearer ${TOKEN}" \
  | jq '.'
```

---

## Postman集合

### 导入说明

1. 打开Postman
2. 点击"Import"
3. 选择"Raw text"
4. 粘贴以下JSON

```json
{
  "info": {
    "name": "光伏设备故障诊断系统API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:8000"
    },
    {
      "key": "token",
      "value": ""
    }
  ],
  "item": [
    {
      "name": "认证",
      "item": [
        {
          "name": "登录",
          "request": {
            "method": "POST",
            "header": [{"key": "Content-Type", "value": "application/json"}],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"username\": \"admin\",\n  \"password\": \"admin123\"\n}"
            },
            "url": {
              "raw": "{{base_url}}/api/v1/auth/login",
              "host": ["{{base_url}}"],
              "path": ["api", "v1", "auth", "login"]
            }
          },
          "event": [
            {
              "listen": "test",
              "script": {
                "exec": [
                  "if (pm.response.code === 200) {",
                  "    var jsonData = pm.response.json();",
                  "    pm.collectionVariables.set('token', jsonData.access_token);",
                  "}"
                ]
              }
            }
          ]
        },
        {
          "name": "注册",
          "request": {
            "method": "POST",
            "header": [{"key": "Content-Type", "value": "application/json"}],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"username\": \"engineer01\",\n  \"password\": \"password123\",\n  \"email\": \"engineer01@example.com\",\n  \"role\": \"engineer\"\n}"
            },
            "url": {
              "raw": "{{base_url}}/api/v1/auth/register",
              "host": ["{{base_url}}"],
              "path": ["api", "v1", "auth", "register"]
            }
          }
        },
        {
          "name": "获取当前用户",
          "request": {
            "method": "GET",
            "header": [
              {"key": "Authorization", "value": "Bearer {{token}}"}
            ],
            "url": {
              "raw": "{{base_url}}/api/v1/auth/me",
              "host": ["{{base_url}}"],
              "path": ["api", "v1", "auth", "me"]
            }
          }
        }
      ]
    },
    {
      "name": "聊天",
      "item": [
        {
          "name": "智能问答",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"},
              {"key": "Authorization", "value": "Bearer {{token}}"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"query\": \"印刷机错位怎么办？\",\n  \"user_id\": \"123\"\n}"
            },
            "url": {
              "raw": "{{base_url}}/api/v1/chat",
              "host": ["{{base_url}}"],
              "path": ["api", "v1", "chat"]
            }
          }
        }
      ]
    },
    {
      "name": "知识图谱",
      "item": [
        {
          "name": "查询知识图谱",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"},
              {"key": "Authorization", "value": "Bearer {{token}}"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"entities\": [\"印刷机\", \"错位\"],\n  \"query_type\": \"fault\"\n}"
            },
            "url": {
              "raw": "{{base_url}}/api/v1/knowledge/query",
              "host": ["{{base_url}}"],
              "path": ["api", "v1", "knowledge", "query"]
            }
          }
        },
        {
          "name": "获取图谱可视化数据",
          "request": {
            "method": "GET",
            "header": [
              {"key": "Authorization", "value": "Bearer {{token}}"}
            ],
            "url": {
              "raw": "{{base_url}}/api/v1/knowledge/graph?depth=2&limit=50",
              "host": ["{{base_url}}"],
              "path": ["api", "v1", "knowledge", "graph"],
              "query": [
                {"key": "depth", "value": "2"},
                {"key": "limit", "value": "50"}
              ]
            }
          }
        },
        {
          "name": "搜索节点",
          "request": {
            "method": "GET",
            "header": [
              {"key": "Authorization", "value": "Bearer {{token}}"}
            ],
            "url": {
              "raw": "{{base_url}}/api/v1/knowledge/search?keyword=印刷机",
              "host": ["{{base_url}}"],
              "path": ["api", "v1", "knowledge", "search"],
              "query": [
                {"key": "keyword", "value": "印刷机"}
              ]
            }
          }
        }
      ]
    }
  ]
}
```

---

## 错误处理最佳实践

### JavaScript

```javascript
try {
  const response = await client.chat(query, userId)
  console.log(response.answer)
} catch (error) {
  if (error.response) {
    // 服务器返回了错误响应
    switch (error.response.status) {
      case 401:
        // 未认证，重新登录
        await client.login(username, password)
        break
      case 403:
        console.error('权限不足')
        break
      case 404:
        console.error('资源不存在')
        break
      case 500:
        console.error('服务器错误')
        break
      case 503:
        console.error('服务不可用，请检查数据库连接')
        break
      default:
        console.error('未知错误:', error.response.data)
    }
  } else {
    // 网络错误
    console.error('网络错误:', error.message)
  }
}
```

### Python

```python
try:
    result = client.chat("印刷机错位怎么办？", "123")
    print(result["answer"])
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 401:
        # 重新登录
        client.login(username, password)
        result = client.chat("印刷机错位怎么办？", "123")
    elif e.response.status_code == 403:
        print("权限不足")
    elif e.response.status_code == 503:
        print("服务不可用，请检查数据库连接")
    else:
        print(f"错误: {e.response.json()}")
except requests.exceptions.RequestException as e:
    print(f"网络错误: {e}")
```

---

## 测试脚本

### Python测试脚本

```python
# test_api.py
import sys
from api_client import APIClient

def test_all_apis():
    client = APIClient()
    
    # 测试登录
    print("测试登录...")
    client.login("admin", "admin123")
    print("✓ 登录成功")
    
    # 测试聊天
    print("测试聊天接口...")
    result = client.chat("印刷机错位怎么办？", "123")
    assert "answer" in result
    print("✓ 聊天接口正常")
    
    # 测试知识图谱查询
    print("测试知识图谱查询...")
    knowledge = client.query_knowledge(["印刷机"], "fault")
    assert "faults" in knowledge
    print("✓ 知识图谱查询正常")
    
    # 测试图谱可视化
    print("测试图谱可视化...")
    graph = client.get_graph_data(limit=10)
    assert "nodes" in graph
    print("✓ 图谱可视化正常")
    
    print("\n所有测试通过！")

if __name__ == "__main__":
    test_all_apis()
```

---

## 更多资源

- 完整API文档: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- 快速参考: [API_QUICK_REFERENCE.md](API_QUICK_REFERENCE.md)
- Swagger UI: http://localhost:8000/docs






