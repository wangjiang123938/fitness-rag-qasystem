from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from jose import JWTError, jwt
import os
from dotenv import load_dotenv

load_dotenv()


def create_access_token(data: dict) -> str:
    copy_data = data.copy()
    # 设置token到什么时间过期 = 当前时间 + 设置的过期时间
    expire = datetime.now(timezone.utc) + timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")))
    # 修改copy_data数据，添加过期时间 --- exp: 过期时间, iat: token生成时间
    copy_data.update({"exp": expire,"iat": datetime.now(timezone.utc),})
    # 生成token
    return jwt.encode(
        claims=copy_data,  # 数据
        key=os.getenv("SECRET_KEY"),  # 密钥
        algorithm=os.getenv("ALGORITHM"),  # 算法
    )


# 验证token
def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, key=os.getenv("SECRET_KEY"), algorithms=[os.getenv("ALGORITHM")])
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="token已过期或错误")


if __name__ == '__main__':
    data = {'user_id': 3, 'username': 'wjr', 'email': '1044716644@qq.com', 'password': '$2b$12$zmiGWMkBTNwg76opgQQCYOgub4qQiAleCEzpbcG5yLSwJHUZAlb4O', 'role_name': 'user'}
    token = create_access_token(data)
    # print(token)
    # delete_token(data['user_id'])
    print(verify_token(token))

# 用户登出时删除token
def delete_token(token: str) -> None:
    return delete_token(token)
