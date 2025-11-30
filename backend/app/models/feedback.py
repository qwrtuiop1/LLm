"""
反馈相关Pydantic模型
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class FeedbackRequest(BaseModel):
    """反馈请求模型"""
    session_id: str = Field(..., description="会话ID", min_length=10, max_length=100)
    rating: int = Field(..., description="评分：1-点赞, -1-点踩")
    comment: Optional[str] = Field(None, description="文字反馈", max_length=500)


class FeedbackResponse(BaseModel):
    """反馈响应模型"""
    status: str = Field(..., description="状态：success 或 error")
    message: Optional[str] = Field(None, description="响应消息")
    feedback_id: Optional[int] = Field(None, description="反馈记录ID")


class FeedbackStats(BaseModel):
    """反馈统计模型"""
    total_feedback: int = Field(..., description="总反馈数")
    positive_count: int = Field(..., description="点赞数")
    negative_count: int = Field(..., description="点踩数")
    positive_rate: float = Field(..., description="好评率", ge=0.0, le=1.0)
    average_rating: float = Field(..., description="平均评分", ge=-1.0, le=1.0)

