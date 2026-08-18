from fastapi import APIRouter, Depends

from chat.entity.ChatEntity import UpdateConversationEntity, DeleteConversationEntity
from chat.service import HistoryService
from users.entity.UsersEntity import CurrentUserEntity
from users.utils.RolePermission import require_role

# 引入历史记录子路由
history_router = APIRouter()


# 实现历史记录菜单栏的接口
@history_router.get(
    path="/queryHistoryMenu",
    summary="查询历史记录菜单栏",
    description="""
        查询用户历史记录的菜单栏
        访问路径：http://localhost:8000/history/query_history_menu
        请求参数：
            username:字符串类型，用户名
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """, )
def query_history_menu(
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return HistoryService.query_history_menu(current_user['username'])


# 实现查询某条详细对话记录的接口
@history_router.get(
    path="/conversationLog",
    summary="查询历史记录详情",
    description="""
        查询用户历史记录的详情
        访问路径：http://localhost:8000/history/query_history_detail
        请求参数：
            username:字符串类型，用户名
            title:字符串类型，对话标题
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """, )
def conversation_log(
        historyId: str,
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return HistoryService.conversation_log(historyId=historyId, username=current_user['username'])


# 实现删除某条对话记录的接口
@history_router.delete(
    path="/deleteConversation",
    summary="删除某条对话记录",
    description="""
        删除用户历史记录的菜单栏
        访问路径：http://localhost:8000/history/delete_conversation
        请求参数：
            history_id:字符串类型，用户名
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def delete_conversation(
        deleteConversationEntity: DeleteConversationEntity,
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return HistoryService.delete_conversation(historyId=deleteConversationEntity.historyId, username=current_user['username'])


# 实现修改某条对话记录的接口
@history_router.put(
    path="/updateConversation",
    summary="修改某条对话记录",
    description="""
        修改用户历史记录的菜单栏
        访问路径：http://localhost:8000/history/update_conversation
        请求参数：
            history_id:整型，历史记录id
            value:字符串类型，用户输入的新标题名
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def update_conversation(
        updateConversationEntity: UpdateConversationEntity,
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return HistoryService.update_conversation(updateConversationEntity, current_user['username'])


# 实现获取用户输入的搜索关键字的接口
@history_router.get(
    path="/searchHistory",
    summary="获取用户输入的搜索关键字",
    description="""
        获取用户输入的搜索关键字
        访问路径：http://localhost:8000/history/search_history
        请求参数：
            username:字符串类型，用户名
            searchKeyword:字符串类型，用户输入的关键字
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }
    """,
)
def search_history(
        searchKeyword: str,
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return HistoryService.search_history(current_user['username'], searchKeyword)


#分享对话记录的接口
@history_router.get(
    path="/shareConversation",
    summary="分享对话记录的接口",
    description="""
        分享对话记录的接口
        访问路径：http://localhost:8000/share_history
        请求参数：
            historyId:字符串类型，历史记录ID
            email:字符串类型，接收方邮箱
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }    
    """,
)
def share_conversation(
        historyId:int,
        email: str,
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return HistoryService.share_conversation(historyId=historyId,email=email, username=current_user['username'])
