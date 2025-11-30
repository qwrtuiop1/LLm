"""
数据库初始化脚本
创建所有表结构
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.db.base import Base, engine
from app.schemas.user import User
from app.schemas.interaction_log import InteractionLog
from app.utils.logger import logger
from app.utils.auth import get_password_hash


async def init_db():
    """初始化数据库，创建所有表"""
    try:
        logger.info("开始初始化数据库...")
        
        # 创建所有表
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("数据库表创建成功")
        
        # 创建默认管理员用户（如果不存在）
        from sqlalchemy.ext.asyncio import AsyncSession
        from sqlalchemy import select
        from app.db.base import AsyncSessionLocal
        
        async with AsyncSessionLocal() as session:
            # 检查是否已存在admin用户
            stmt = select(User).where(User.username == "admin")
            result = await session.execute(stmt)
            admin_user = result.scalar_one_or_none()
            
            if not admin_user:
                # 创建默认管理员用户
                default_password = "admin123"  # 生产环境应使用环境变量
                admin_user = User(
                    username="admin",
                    email="admin@example.com",
                    password_hash=get_password_hash(default_password),
                    role="admin"
                )
                session.add(admin_user)
                await session.commit()
                logger.info("默认管理员用户创建成功 (username: admin, password: admin123)")
            else:
                logger.info("管理员用户已存在，跳过创建")
        
        logger.info("数据库初始化完成")
        
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(init_db())
