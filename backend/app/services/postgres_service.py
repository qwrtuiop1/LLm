"""
PostgreSQL服务（通过SQLAlchemy ORM，这里提供一些便捷方法）
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.base import get_db
from app.schemas.interaction_log import InteractionLog
from app.schemas.user import User
from app.utils.logger import logger
from app.utils.exceptions import DatabaseError


class PostgresService:
    """PostgreSQL服务类（提供便捷方法）"""
    
    @staticmethod
    async def save_interaction_log(
        session: AsyncSession,
        session_id: str,
        user_id: Optional[int],
        query: str,
        answer: Optional[str] = None,
        sources: Optional[Dict[str, Any]] = None
    ) -> InteractionLog:
        """
        保存交互日志
        
        Args:
            session: 数据库会话
            session_id: 会话ID
            user_id: 用户ID
            query: 用户查询
            answer: AI回答
            sources: 来源信息
            
        Returns:
            创建的交互日志记录
        """
        try:
            log = InteractionLog(
                session_id=session_id,
                user_id=user_id,
                query=query,
                answer=answer,
                sources=sources
            )
            session.add(log)
            await session.flush()
            await session.refresh(log)
            return log
        except Exception as e:
            logger.error(f"保存交互日志失败: {e}")
            raise DatabaseError(f"保存交互日志失败: {str(e)}")
    
    @staticmethod
    async def update_interaction_feedback(
        session: AsyncSession,
        session_id: str,
        rating: int,
        comment: Optional[str] = None
    ) -> bool:
        """
        更新交互日志的反馈信息
        
        Args:
            session: 数据库会话
            session_id: 会话ID
            rating: 评分（1或-1）
            comment: 评论
            
        Returns:
            是否更新成功
        """
        try:
            stmt = select(InteractionLog).where(
                InteractionLog.session_id == session_id
            ).order_by(InteractionLog.created_at.desc()).limit(1)
            
            result = await session.execute(stmt)
            log = result.scalar_one_or_none()
            
            if log:
                log.rating = rating
                log.comment = comment
                await session.flush()
                return True
            return False
        except Exception as e:
            logger.error(f"更新反馈失败: {e}")
            raise DatabaseError(f"更新反馈失败: {str(e)}")
    
    @staticmethod
    async def get_interaction_history(
        session: AsyncSession,
        session_id: str,
        limit: int = 50
    ) -> List[InteractionLog]:
        """
        获取交互历史记录
        
        Args:
            session: 数据库会话
            session_id: 会话ID
            limit: 返回记录数限制
            
        Returns:
            交互日志列表
        """
        try:
            stmt = select(InteractionLog).where(
                InteractionLog.session_id == session_id
            ).order_by(InteractionLog.created_at.desc()).limit(limit)
            
            result = await session.execute(stmt)
            return list(result.scalars().all())
        except Exception as e:
            logger.error(f"获取交互历史失败: {e}")
            raise DatabaseError(f"获取交互历史失败: {str(e)}")
    
    @staticmethod
    async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        try:
            stmt = select(User).where(User.id == user_id)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"获取用户失败: {e}")
            raise DatabaseError(f"获取用户失败: {str(e)}")


# 服务实例（静态方法，不需要实例化）
postgres_service = PostgresService()

