import json
import time

from fastapi import APIRouter, Depends, Request
from starlette.responses import StreamingResponse

from chat.entity.ChatEntity import SaveConversationEntity
from chat.service import ChatService
from users.entity.UsersEntity import CurrentUserEntity
from users.utils.RolePermission import require_role

#创建chat_router子路由对象
chat_router = APIRouter()

#接收聊天请求
@chat_router.get(
    path="/chat",
    summary="接收聊天请求",
    description="""
        给用户输入的问题，有一个参数 question，表示用户输入的问题信息
        访问路径：http://localhost:8000/chat
        请求参数：
            question:字符串类型，用户输入的问题
            historyId:字符串类型，历史记录ID
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }    
    """,
)
def chat(
        question: str,
        historyId: str,
        request: Request,
        #在请求发出之前进行token验证，如果token验证通过则进行下一步，否则返回token验证失败
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    print("当前登录用户：",current_user)
    #流式输出处理
    vector_db=request.app.state.vector_db
    reranker=request.app.state.reranker
    llm=request.app.state.llm
    def generate():
        for chunk in ChatService.chat(question, historyId, current_user['username'], vector_db, reranker,llm):
            #转换为json格式的数据传给客户端
            yield f"data:{json.dumps({'content': chunk})}\n\n"
            #休眠
            time.sleep(0.05)
        #结束符
        yield f"data:{json.dumps({'content': '[DONE]'})}\n\n"
    #返回流式响应的结果
    return StreamingResponse(
        # 生成器函数
        content=generate(),
        # 媒体类型
        media_type="text/event-stream",
    )

#保存对话记录的接口
@chat_router.post(
    path="/saveConversation",
    summary="保存对话记录的接口",
    description="""
        保存对话记录的接口
        访问路径：http://localhost:8000/save_history
        请求参数：
            parent_id:字符串类型，父历史记录ID
            question:字符串类型，用户输入的问题
            answer:字符串类型，用户输入的答案
            username:字符串类型，用户名
        返回值：
            {
                "code"：状态码，成功200、失败500，int
                "message"：提示信息，字符串
                "data"：数据内容，Object
            }    
    """,
)
def save_conversation(
        saveConversationEntity:SaveConversationEntity,
        current_user: CurrentUserEntity = Depends(require_role(["admin", "user"]))
):
    return ChatService.save_conversation(saveConversationEntity,current_user['username'])

