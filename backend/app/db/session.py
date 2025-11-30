"""
数据库会话管理
"""
from app.db.base import AsyncSessionLocal, engine, Base
from app.utils.logger import logger


async def init_db():
    """
    初始化数据库（创建表）
    """
    async with engine.begin() as conn:
        # 导入所有模型以确保它们被注册
        from app.schemas.user import User
        from app.schemas.interaction_log import InteractionLog
        
        # 创建所有表
        await conn.run_sync(Base.metadata.create_all)
        logger.info("数据库表创建完成")


async def close_db():
    """
    关闭数据库连接
    """
    await engine.dispose()
    logger.info("数据库连接已关闭")

