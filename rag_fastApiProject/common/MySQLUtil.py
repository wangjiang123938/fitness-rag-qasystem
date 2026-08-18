import pymysql
import os
from dotenv import load_dotenv
load_dotenv()

#创建获取连接的函数
def get_mysql_conn():
    return pymysql.connect(
        #连接数据库的ip地址【获取.env文件中的数据】
        host=os.getenv("MYSQL_HOST"),
        #连接数据库的端口号
        port=int(os.getenv("MYSQL_PORT")),
        #连接数据库的用户名
        user=os.getenv("MYSQL_USER"),
        #连接数据库的密码
        password=os.getenv("MYSQL_PASSWORD"),
        #连接数据库的名称
        database=os.getenv("MYSQL_DATABASE"),
        #连接数据库的字符集编码
        charset=os.getenv("MYSQL_CHARSET"),
        #以dict的方式返回查询结果
        cursorclass=pymysql.cursors.DictCursor
    )

#创建关闭连接的函数
def close_mysql_conn(cur,conn):
    cur.close()
    conn.close()
