from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from users.utils.JWTUtil import verify_token
from users.dao import UsersDao

#创建一个oauth2的实例，用来获取端点
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/passwordLogin")


#解码token并获取用户信息
def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> dict:
    # 定义认证异常
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exception
    # 解析token，获取用户数据
    payload = verify_token(token)
    if payload is None:
        raise credentials_exception
    print(payload)
    user_id = payload["user_id"]
    print(user_id)
    redis_token = UsersDao.get_token_by_user_id(user_id)
    print(redis_token)

    if token != redis_token:
        raise credentials_exception
    return payload



if __name__ == '__main__':
    print(get_current_user("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjozLCJ1c2VybmFtZSI6IndqciIsImVtYWlsIjoiMTA0NDcxNjY0NEBxcS5jb20iLCJwYXNzd29yZCI6IiQyYiQxMiR6bWlHV01rQlROd2c3Nm9wZ1FRQ1lPZ3ViNHFRaUFsZUNFenBiY0c1eUxTd0pIVVpBbGI0TyIsInJvbGVfbmFtZSI6InVzZXIiLCJleHAiOjE3ODY2MDAzNjYsImlhdCI6MTc4NjU5ODU2Nn0.aCJ364Cn5FI8K_XGScId4__mPPiHS_Ja7webfSiP-vM"))