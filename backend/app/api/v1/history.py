"""
交互历史查询API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

from app.schemas.interaction_log import InteractionLog
from app.services.postgres_service import postgres_service
from app.api.deps import get_db_session, get_current_user
from app.utils.logger import logger
from app.utils.validators import validate_session_id

router = APIRouter()


class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str = Field(..., description="角色：user 或 assistant")
    content: str = Field(..., description="消息内容")
    timestamp: datetime = Field(..., description="消息时间")
    sources: Optional[List[dict]] = Field(None, description="信息来源（仅assistant消息）")
    rating: Optional[int] = Field(None, description="评分：1-点赞, -1-点踩")


class InteractionHistoryResponse(BaseModel):
    """交互历史响应模型"""
    session_id: str
    messages: List[ChatMessage]
    total: int


@router.get("/{session_id}", response_model=InteractionHistoryResponse, summary="获取交互历史")
async def get_interaction_history(
    session_id: str,
    limit: int = Query(50, description="返回记录数", ge=1, le=200),
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user)
):
    """
    获取指定会话的交互历史
    
    - **session_id**: 会话ID
    - **limit**: 返回记录数限制
    """
    try:
        # 验证会话ID
        if not validate_session_id(session_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="会话ID格式无效"
            )
        
        # 获取交互历史
        logs = await postgres_service.get_interaction_history(
            session=db,
            session_id=session_id,
            limit=limit
        )
        
        # 转换为消息列表
        messages = []
        for log in logs:
            # 用户消息
            messages.append(ChatMessage(
                role="user",
                content=log.query,
                timestamp=log.created_at,
                sources=None,
                rating=None
            ))
            
            # AI回复
            if log.answer:
                messages.append(ChatMessage(
                    role="assistant",
                    content=log.answer,
                    timestamp=log.created_at,
                    sources=log.sources if isinstance(log.sources, list) else None,
                    rating=log.rating
                ))
        
        # 按时间排序（最早的在前）
        messages.sort(key=lambda x: x.timestamp)
        
        return InteractionHistoryResponse(
            session_id=session_id,
            messages=messages,
            total=len(messages)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取交互历史失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )






