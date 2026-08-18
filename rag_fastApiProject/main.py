#导入了FastAPI的包和
"""
    接收普通表单字段用 Form。
    接收小文件可以直接用 File（配合 bytes 类型）。
    接收大文件或需要获取文件信息、进行异步读写时，推荐使用 UploadFile。
"""
from fastapi import FastAPI
#导入了asynccontextmanager的包
from contextlib import asynccontextmanager

from ai.llmAI import load_llm
from ai.LoadChroma import load_chrome_conn
from ai.LoadRerankerModel import load_reranker_model

#导入启动方式三【配置启动】uvicorn
import uvicorn

#导入子路由类对象
from users.controller.UsersController import users_router
from chat.controller.ChatController import chat_router
from chat.controller.HistoryController import history_router

#导入模型
from ai.LoadEmbeddingModel import load_embedding_model

#创建了一个FastAPI实例【对象】
app = FastAPI()


#定义生命周期管理函数
@asynccontextmanager
async def init_close_agent(app: FastAPI):
    #启动模型加载
    #大语言模型加载
    llm = load_llm()
    app.state.llm=llm
    #向量数据库模型加载
    vector_db = load_chrome_conn()
    print(vector_db)
    app.state.vector_db=vector_db
    #向量化模型的加载
    embedding_model = load_embedding_model()
    app.state.embedding_model=embedding_model
    #重排序模型的加载
    reranker = load_reranker_model()
    app.state.reranker=reranker
    yield
    #模型关闭
    print("模型已关闭")

app = FastAPI(lifespan=init_close_agent)




# 跨域配置
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],#允许的请求源---完整的客户端域名
    allow_credentials=True,#允许携带cookie
    allow_methods=["*"],#允许的请求方法
    allow_headers=["*"],#允许的请求头
)

@app.get("/test-cors")
async def test_cors():
    return {"msg": "cors works"}



#注册users子路由
app.include_router(
    # 引入子路由对象
    router=users_router,
    # 配置访问子路由接口的前缀【默认为"",推荐写为模块的包名做区分】
    prefix="/users",
    #配置swagger ui中的模块名称
    tags=["users"],
)

#注册chat子路由
app.include_router(
    # 引入子路由对象
    router=chat_router,
    # 配置访问子路由接口的前缀【默认为"",推荐写为模块的包名做区分】
    prefix="/chat",
    #配置swagger ui中的模块名称
    tags=["chat"],
)

#注册history子路由
app.include_router(
    # 引入子路由对象
    router=history_router,
    # 配置访问子路由接口的前缀【默认为"",推荐写为模块的包名做区分】
    prefix="/history",
    #配置swagger ui中的模块名称
    tags=["history"],
)






#启动方式三【配置启动】
if __name__ == "__main__":
    uvicorn.run(
        "main:app",#配置启动的项目文件——main.py中的app对象
        host="localhost",#配置启动的服务器地址
        port=8000,#配置启动的服务器端口
        reload=False,#配置关闭自动重启
    )