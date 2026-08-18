#1、导入密码加密处理模块
from passlib.context import CryptContext

#2、创建加密对象
pwd_context=CryptContext(schemes=["bcrypt"], deprecated="auto")

#3、创建加密函数【密码hash工具】，将明文密码 -- 使用salt【盐】、随机生成的、它会在比对的时候自己帮我们记住 -- >密文密码
def hash_password(password:str) -> str:
    #对明文密码进行哈希处理，返回密文密码
    return pwd_context.hash(password)#每次生成的密文密码都不同，因为它们使用的salt【盐】不同，但是在比对时，它会自动使用正确的salt【盐】进行比对

#4、密码比对，明文密码加密再与密文密码比对
def verify_password(plain_password: str, hashed_password: str) -> bool:
    #对明文密码进行比对，返回布尔值
    return pwd_context.verify(plain_password, hashed_password)

if __name__ == '__main__':
    print(hash_password("123"))
    "$12$zmiGWMkBTNwg76opgQQCYOgub4qQiAleCEzpbcG5yLSwJHUZAlb4O"
