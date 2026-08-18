#导入重排序模型模块
from FlagEmbedding import FlagReranker
from dotenv import load_dotenv
import os
load_dotenv()

def load_reranker_model():
    return  FlagReranker(
        #模型名称
        model_name_or_path=os.getenv("RERANKER_MODEL_PATH"),
        #半精度
        use_fp16=True,
    )

