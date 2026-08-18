import os

from fastapi import APIRouter

from users.entity.CheckCodeEntity import RegisterCodeEntity, LoginCodeEntity
from users.entity.UsersEntity import LoginEntity, CurrentUserEntity, SendCodeEntity, GetUserInfoEntity
from users.service import UsersService
from fastapi import Depends
from users.dao import UsersDao
from users.utils.RolePermission import require_role


users_router = APIRouter()


# 1、用户注册请求
# 接收发送注册验证码请求
@users_router.post(
    # 请求路径
    path="/registerEmail",
    # 接口摘要
    summary="发送验证码",
    # 接口详细描述
    description="""
        给用户输入的邮箱号发送验证码，有一个参数email，表示用户输入的邮箱号信息
        访问路径：http://localhost:8000/users/sendEmail
        请求参数：
            email:字符串类型，用户输入的邮箱号
            username:字符串类型，用户输入的用户名
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def register_email(sendCodeEntity: SendCodeEntity):
    # 调用service层发送邮件方法【规定了如何响应请求】
    # 服务层方法的返回值就是直接返回给客户端请求的响应数据【这里要进行对用户输入的密码加密操作并且存入数据库】
    return UsersService.send_register_email(sendCodeEntity)


# 验证用户输入的验证码
@users_router.post(
    path="/checkCode2",
    summary="验证验证码",
    description="""
        验证用户输入的验证码，有一个参数CheckCodeEntity，表示用户输入的邮箱号和验证码信息
        访问路径：http://localhost:8000/users/checkCode
        请求参数：
            username:字符串类型，用户输入的用户名
            email:字符串类型，用户输入的邮箱号
            code:字符串类型，用户输入的验证码
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def check_code2(checkRegisterCodeEntity: RegisterCodeEntity):
    return UsersService.check_register_code(checkRegisterCodeEntity)


# 2、用户登录请求
# 1）邮箱验证码登录方式
# 接收发送登录验证码请求
@users_router.get(
    # 请求路径
    path="/sendEmail",
    # 接口摘要
    summary="发送验证码",
    # 接口详细描述
    description="""
        给用户输入的邮箱号发送验证码，有一个参数email，表示用户输入的邮箱号信息
        访问路径：http://localhost:8000/users/sendEmail
        请求参数：
            email:字符串类型，用户输入的邮箱号
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def send_email(email: str):
    # 调用service层发送邮件方法【规定了如何响应请求】
    # 服务层方法的返回值就是直接返回给客户端请求的响应数据
    return UsersService.send_login_email(email)


# 验证用户输入的验证码
@users_router.post(
    path="/checkCode",
    summary="验证验证码",
    description="""
        验证用户输入的验证码，有一个参数CheckCodeEntity，表示用户输入的邮箱号和验证码信息
        访问路径：http://localhost:8000/users/checkCode
        请求参数：
            email:字符串类型，用户输入的邮箱号
            code:字符串类型，用户输入的验证码
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def check_code(checkLoginCodeEntity: LoginCodeEntity):
    return UsersService.check_login_code(checkLoginCodeEntity)


# 2）密码登录方式
# 接收登录请求
@users_router.post(
    path="/passwordLogin",
    summary="密码登录",
    description="""
        用户登录，有一个参数LoginEntity，表示用户输入的用户名和密码信息
        访问路径：http://localhost:8080
        请求参数：
            username:字符串类型，用户输入的用户名
            password:字符串类型，用户输入的密码
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def password_login(users: LoginEntity):
    return UsersService.password_login(users)



# 3、获取用户信息请求
@users_router.get("/getCurrentUser")
def get_current_user(
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return UsersService.get_current_user(username=current_user['username'])



if __name__ == '__main__':
    print(get_current_user("wjr@163.com").get("data"))



# 4、删除用户token请求
@users_router.delete("/deleteToken")
def delete_token(
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return UsersService.delete_token(current_user['username'])



# 5、修改个人资料请求
@users_router.put("/UpdateNickname")
def update_nick_name(
        nickname: str,
        displayNickname: str,
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return UsersService.update_nickname(nickname, displayNickname, current_user['username'])

