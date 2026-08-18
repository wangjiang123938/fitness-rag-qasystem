#导入llm大模型模块
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
load_dotenv()

#创建加载大模型对象的函数
def load_llm():
    return ChatOpenAI(
        # 通过环境变量中读取api-key
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        # 指定基础服务地址——阿里公司提供的模型访问地址
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        # 指定模型名称
        model=os.getenv("LLM_MODEL_NAME"),
        # 非流式输出【自己做】
        streaming=True,
    )
