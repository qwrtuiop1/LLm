"""API v1 路由"""
from fastapi import APIRouter
from app.api.v1 import chat, knowledge, data, feedback, auth, admin, users, history

# 创建v1路由组
api_router = APIRouter()

# 注册各个子路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(chat.router, prefix="/chat", tags=["聊天"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["知识图谱"])
api_router.include_router(data.router, prefix="/data", tags=["数据查询"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["反馈"])
api_router.include_router(history.router, prefix="/history", tags=["交互历史"])
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])
api_router.include_router(admin.router, prefix="/admin", tags=["系统管理"])
