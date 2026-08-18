from pydantic import BaseModel,Field

#这里进行接收用户输入的验证码
#1、注册用户名、邮箱号、密码
class RegisterCodeEntity(BaseModel):
    username: str
    email: str
    code: str
    password: str

#2、登录验证码
class LoginCodeEntity(BaseModel):
    email: str = Field(..., title="邮箱号")
    code: str = Field(..., title="验证码")