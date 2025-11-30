"""
API依赖项（认证、数据库会话等）
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.base import get_db
from app.schemas.user import User
from app.utils.auth import verify_jwt_token

# HTTP Bearer认证
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    获取当前用户（认证依赖）
    
    如果提供了JWT令牌，验证并返回用户信息
    如果没有提供令牌，返回None（允许匿名访问）
    """
    if credentials is None:
        # 允许匿名访问（开发阶段）
        return None
    
    try:
        token = credentials.credentials
        payload = verify_jwt_token(token)
        
        if payload is None:
            # 令牌无效，但不抛出异常（允许匿名访问）
            return None
        
        # 从payload中获取用户ID
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        # 查询用户
        stmt = select(User).where(User.id == int(user_id))
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        return user
        
    except Exception as e:
        # 验证失败，返回None（允许匿名访问）
        return None


async def get_current_user_required(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    获取当前用户（必需认证）
    
    如果未提供有效令牌，抛出401异常
    """
    user = await get_current_user(credentials, db)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="需要认证",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_db_session() -> AsyncSession:
    """
    获取数据库会话（依赖注入）
    """
    async for session in get_db():
        yield session

