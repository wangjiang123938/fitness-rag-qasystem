import os
import random
import smtplib
from email.mime.text import MIMEText

from chat.dao import HistoryDao


# 历史记录菜单栏业务实现
def query_history_menu(username):
    # 查询数据库中的聊天历史记录【根据username】
    results = HistoryDao.query_history_menu(username)
    print(results)
    # 将查询结果转换为客户端可接受的格式
    data_list = []
    for item in results:
        data_list.append({
            "historyId": item["history_id"],
            "title": item["title"],
            "time": item["create_time"].strftime("%Y-%m-%d %H:%M:%S"),
            "active": "false"
        })
    # 返回封装好的查询结果
    return {
        "code": 200,
        "message": "查询成功",
        "data": data_list
    }





# 查询菜单栏中某一条详细对话记录业务实现
def conversation_log(historyId, username):
    # 通过historyId查询数据库中的内容【question、answer、title】
    results = HistoryDao.conversation_log(historyId, username)
    title = HistoryDao.get_history_title(historyId)
    # 将查询结果转换为客户端可接受的格式
    data_list = []
    for item in results:
        data_list.append({
            "role": "user",
            "content": item["question"],
        })
        data_list.append({
            "role": "assistant",
            "content": item["answer"],
        })
    # 返回封装好的查询结果
    return {
        "code": 200,
        "message": "查询成功",
        "data": data_list,
        "title": title
    }

if __name__ == '__main__':
    print(conversation_log(18, "user"))

# 删除某条对话记录
def delete_conversation(historyId, username):
    if historyId == 0:
        return {
            "code": 500,
            "message": "删除失败",
            "data": None,
        }
    # 从Dao包中执行删除操作
    rs = HistoryDao.delete_conversation(historyId, username)
    if rs:
        return {
            "code": 200,
            "message": "删除成功",
            "data": None,

        }
    return {
        "code": 500,
        "message": "删除失败",
        "data": None,
    }


# 修改某条对话记录
def update_conversation(updateConversationEntity, username):
    if updateConversationEntity.historyId == 0:
        return {
            "code": 500,
            "message": "修改失败",
            "data": None,
        }
    # 从Dao包中执行修改操作
    rs = HistoryDao.update_conversation(updateConversationEntity, username)
    if rs:
        return {
            "code": 200,
            "message": "修改成功",
            "data": None,
        }
    return {
        "code": 500,
        "message": "修改失败",
        "data": None,
    }

# 搜索某条对话记录
def search_history(username, searchKeyword):
    result = HistoryDao.search_history(username, searchKeyword)
    if result ==():
        return {
            "code": 500,
            "message": "未找到结果",
            "data": None,
        }
    rs_list=[]
    for item in result:
        if item['parent_id'] == 0:
            rs_list.append({
                "historyId": item["history_id"],
                "title": item["title"],
                "question": item["question"],
            })
        elif item['parent_id'] != 0:
            rs_list.append({
                "historyId": item["parent_id"],
                "title": item["title"],
                "question": item["question"],
            })
    print(rs_list)
    # # 去重
    # print(rs_list)
    # e = len(rs_list)
    # i = 0
    # j = 1
    # while i <= e - 1:
    #     while j <= e - 1:
    #         if rs_list[i]['historyId'] == rs_list[j]['historyId']:
    #             del rs_list[j]
    #             e -= 1
    #         else:
    #             j += 1
    #     i += 1
    #     j = i+1
    # print(rs_list)
    return {
        "code": 200,
        "message": "查询成功",
        "data": rs_list
    }

if __name__ == '__main__':
    search_history("user","hi")


# 分享某条对话记录【通过邮件发送】
def share_conversation(historyId,email, username):
    # 发邮件
    #先认证用户身份
    if not HistoryDao.authenticate_user(username):
        return {
            "code": 500,
            "message": "用户身份认证失败",
            "data": None,
        }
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
    subject = f"{username}的对话分享"
    # 循环遍历对话内容
    content=""
    for item in HistoryDao.conversation_log(historyId, username):
        content += f"{username}：{item['question']}，\n健知：{item['answer']}\n\n"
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

        return {
            "code": 200,
            "message": "对话已分享",
            "data": None,
        }
    except Exception as e:
        print("对话分享失败")
        return {
            "code": 500,
            "message": "对话分享失败",
            "data": None,
        }
