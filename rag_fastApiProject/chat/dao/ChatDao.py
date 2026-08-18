from common import MySQLUtil


# 保存对话记录
def save_conversation(question, username, parent_id, answer, title):
    # 获取连接
    conn = MySQLUtil.get_mysql_conn()
    # 获取游标对象
    cur = conn.cursor()
    try:
        # 编写SQL语句
        sql = "INSERT INTO `history`  VALUES(null,%s,%s,%s,%s,%s,now());"
        # 执行SQL语句
        cur.execute(sql, [question, username, parent_id, answer, title])
        # 提交事务
        conn.commit()
        return cur.lastrowid  # 返回最后插入的ID
    except Exception as e:
        print(e)
        return None
    # 关闭连接
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


if __name__ == '__main__':
    print(save_conversation('hi', 'user', '0 ', 'hello', 'hi'))
