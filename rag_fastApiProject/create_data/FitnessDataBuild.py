#此包下进行数据向量化处理并存入向量数据库
import pandas as pd
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from ai import LoadEmbeddingModel

#数据集路径
database_path=r"D:\Project\rag_fastapi\create_data\fitness-health-rag.json"
#向量数据库存储路径
vector_path=r"D:\Project\rag_fastapi\fitness_chroma"
#集合名称
collection_name="fitness"
#读取文件【json格式】
df=pd.read_json(database_path)
print(df)
#文件数据转换为list[Document]格式，因为向量数据库需要这种格式
#先转换为列表
data_list=df['content'].tolist()
#再转换为Document格式
documents=[Document(page_content=text, metadata={"source": database_path}) for text in data_list]
print(documents[:10])
#创建向量数据库并存入数据
try:
    Chroma.from_documents(
        documents,
        persist_directory=vector_path,
        collection_name=collection_name,
        embedding=LoadEmbeddingModel.load_embedding_model(),
        collection_metadata={"hnsw:space": "cosine"},
    )
    print("数据存入成功！")
except Exception as e:
    print(f"数据存入失败！{e}")
