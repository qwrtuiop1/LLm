"""
系统管理与日志查看API路由（需要管理员权限）
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import Optional, List
from datetime import datetime, timedelta

from app.schemas.user import User
from app.schemas.interaction_log import InteractionLog
from app.api.deps import get_db_session, get_current_user_required
from app.services.postgres_service import postgres_service
from app.services.neo4j_service import neo4j_service
from app.services.influxdb_service import influxdb_service
from app.utils.logger import logger
from pathlib import Path

router = APIRouter()


def require_admin(current_user: User = Depends(get_current_user_required)) -> User:
    """要求管理员权限"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


@router.get("/logs", summary="查看系统日志")
async def get_system_logs(
    lines: int = Query(100, description="返回的行数", ge=1, le=1000),
    level: Optional[str] = Query(None, description="日志级别：DEBUG, INFO, WARNING, ERROR"),
    current_user: User = Depends(require_admin),
):
    """
    获取系统日志（从日志文件读取）
    
    需要管理员权限
    """
    try:
        from app.config import settings
        
        log_file = Path(settings.LOG_FILE) if settings.LOG_FILE else None
        
        if not log_file or not log_file.exists():
            return {
                "logs": [],
                "message": "日志文件不存在或未配置"
            }
        
        # 读取日志文件最后N行
        with open(log_file, "r", encoding="utf-8") as f:
            all_lines = f.readlines()
        
        # 过滤日志级别
        if level:
            filtered_lines = [line for line in all_lines if f" - {level} - " in line]
        else:
            filtered_lines = all_lines
        
        # 返回最后N行
        logs = filtered_lines[-lines:] if len(filtered_lines) > lines else filtered_lines
        
        return {
            "logs": logs,
            "total_lines": len(filtered_lines),
            "returned_lines": len(logs)
        }
        
    except Exception as e:
        logger.error(f"读取系统日志失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"读取日志失败: {str(e)}"
        )


@router.get("/interaction-logs", summary="查看交互日志")
async def get_interaction_logs(
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(20, description="每页数量", ge=1, le=100),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    user_id: Optional[int] = Query(None, description="用户ID"),
    rating: Optional[int] = Query(None, description="评分过滤：1或-1"),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin),
):
    """
    获取交互日志列表
    
    需要管理员权限
    """
    try:
        # 构建查询
        stmt = select(InteractionLog)
        
        # 添加过滤条件
        if start_date:
            stmt = stmt.where(InteractionLog.created_at >= start_date)
        if end_date:
            stmt = stmt.where(InteractionLog.created_at <= end_date)
        if user_id:
            stmt = stmt.where(InteractionLog.user_id == user_id)
        if rating is not None:
            stmt = stmt.where(InteractionLog.rating == rating)
        
        # 计算总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total = total_result.scalar()
        
        # 分页查询
        stmt = stmt.order_by(desc(InteractionLog.created_at))
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        
        result = await db.execute(stmt)
        logs = result.scalars().all()
        
        return {
            "logs": [
                {
                    "id": log.id,
                    "session_id": log.session_id,
                    "user_id": log.user_id,
                    "query": log.query,
                    "answer": log.answer[:200] if log.answer else None,  # 截断长文本
                    "rating": log.rating,
                    "comment": log.comment,
                    "created_at": log.created_at
                }
                for log in logs
            ],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        logger.error(f"查询交互日志失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )


@router.get("/stats", summary="系统统计信息")
async def get_system_stats(
    days: int = Query(7, description="统计天数", ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin),
):
    """
    获取系统统计信息
    
    需要管理员权限
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # 总用户数
        user_count_stmt = select(func.count(User.id))
        user_result = await db.execute(user_count_stmt)
        total_users = user_result.scalar()
        
        # 总交互数
        interaction_count_stmt = select(func.count(InteractionLog.id)).where(
            InteractionLog.created_at >= start_date
        )
        interaction_result = await db.execute(interaction_count_stmt)
        total_interactions = interaction_result.scalar()
        
        # 反馈统计
        positive_feedback_stmt = select(func.count(InteractionLog.id)).where(
            InteractionLog.rating == 1,
            InteractionLog.created_at >= start_date
        )
        negative_feedback_stmt = select(func.count(InteractionLog.id)).where(
            InteractionLog.rating == -1,
            InteractionLog.created_at >= start_date
        )
        
        positive_result = await db.execute(positive_feedback_stmt)
        negative_result = await db.execute(negative_feedback_stmt)
        positive_count = positive_result.scalar()
        negative_count = negative_result.scalar()
        
        total_feedback = positive_count + negative_count
        positive_rate = positive_count / total_feedback if total_feedback > 0 else 0.0
        
        # 每日交互统计（简化版，可以后续优化）
        daily_interactions = []
        for i in range(days):
            date = start_date + timedelta(days=i)
            next_date = date + timedelta(days=1)
            daily_stmt = select(func.count(InteractionLog.id)).where(
                InteractionLog.created_at >= date,
                InteractionLog.created_at < next_date
            )
            daily_result = await db.execute(daily_stmt)
            daily_interactions.append({
                "date": date.date().isoformat(),
                "count": daily_result.scalar()
            })
        
        return {
            "total_users": total_users,
            "total_interactions": total_interactions,
            "feedback_stats": {
                "total": total_feedback,
                "positive": positive_count,
                "negative": negative_count,
                "positive_rate": positive_rate
            },
            "daily_interactions": daily_interactions,
            "period_days": days
        }
        
    except Exception as e:
        logger.error(f"获取系统统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计失败: {str(e)}"
        )


@router.get("/config", summary="获取系统配置")
async def get_system_config(
    current_user: User = Depends(require_admin),
):
    """
    获取系统配置信息（需要管理员权限）
    
    返回系统的基本配置信息（不包含敏感信息）
    """
    try:
        from app.config import settings
        
        return {
            "app_name": settings.APP_NAME,
            "app_version": settings.APP_VERSION,
            "debug": settings.DEBUG,
            "max_concurrent_requests": settings.MAX_CONCURRENT_REQUESTS,
            "request_timeout": settings.REQUEST_TIMEOUT,
            "llm_model_name": settings.LLM_MODEL_NAME,
            "llm_model_path": "已配置" if settings.LLM_MODEL_PATH else "未配置",
            "databases": {
                "postgresql": "已配置",
                "neo4j": "已连接" if neo4j_service._connected else "未连接",
                "influxdb": "已连接" if influxdb_service._connected else "未连接",
                "minio": "已配置"
            }
        }
    except Exception as e:
        logger.error(f"获取系统配置失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取配置失败: {str(e)}"
        )


@router.get("/health", summary="系统健康检查")
async def get_system_health(
    current_user: User = Depends(require_admin),
):
    """
    获取系统健康状态（需要管理员权限）
    
    检查各个服务的连接状态
    """
    try:
        from app.db.base import engine
        from sqlalchemy import text
        
        health_status = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "services": {}
        }
        
        # 检查PostgreSQL
        try:
            async with engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
            health_status["services"]["postgresql"] = {"status": "healthy", "message": "连接正常"}
        except Exception as e:
            health_status["services"]["postgresql"] = {"status": "unhealthy", "message": str(e)}
            health_status["status"] = "degraded"
        
        # 检查Neo4j
        try:
            if neo4j_service._connected:
                health_status["services"]["neo4j"] = {"status": "healthy", "message": "连接正常"}
            else:
                health_status["services"]["neo4j"] = {"status": "unhealthy", "message": "未连接"}
                health_status["status"] = "degraded"
        except Exception:
            health_status["services"]["neo4j"] = {"status": "unhealthy", "message": "服务未初始化"}
            health_status["status"] = "degraded"
        
        # 检查InfluxDB
        try:
            if influxdb_service._connected:
                health_status["services"]["influxdb"] = {"status": "healthy", "message": "连接正常"}
            else:
                health_status["services"]["influxdb"] = {"status": "unhealthy", "message": "未连接"}
                health_status["status"] = "degraded"
        except Exception:
            health_status["services"]["influxdb"] = {"status": "unhealthy", "message": "服务未初始化"}
            health_status["status"] = "degraded"
        
        return health_status
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"健康检查失败: {str(e)}"
        )

