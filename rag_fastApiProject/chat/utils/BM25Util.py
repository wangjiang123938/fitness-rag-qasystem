import jieba
from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

# 中文停用词表（常见停用词，避免无意义词干扰BM25排序）
STOP_WORDS = set([
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都",
    "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会",
    "着", "没有", "看", "好", "自己", "这", "那", "他", "她", "它", "们",
    "这个", "那个", "什么", "哪", "怎么", "吗", "呢", "吧", "啊", "哦",
    "还", "被", "把", "让", "从", "对", "与", "但", "而", "或", "所",
    "为", "以", "及", "可", "可以", "能", "能够", "应该", "需要", "已经",
    "虽然", "如果", "因为", "所以", "只是", "还是", "不过", "然后",
    "之", "其", "中", "等", "等等", "即", "使", "向", "将", "按", "当",
    "于", "由", "比", "除了", "关于", "以及", "并且", "此外", "另外",
    "过", "着", "来", "去", "做", "作", "像", "如", "如同", "由于",
])

#数据来源于向量数据库
#分词函数
def tokenize(texts):
    results=jieba.cut(texts)
    return [t for t in results if t.strip() not in STOP_WORDS and len(t.strip()) >= 1]
#获取BM25对象和文档内容
def build_bm25_index(vector_db):
    #1）从向量数据库中查询全部文档
    docs=vector_db.get()#字典
    #2）取出ids、documents、metadatas
    ids=docs["ids"]
    documents=docs["documents"]
    metadatas=docs["metadatas"]
    #处理每一个文档索引包装成list[Document(id=xxx,page_content=xxx),metadata=xxx]的格式
    docs=[Document(id=ids[i], page_content=documents[i], metadata=metadatas[i]) for i in range(len(ids))]
    #3）对每一个文档中的内容document进行分词处理
    tokens=[tokenize(doc) for doc in documents]
    #4）构造BM25检索对象
    bm25=BM25Okapi(tokens)
    return bm25,docs
#进行bm25检索
def bm25_search(bm25,query,docs,top_k):
    #将问题进行分词处理
    query_tokens=tokenize(query)
    #进行bm25检索获得分数
    scores=bm25.get_scores(query_tokens)
    #根据得分情况进行排序
    scores_index=[i for i in range(len(scores))]
    scores_index.sort(key=lambda x:scores[x],reverse=True)
    #获得top_k的检索结果【满足list[Document(id=xxx,page_content=xxx,metadata=xxx)]】
    return [docs[i] for i in scores_index[:top_k]]