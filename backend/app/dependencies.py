"""
应用依赖项
"""
from app.core.orchestrator import orchestrator
from app.utils.logger import logger


async def startup_event():
    """应用启动事件"""
    logger.info("应用启动中...")
    try:
        await orchestrator.initialize()
        logger.info("应用启动完成")
    except Exception as e:
        logger.error(f"应用启动失败: {e}")
        raise


async def shutdown_event():
    """应用关闭事件"""
    logger.info("应用关闭中...")
    try:
        await orchestrator.close()
        logger.info("应用关闭完成")
    except Exception as e:
        logger.error(f"应用关闭失败: {e}")

