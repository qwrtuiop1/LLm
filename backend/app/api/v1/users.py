"""
用户管理API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr

from app.schemas.user import User
from app.schemas.auth import UserInfo
from app.api.deps import get_db_session, get_current_user_required
from app.utils.auth import get_password_hash, verify_password
from app.utils.logger import logger

router = APIRouter()


def require_admin(current_user: User = Depends(get_current_user_required)) -> User:
    """要求管理员权限"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


class UserUpdateRequest(BaseModel):
    """用户更新请求模型"""
    email: Optional[EmailStr] = None
    role: Optional[str] = Field(None, description="角色：engineer 或 admin")
    password: Optional[str] = Field(None, description="新密码", min_length=6, max_length=100)


class UserListResponse(BaseModel):
    """用户列表响应模型"""
    users: List[UserInfo]
    total: int
    page: int
    page_size: int


@router.get("", response_model=UserListResponse, summary="获取用户列表")
async def get_users(
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(20, description="每页数量", ge=1, le=100),
    role: Optional[str] = Query(None, description="角色过滤"),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin),
):
    """
    获取用户列表
    
    需要管理员权限
    """
    try:
        # 构建查询
        stmt = select(User)
        if role:
            stmt = stmt.where(User.role == role)
        
        # 计算总数
        from sqlalchemy import func
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total = total_result.scalar()
        
        # 分页查询
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        users = result.scalars().all()
        
        return UserListResponse(
            users=[
                UserInfo(
                    id=user.id,
                    username=user.username,
                    email=user.email,
                    role=user.role
                )
                for user in users
            ],
            total=total,
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        logger.error(f"获取用户列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )


@router.get("/{user_id}", response_model=UserInfo, summary="获取用户信息")
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user_required),
):
    """
    获取指定用户信息
    
    普通用户只能查看自己的信息，管理员可以查看所有用户
    """
    try:
        # 非管理员只能查看自己的信息
        if current_user.role != "admin" and current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权查看其他用户信息"
            )
        
        stmt = select(User).where(User.id == user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        return UserInfo(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取用户信息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )


@router.put("/{user_id}", response_model=UserInfo, summary="更新用户信息")
async def update_user(
    user_id: int,
    request: UserUpdateRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user_required),
):
    """
    更新用户信息
    
    普通用户只能更新自己的信息（不能修改角色），管理员可以更新所有用户
    """
    try:
        # 非管理员只能更新自己的信息
        if current_user.role != "admin" and current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改其他用户信息"
            )
        
        stmt = select(User).where(User.id == user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 非管理员不能修改角色
        if current_user.role != "admin" and request.role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改角色"
            )
        
        # 更新字段
        if request.email is not None:
            user.email = request.email
        if request.role is not None and current_user.role == "admin":
            if request.role not in ["engineer", "admin"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="角色必须是 engineer 或 admin"
                )
            user.role = request.role
        if request.password:
            user.password_hash = get_password_hash(request.password)
        
        await db.flush()
        await db.refresh(user)
        
        logger.info(f"用户信息已更新: {user.username} (ID: {user_id})")
        
        return UserInfo(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新用户信息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新失败: {str(e)}"
        )


@router.delete("/{user_id}", summary="删除用户")
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_admin),
):
    """
    删除用户
    
    需要管理员权限
    不能删除自己
    """
    try:
        if current_user.id == user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能删除自己的账户"
            )
        
        stmt = select(User).where(User.id == user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        await db.delete(user)
        await db.flush()
        
        logger.info(f"用户已删除: {user.username} (ID: {user_id})")
        
        return {
            "status": "success",
            "message": "用户已删除"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除用户失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除失败: {str(e)}"
        )

