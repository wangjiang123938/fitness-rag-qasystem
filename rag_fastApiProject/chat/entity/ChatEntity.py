from pydantic import BaseModel, Field

# 定义fetchEventSource接收参数类
class FetchEventSourceEntity(BaseModel):
    historyId: int
    question: str = Field(..., description="用户问题")

# 定义查询详细对话记录接收参数类
class QueryConversationEntity(BaseModel):
    historyId: int = Field(..., description="历史会话记录id")


# 定义保存对话记录接收参数类
class SaveConversationEntity(BaseModel):
    question: str = Field(..., description="用户问题")
    parentId: int = Field(..., description="父历史会话记录id")
    answer: str = Field(..., description="用户答案")


# 删除对话记录接收参数类
class DeleteConversationEntity(BaseModel):
    historyId: int = Field(..., description="历史会话id")


# 修改对话记录接收参数类
class UpdateConversationEntity(BaseModel):
    historyId: int = Field(..., title="历史会话id")
    value: str = Field(..., title="输入的标题内容")
