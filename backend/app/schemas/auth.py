"""
认证相关的Pydantic模型
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class LoginRequest(BaseModel):
    """登录请求模型"""
    username: str = Field(..., description="用户名", min_length=1, max_length=50)
    password: str = Field(..., description="密码", min_length=6, max_length=100)


class RegisterRequest(BaseModel):
    """注册请求模型"""
    username: str = Field(..., description="用户名", min_length=1, max_length=50)
    email: Optional[EmailStr] = Field(None, description="邮箱")
    password: str = Field(..., description="密码", min_length=6, max_length=100)
    role: str = Field("engineer", description="角色：engineer 或 admin")


class TokenResponse(BaseModel):
    """令牌响应模型"""
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field("bearer", description="令牌类型")
    expires_in: int = Field(..., description="过期时间（秒）")


class UserInfo(BaseModel):
    """用户信息模型"""
    id: int
    username: str
    email: Optional[str]
    role: str
    
    class Config:
        from_attributes = True






