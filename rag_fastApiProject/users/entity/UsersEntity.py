from datetime import datetime

from pydantic import BaseModel, Field


# 1、注册用户名、邮箱号
class SendCodeEntity(BaseModel):
    email: str = Field(..., title="邮箱号")
    username: str = Field(..., title="用户名")


# 2、登录用户名、邮箱号、密码
class LoginEntity(BaseModel):
    username: str = Field(..., title="用户名")
    password: str = Field(..., title="密码")


# 3、Token
class TokenEntity(BaseModel):
    access_token: str = Field(..., title="访问令牌")
    token_type: str = "bearer"


# 4、JWT中当前用户信息
class CurrentUserEntity(BaseModel):
    user_id: int = Field(..., title="用户ID")
    username: str = Field(..., title="用户名")
    role_name: str = Field(..., title="角色名")


# 、获取用户信息
class GetUserInfoEntity(BaseModel):
    user_id: int = Field(..., title="用户ID")
    username: str = Field(..., title="用户名")
    email: str = Field(..., title="邮箱号")
    is_active: bool
    is_superuser: bool
    created_at: datetime
