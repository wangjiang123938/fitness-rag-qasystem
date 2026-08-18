import os
import random
#邮件发送的相关库
import smtplib
from email.mime.text import MIMEText

from users.dao import UsersDao
from users.utils.HashUtil import hash_password, verify_password
from common import RedisUtil
from users.utils.JWTUtil import create_access_token
from fastapi import  status


# 1、注册
# 发送注册邮件
def send_register_email(sendCodeEntity):
    email = sendCodeEntity.email
    username = sendCodeEntity.username
    # 1、验证邮箱号和用户名是否属于注册过的用户
    if UsersDao.check_email(email):
        return {
            "code": 500,
            "message": "邮箱已存在",
            "data": None
        }
    if UsersDao.check_username(username):
        return {
            "code": 500,
            "message": "用户名已存在",
            "data": None
        }
    else:
        # 2、发送注册邮件
        # 发邮件
        # 1、随机生成4位验证码数字
        code = ""
        for i in range(4):
            # 随机生成0-9的随机数
            code += str(int(random.random() * 10))
        # 2、配置发送信息
        # 发件人信息【发件方邮箱号】
        sender = os.getenv("SENDER_EMAIL")
        # 发件人密码【授权码】
        sender_pwd = os.getenv("SENDER_EMAIL_PASSWORD")
        # 邮件主题
        subject = "健知提醒您~"
        # 邮件内容
        content = f"您的验证码是：{code}，过期时间为60s"

        # 创建邮件对象【本质不是发送邮件的，只是将发送邮件的信息写在这个对象里】
        message = MIMEText(content, "plain", "utf-8")  # 输出的是纯文本
        # 发件人信息
        message["From"] = sender
        # 收件人信息
        message["To"] = email
        # 邮件主题
        message["Subject"] = subject
        try:
            # 创建SMTP对象【发送邮件的对象】
            smtp = smtplib.SMTP(
                host=os.getenv("SMTP_HOST"),
                port=int(os.getenv("SMTP_PORT"))
            )
            # 开启邮件发送服务TLS
            smtp.starttls()

            # 验证发送方和发送方的授权码是否匹配
            smtp.login(sender, sender_pwd)

            # 发送邮件【参数：发送方，接收方，邮件对象，】—— sendmail 发送邮件的方法
            smtp.sendmail(sender, email, message.as_string())

            # 发送成功后退出
            smtp.quit()

            # 把验证码存入redis中
            # 创建redis对象
            from common import RedisUtil
            r = RedisUtil.get_redis_conn()
            # redis存入数据通过key-value存储 ——取值通过key实现
            r.set(email, code, 60)  # 旧版本setex(key,过期时间，value)

            return {
                "code": 200,
                "message": "验证码发送成功",
                "data": None
            }
        except Exception as e:
            print("验证码发送失败，邮箱号不存在")
            return {
                "code": 500,
                "message": f"验证码发送失败，邮箱号不存在 {str(e)}",
                "data": None
            }


# 验证注册验证码
def check_register_code(checkRegisterCodeEntity):
    # 取出用户传过来的邮信息
    username = checkRegisterCodeEntity.username
    email = checkRegisterCodeEntity.email
    code = checkRegisterCodeEntity.code
    password = hash_password(checkRegisterCodeEntity.password)

    # 通过用户输入的邮箱号，从redis中取出验证码对象
    r = RedisUtil.get_redis_conn()
    # 从redis取出验证码
    r_code = r.get(email)  # 通过key取出对应的value
    print("redis:", type(r_code))
    print("user_input:", type(code))
    # 取出验证码后关闭redis连接
    RedisUtil.close_redis_conn(r)
    if r_code is None:
        return {
            "code": 500,
            "message": "验证码已过期",
            "data": None,
        }
    # 进行验证码的比对
    elif r_code != code:
        return {
            "code": 500,
            "message": "验证码不正确",
            "data": None,
        }
    elif r_code == code:
        # 验证码正确时添加用户数据
        try:
            result = UsersDao.register(username=username, email=email, password=password, role_name="user",nickname=username)
            if result:
                return {
                    "code": 200,
                    "message": "注册成功",
                    "data": username,
                }
            else:
                return {
                    "code": 500,
                    "message": "注册失败！用户已存在",
                    "data": None,
                }
        except Exception as e:
            print(e)
            return {
                "code": 500,
                "message": f"注册失败！{str(e)}",
                "data": None,
            }


# 2、登录
# 1）邮箱验证码登录方式
# 发送登录邮件
def send_login_email(email):
    # 1、验证邮箱号是否属于注册过的用户
    # 如果有邮箱号数据，返回的是一个列表，如果没有数据，返回的是一个元组
    # 从数据库中取出当前邮箱号对应的用户名
    result = UsersDao.check_email(email)
    print("result:", result)
    print("type(result):", type(result))
    # reult是一个列表[{'users_id': 16, 'username': '双汇王中王女士', 'email': '1044716644@qq.com', 'create_time': datetime.datetime(2026, 8, 3, 12, 36, 36)}]

    # isinstance(a,b)判断对象a是否属于某个类型b【返回True/False】
    # if isinstance(result, list):  # isinstance判断对象是否属于某个类型【返回True/False】
    #     username = result[0]['username']
    #     flag = True
    # 2、根据结果判定是否需要发邮件
    if not result:
        # 不发邮件
        return {
            # 响应码
            "code": 500,
            # 响应信息
            "message": "账号不存在",
            # 响应数据
            "data": None
        }
    # 发邮件
    username = result['username']
    print("username:", username)
    # 1、随机生成4位验证码数字
    code = ""
    for i in range(4):
        # 随机生成0-9的随机数
        code += str(int(random.random() * 10))
    # 2、配置发送信息
    # 发件人信息【发件方邮箱号】
    sender = os.getenv("SENDER_EMAIL")
    # 发件人密码【授权码】
    sender_pwd = os.getenv("SENDER_EMAIL_PASSWORD")
    # 邮件主题
    subject = "健知提醒您~"
    # 邮件内容
    content = f"您的验证码是：{code}，过期时间为60s"

    # 创建邮件对象【本质不是发送邮件的，只是将发送邮件的信息写在这个对象里】
    message = MIMEText(content, "plain", "utf-8")  # 输出的是纯文本
    # 发件人信息
    message["From"] = sender
    # 收件人信息
    message["To"] = email
    # 邮件主题
    message["Subject"] = subject
    try:
        # 创建SMTP对象【发送邮件的对象】
        smtp = smtplib.SMTP(
            host=os.getenv("SMTP_HOST"),
            port=int(os.getenv("SMTP_PORT"))
        )
        # 开启邮件发送服务TLS
        smtp.starttls()

        # 验证发送方和发送方的授权码是否匹配
        smtp.login(sender, sender_pwd)

        # 发送邮件【参数：发送方，接收方，邮件对象，】—— sendmail 发送邮件的方法
        smtp.sendmail(sender, email, message.as_string())

        # 发送成功后退出
        smtp.quit()

        # 把验证码存入redis中
        # 创建redis对象
        r = RedisUtil.get_redis_conn()
        # redis存入数据通过key-value存储 ——取值通过key实现
        r.set(email, code, 60)  # 旧版本setex(key,过期时间，value)

        return {
            "code": 200,
            "message": "验证码发送成功",
            "data": username,
        }
    except Exception as e:
        print("验证码发送失败")
        return {
            "code": 500,
            "message": str(e),
            "data": None
        }


# if __name__ == '__main__':
#     print(send_login_email("1044716644@qq.com"))


# 验证登录验证码
def check_login_code(checkLoginCodeEntity):
    # 取出用户传递过来的邮箱号、验证码和用户名
    email = checkLoginCodeEntity.email
    input_code = checkLoginCodeEntity.code
    # 查询用户
    current_user = UsersDao.get_user_by_email(email)
    # 通过用户输入的邮箱号，从redis中取出验证码对象
    r = RedisUtil.get_redis_conn()
    # 从redis取出验证码
    r_code = r.get(email)  # 通过key取出对应的value
    # 取出验证码后关闭redis连接
    RedisUtil.close_redis_conn(r)
    if r_code is None:
        return {
            "code": 500,
            "message": "验证码已过期",
            "data": None,
        }
    # 进行验证码的比对
    if r_code != input_code:
        return {
            "code": 500,
            "message": "验证码不正确",
            "data": None,
        }
    # 比对成功后生成token
    token = create_access_token(current_user)
    #保存token
    UsersDao.save_token_to_redis(current_user['user_id'], token)
    return {
        "code": 200,
        "message": "验证码正确，登录成功！",
        "data": {
            "token_type": "bearer",
            "token": token,
            "nickname": current_user['nickname'],
        },
    }


# 2）密码登录方式
# 查询用户信息根据用户名
def password_login(users):
    # 查询用户【{"user_id":xxx, "username":xxx, "password":xxx}】
    username = users.username
    password = users.password
    print("🔍 用户名:", username, "密码:", password)
    current_user = UsersDao.get_user_by_username(username)
    print("🔍 拿到的用户数据:", current_user)  # <--- 加上这一行
    print("🔍 数据的类型:", type(current_user))
    # 判断用户是否存在且密码是否正确
    print(f"前端传入的明文: {password}")

    if not current_user and not verify_password(password, current_user['password']):
        print(f"数据库存的密文: {current_user['password']}")
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    # 生成token，如果数据库没有存储角色信息，则默认为"user"
    token = create_access_token(current_user)
    # 保存token
    # 取user_id
    user_id = current_user['user_id']
    UsersDao.save_token_to_redis(user_id, token)
    return {
        "code": 200,
        "message": "登录成功",
        "data": {
            "token_type": "bearer",
            "token": token,
            "username": current_user['username'],
            "nickname": current_user['nickname'],
        }
    }


# 3、用户退出登录时删除token
def delete_token(username):
    print(f"删除用户{username}的token")
    rs = UsersDao.delete_token(username)
    if rs:
        return {
            "code": 200,
            "message": "后端token删除成功",
            "data": None
        }
    return {
        "code": 500,
        "message": "后端token删除失败",
        "data": None
    }

#4、获取用户资料信息
def get_current_user(username):
    current_user = UsersDao.get_user_by_username(username)
    return {
        "code": 200,
        "message": "获取用户信息成功",
        "data": current_user
    }

if __name__ == '__main__':
    print(get_current_user("1044716644@qq.com"))

# 5、修改用户名
def update_nickname(nickname, displayNickname,username):
    result=UsersDao.update_nickname(nickname, displayNickname,username)
    if result:
        return {
            "code": 200,
            "message": "昵称修改成功",
            "data": displayNickname
        }
    return {
        "code": 500,
        "message": "昵称修改失败",
        "data": None
    }
if __name__ == '__main__':
    print(update_nickname("USER", "user","user"))
