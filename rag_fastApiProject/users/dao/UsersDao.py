# 此包实现数据库操作功能【查询、插入、删除】
from common import MySQLUtil
from common import RedisUtil


# 1、注册时数据库操作

# 1)查询用户表中邮箱是否已存在
def check_email(email):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "SELECT * FROM users WHERE email=%s;"
        # 执行SQL语句
        cur.execute(sql, [email])
        # 获取查询结果
        results = cur.fetchone()  # fetchall表示获取所有结果
        return results
    except Exception as e:
        print(f"查询用户信息失败{e}")
        return None
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)


# 2)查询用户表中用户名是否已存在
def check_username(username):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "SELECT * FROM users WHERE username=%s;"
        # 执行SQL语句
        cur.execute(sql, [username])
        # 获取查询结果
        results = cur.fetchone()  # fetchall表示获取所有结果
        return results
    except Exception as e:
        print(f"查询用户信息失败{e}")
        return None
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)

# 4)查询用户表中用户整体是否已存在
def check_user(username, email):

    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "SELECT * FROM users WHERE username=%s AND email=%s;"
        # 执行SQL语句
        cur.execute(sql, [username, email])
        # 获取查询结果
        results = cur.fetchone()  # fetchall表示获取所有结果
        return results
    except Exception as e:
        print(f"查询用户信息失败{e}")
        return None
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)


# 3)注册用户账号【username、email、password】
def register(username, email):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = ""
        # 执行SQL语句
        cur.execute(sql, (username, email))
        # 提交数据
        conn.commit()
        # 注册成功返回 True
        return True
    except Exception as e:
        # 回滚数据，撤销上一步操作
        conn.rollback()
        # 注册失败返回 False
        return False
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)


# 2、登录时数据库操作
# 1)查询用户信息根据email
def get_user_by_email(email):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "SELECT user_id,username,email,password,role_name FROM users WHERE email=%s;"
        # 执行SQL语句
        cur.execute(sql, [email])
        # 获取查询结果
        result = cur.fetchone()  # fetchone表示获取一条结果
        return result
    except Exception as e:
        print(f"查询用户信息失败{e}")
        return None
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)


# 2)查询用户信息根据用户名和密码
def get_user_by_username_password(username, password):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "SELECT user_id,username,email,password,role_name ,nickname FROM users WHERE username=%s AND password=%s;"
        # 执行SQL语句
        cur.execute(sql, [username, password])
        # 获取查询结果
        result = cur.fetchone()  # fetchone表示获取一条结果
        return result
    except Exception as e:
        print(f"查询用户信息失败{e}")
        return None
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)


if __name__ == '__main__':
    print("current_user的信息", get_user_by_email("1044716644@qq.com"))


# 3、根据user_id查询用户信息
def get_user_by_user_id(user_id):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    # 编写SQL语句
    sql = "SELECT user_id,username,email,password,role_name FROM users WHERE user_id=%s;"
    # 执行SQL语句
    cur.execute(sql, [user_id])
    # 获取查询结果
    result = cur.fetchone()  # fetchone表示获取一条结果
    # 关闭连接
    MySQLUtil.close_mysql_conn(cur, conn)
    return result


# 4、根据username查询用户信息
def get_user_by_username(username):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "SELECT user_id,username,email,password,role_name ,nickname FROM users WHERE username=%s;"
        # 执行SQL语句
        cur.execute(sql, [username])
        # 获取查询结果
        result = cur.fetchone()  # fetchone表示获取一条结果
        return result
    except Exception as e:
        print(f"查询用户信息失败{e}")
        return None
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)


if __name__ == '__main__':
    print(get_user_by_username("user"))


# 5、将生成的token存入redis数据库中
def save_token_to_redis(user_id, token):
    # 获取Redis连接
    redis_conn = RedisUtil.get_redis_conn()
    try:
        # 将token存入redis数据库中
        redis_conn.setex(user_id, 600 * 60, token)
        print("保存token到redis数据库中成功")
        return True
    except Exception as e:
        print(f"保存token到redis数据库中失败{e}")
        return False
    finally:
        # 关闭连接
        RedisUtil.close_redis_conn(redis_conn)


# 6、用户退出登录时删除token
def delete_token(username):
    # 通过用户名获取用户ID
    user_id = get_user_by_username(username)['user_id']
    # 定义key键，格式为 token:用户ID
    key = user_id
    # 获取Redis连接
    redis_conn = RedisUtil.get_redis_conn()
    try:
        # 删除token
        result = redis_conn.delete(key)
        if result:
            print(f"删除用户id为{user_id}的token成功")
            return True
        else:
            print(f"用户id为{user_id}的token已失效")
            return False
    except Exception as e:
        print(f"删除用户id为{user_id}的token失败{e}")
        return False
    finally:
        # 关闭连接
        RedisUtil.close_redis_conn(redis_conn)


# 7、根据用户ID获取token
def get_token_by_user_id(user_id):
    # 获取Redis连接
    redis_conn = RedisUtil.get_redis_conn()
    try:
        # 获取token
        token = redis_conn.get(user_id)
        if token:
            print(f"获取用户id为{user_id}的token成功")
            return token
        else:
            print(f"用户id为{user_id}的token已失效")
            return False
    except Exception as e:
        print(f"获取用户id为{user_id}的token失败{e}")
        return False
    finally:
        # 关闭连接
        RedisUtil.close_redis_conn(redis_conn)


# 8、修改昵称【nickName、new_nickName】
def update_nickname(nickname, displayNickname, username):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "UPDATE users SET nickname=%s WHERE nickname=%s AND username=%s"
        # 执行SQL语句
        cur.execute(sql, (displayNickname, nickname, username))
        # 提交数据
        conn.commit()
        # 更新成功返回 True
        return True
    except Exception as e:
        # 回滚数据，撤销上一步操作
        conn.rollback()
        # 更新失败返回 False
        return False
    finally:
        # 关闭连接
        MySQLUtil.close_mysql_conn(cur, conn)


if __name__ == '__main__':
    update_nickname("user", "USER", "user")
