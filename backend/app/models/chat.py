"""
聊天相关Pydantic模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ChatRequest(BaseModel):
    """聊天请求模型"""
    query: str = Field(..., description="用户查询内容", min_length=1, max_length=1000)
    user_id: str = Field(..., description="用户ID", min_length=1, max_length=50)
    session_id: Optional[str] = Field(None, description="会话ID，用于上下文关联")


class SourceInfo(BaseModel):
    """信息来源模型"""
    type: str = Field(..., description="来源类型：knowledge_graph, realtime_data, historical_case, manual")
    content: str = Field(..., description="来源内容")
    confidence: Optional[float] = Field(None, description="置信度", ge=0.0, le=1.0)


class ChatResponse(BaseModel):
    """聊天响应模型"""
    answer: str = Field(..., description="AI回答内容")
    sources: List[SourceInfo] = Field(default_factory=list, description="信息来源列表")
    confidence: float = Field(..., description="整体置信度", ge=0.0, le=1.0)
    suggested_actions: List[str] = Field(default_factory=list, description="建议操作列表")
    session_id: str = Field(..., description="会话ID")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间")


class ChatMessage(BaseModel):
    """聊天消息模型（用于历史记录）"""
    role: str = Field(..., description="角色：user 或 assistant")
    content: str = Field(..., description="消息内容")
    timestamp: datetime = Field(default_factory=datetime.now, description="消息时间")
    sources: Optional[List[SourceInfo]] = Field(None, description="信息来源（仅assistant消息）")

