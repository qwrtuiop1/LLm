"""
反馈收集API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.feedback import FeedbackRequest, FeedbackResponse, FeedbackStats
from app.schemas.interaction_log import InteractionLog
from app.services.postgres_service import postgres_service
from app.api.deps import get_db_session, get_current_user
from app.utils.logger import logger
from app.utils.validators import validate_session_id

router = APIRouter()


@router.post("", response_model=FeedbackResponse, summary="反馈收集接口")
async def submit_feedback(
    request: FeedbackRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user)
):
    """
    反馈收集接口
    
    - **session_id**: 会话ID
    - **rating**: 评分（1-点赞, -1-点踩）
    - **comment**: 文字反馈（可选）
    """
    try:
        # 验证输入
        if not validate_session_id(request.session_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="会话ID格式无效"
            )
        
        if request.rating not in [1, -1]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="评分必须是1（点赞）或-1（点踩）"
            )
        
        # 更新交互日志的反馈信息
        success = await postgres_service.update_interaction_feedback(
            session=db,
            session_id=request.session_id,
            rating=request.rating,
            comment=request.comment
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到对应的会话记录"
            )
        
        return FeedbackResponse(
            status="success",
            message="反馈提交成功",
            feedback_id=None  # 可以后续返回反馈记录ID
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"提交反馈失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"提交失败: {str(e)}"
        )


@router.get("/stats", response_model=FeedbackStats, summary="反馈统计接口")
async def get_feedback_stats(
    days: int = 30,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user)
):
    """
    获取反馈统计信息
    
    - **days**: 统计天数（默认30天）
    """
    try:
        from datetime import datetime, timedelta
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # 查询反馈统计
        stmt = select(
            func.count(InteractionLog.id).label("total"),
            func.sum(func.case((InteractionLog.rating == 1, 1), else_=0)).label("positive"),
            func.sum(func.case((InteractionLog.rating == -1, 1), else_=0)).label("negative")
        ).where(
            InteractionLog.rating.isnot(None),
            InteractionLog.created_at >= start_date
        )
        
        result = await db.execute(stmt)
        stats = result.first()
        
        total_feedback = stats.total or 0
        positive_count = stats.positive or 0
        negative_count = stats.negative or 0
        
        positive_rate = positive_count / total_feedback if total_feedback > 0 else 0.0
        average_rating = (positive_count - negative_count) / total_feedback if total_feedback > 0 else 0.0
        
        return FeedbackStats(
            total_feedback=total_feedback,
            positive_count=positive_count,
            negative_count=negative_count,
            positive_rate=positive_rate,
            average_rating=average_rating
        )
        
    except Exception as e:
        logger.error(f"获取反馈统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计失败: {str(e)}"
        )
