import redis
import os
from dotenv import load_dotenv
load_dotenv()

#创建获取Redis连接的函数
def get_redis_conn():
    return redis.Redis(
        # 连接redis的ip地址
        host=os.getenv("REDIS_HOST"),
        # 端口
        port=int(os.getenv("REDIS_PORT")),
        # 密码
        password=os.getenv("REDIS_PASSWORD"),
        # 选择数据库
        db=int(os.getenv("REDIS_DB")),
        # 使用协议2
        protocol=2,
        # 转码
        decode_responses=True
    )

#创建关闭连接的函数
def close_redis_conn(conn):
    conn.close()




