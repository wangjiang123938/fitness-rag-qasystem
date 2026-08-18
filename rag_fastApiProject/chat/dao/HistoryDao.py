from common import MySQLUtil


# 查询历史记录菜单栏---当前用户的某一个对话记录的标题title
def query_history_menu( username):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    # 编写SQL语句
    sql = "SELECT history_id,title,create_time FROM history WHERE parent_id=0 AND username=%s;"
    # 执行SQL语句
    cur.execute(sql, [ username])
    # 获取查询结果
    results = cur.fetchall()  # fetchall表示获取所有结果
    # 关闭连接
    MySQLUtil.close_mysql_conn(cur, conn)
    return results





# 查询某一条详细对话记录
def conversation_log(historyId,username):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    # 编写SQL语句
    sql = "SELECT question,answer,title FROM history WHERE (history_id=%s OR parent_id=%s) AND username=%s;"
    # 执行SQL语句
    cur.execute(sql, [historyId, historyId,username])
    # 获取查询结果
    results = cur.fetchall()  # fetchall表示获取所有结果
    # 关闭连接
    MySQLUtil.close_mysql_conn(cur, conn)
    return results

if __name__ == '__main__':
    print(conversation_log(28,"user"))


# 获取某一个对话记录的title
def get_history_title(historyId):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "SELECT title FROM history WHERE parent_id=%s OR history_id=%s;"
        # 执行SQL语句
        cur.execute(sql, [historyId, historyId])
        # 获取查询结果
        results = cur.fetchall()  # fetchall表示获取所有结果,输出结果是一个列表里套字典
        return results[0]['title']
    except Exception as e:
        print(e)
        return None
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 【删除某条详细对话记录】
def delete_conversation(historyId,username):
    conn = MySQLUtil.get_mysql_conn()
    cur = conn.cursor()
    try:
        sql = "DELETE FROM history WHERE  (history_id=%s OR parent_id=%s) AND username=%s;"
        result=cur.execute(sql, [historyId, historyId,username])
        if result==0:
            print("用户",username,"没有该对话记录")
            return False
        conn.commit()
        # 提交事务成功后返回True
        return True
    except Exception as e:
        # 操作失败回滚事务
        conn.rollback()
        print(f"删除失败：{e}")
        return False
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 【更新某条详细对话记录】
def update_conversation(updateConversationEntity,username):
    conn = MySQLUtil.get_mysql_conn()
    cur = conn.cursor()
    try:
        sql = "UPDATE history SET title=%s WHERE history_id=%s AND username=%s;"
        result=cur.execute(sql, [updateConversationEntity.value, updateConversationEntity.historyId,username])
        if result==0:
            print("用户",username,"没有该对话记录")
            return False
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"修改失败：{e}")
        return False
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)



# 模糊查询【后期解决问题：只拿到一条记录的问题---拿到了一个列表的对话记录，也就是一个完整的对话记录】
def search_history(username, searchKeyword):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        sql = "SELECT DISTINCT history_id,parent_id,title,question FROM history WHERE username=%s AND (question LIKE %s OR title LIKE %s) ORDER BY history_id ASC;"  # ORDER BY history_id ASC的作用是升序排列，即从1开始
        cur.execute(sql, [username, "%" + searchKeyword + "%", "%" + searchKeyword + "%"])
        results = cur.fetchall()

        return results
    except Exception as e:
        print(f"模糊查询失败：{e}")
        return None
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)

if __name__ == '__main__':
    print(search_history("user","健身"))


def authenticate_user(username):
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
        results = cur.fetchall()
        return results
    except Exception as e:
        print(f"用户认证失败：{e}")
        return None
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)
