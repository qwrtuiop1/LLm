"""
聊天API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.models.chat import ChatRequest, ChatResponse
from app.core.orchestrator import orchestrator
from app.services.postgres_service import postgres_service
from app.api.deps import get_db_session, get_current_user
from app.utils.logger import logger

router = APIRouter()


@router.post("", response_model=ChatResponse, summary="智能问答接口")
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user)
):
    """
    核心问答接口
    
    - **query**: 用户查询内容
    - **user_id**: 用户ID
    - **session_id**: 会话ID（可选，用于上下文关联）
    """
    try:
        # 处理查询
        response = await orchestrator.process_query(request)
        
        # 保存交互日志
        try:
            user_id = current_user.id if current_user else None
            await postgres_service.save_interaction_log(
                session=db,
                session_id=response.session_id,
                user_id=user_id,
                query=request.query,
                answer=response.answer,
                sources=[s.dict() for s in response.sources] if response.sources else None
            )
        except Exception as e:
            logger.warning(f"保存交互日志失败: {e}")
        
        return response
        
    except Exception as e:
        logger.error(f"处理聊天请求失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"处理请求失败: {str(e)}"
        )

