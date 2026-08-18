import os
#导入向量化模型模块【在cmd中下载（参考笔记一-3.2语义分割）/python命令下载】
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
load_dotenv()

def load_embedding_model():
    return HuggingFaceEmbeddings(
        model_name=os.getenv("EMBEDDING_MODEL_PATH"),
        model_kwargs={
            "device": "cuda",
            "local_files_only": True,
        },
    )