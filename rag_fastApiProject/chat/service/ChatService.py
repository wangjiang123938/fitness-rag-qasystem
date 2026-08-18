from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnableLambda, RunnablePassthrough

from ai import LoadChroma, LoadRerankerModel, llmAI
from chat.dao import HistoryDao
from chat.utils.BM25Util import build_bm25_index, bm25_search
from chat.utils.RRFUtil import rrf
from chat.utils.IntentionUtil import intention_recognition
from chat.dao import ChatDao
from chat.service import HistoryService

# 加载LLM模型对象
# llm = llmAI.load_llm() #在main.py中直接加载


# 聊天函数
def chat(question, historyId, username,vector_db,reranker,llm):
    # 如果history_id为空，则无法查出数据，但parent_id为0时可以查出数据，但在新对话中，不应该查出数据，因此此处要对history_id为0的情况做一个判断
    if historyId == 0:
        history = []
    else:
        # 查询对话记录【这里直接用HistoryDao中的conversation_log方法查询】
        history = HistoryService.conversation_log(historyId, username)['data']
    # 通过意图识别判断是否进行RAG检索
    is_legal = intention_recognition(question)['is_legal']
    print(is_legal)
    if not is_legal:
        # 将问题和对话进行拼接
        history.append({"role": "user", "content": question})
        # 不走RAG检索，直接llm进行回复
        for chunk in llm.stream(history):
            # 如果内容不为空，则返回结果
            if chunk.content:
                yield chunk.content
        return
    # 1、设置提示词
    template = """
            你是一个基于知识库的AI助手。请根据RAG检索内容回答用户问题。请确保你的回答内容详细、全面，并且与问题紧密相关，。
            规则：
                - 仅基于提供的知识回答，不使用外部知识补充。
                - 检索内容不足时，说明信息不足，不要猜测。
                - 优先提炼关键答案，避免冗长解释。
                - 保持回答自然、有帮助。
                - 输出结果的时候，不允许输出根据提供的参考资料这样的内容
                - 输出结果的时候，如果没有参考的上下文信息，请给出一个友好的回复信息
            参考资料：
                {context}
            历史记录：
                {history}    
            问题：
                {question}
        """
    # 创建提示词对象
    prompt = PromptTemplate(
        template=template,
        input_variables=["context", "history", "question"]
    )

    # 2、走RAG检索
    # 加载数据库对象
    # vector_db = LoadChroma.load_chrome_conn()
    # 封装向量检索器对象【直接使用main.py中加载好的向量数据库模型vector_db对象】
    vector_retriever = vector_db.as_retriever(
        # 检索向量数据库的个数
        search_kwargs={"k": 10}
    )

    # 3、打印召回结果函数
    def print_recall(title, docs):
        print(f"{title}到的文档内容")
        print(docs)
        for doc in docs:
            print(doc.page_content)
            print("-" * 80)
        return docs

    # 5、检索过程的函数【混合检索---粗排】
    def retriever():
        # 1）向量检索
        # 向量检索结果
        vector_result = vector_retriever.invoke(question)
        # 打印
        print_recall("向量检索：", vector_result)

        # 2）BM25检索
        # 构造BM25Okapi检索对象
        bm25, docs = build_bm25_index(vector_db)
        # bm25检索结果
        bm25_result = bm25_search(bm25, question, docs, 10)
        # 打印
        print_recall("BM25检索：", bm25_result)

        # 3）RRF融合
        # 融合结果
        rrf_result = rrf(vector_result, bm25_result)
        # 打印
        print_recall("RRF融合：", rrf_result)
        return rrf_result

    # 6、重排序函数【精排】
    def reranker_func(data):
        print("开始重排序...")
        # 加载重排序模型对象
        # reranker = LoadRerankerModel.load_reranker_model()
        # reranker = reranker#直接在请求之前加载好模型和模型对象
        # 取出召回数据
        docs = data["context"]
        question = data["question"]
        history = data["history"]
        # 计算分数
        scores = reranker.compute_score([(question, doc.page_content) for doc in docs])
        # 遍历分数，将每一个文档的ID和分数存入列表
        reranker_list = []
        for index, item in enumerate(scores):
            reranker_list.append({
                docs[index].id: item
            })
        # 按分数排序
        reranker_list.sort(key=lambda x: list(x.values())[0], reverse=True)
        # 取出排名前三的结果
        reranker_result = [doc.page_content for index, item in enumerate(reranker_list) for one in item.keys() for doc
                           in docs if doc.id == one][:3]
        # 将结果用\n\n连接成一个字符串
        context = "\n\n".join(
            f"[{index}] {item}" for index, item in enumerate(reranker_result, start=1)
        )
        # 打印重排序结果
        print(f"重排序后的结果：\n{context}")
        return {
            "context": context,
            "history": history,
            "question": question,
        }

    # 4、创建qa问答链
    qa_chain = (

        # 并行执行器
            RunnableParallel(
                {
                    "context": RunnableLambda(lambda _: retriever()),
                    "history": RunnableLambda(lambda _: history),
                    "question": RunnablePassthrough()
                }
            )
            | RunnableLambda(reranker_func)
            | prompt
            | llm
            | StrOutputParser()
    )
    # 7、流式输出结果
    for chunk in qa_chain.stream(question):
        yield chunk


# 保存对话记录的函数
def save_conversation(saveConversationEntity, username):
    # 从接收参数类获取参数
    question = saveConversationEntity.question
    answer = saveConversationEntity.answer
    parent_id = saveConversationEntity.parentId
    # 如果parent_id为0，则该组数据为首个问题，默认作为标题title的值进行存储
    if parent_id == 0:
        title = question
    else:
        # 如果该组数据不是首个问题，就从数据库中获取标题title的值
        title = HistoryDao.get_history_title(parent_id)
    # 保存对话记录
    history_id = ChatDao.save_conversation(question, username, parent_id, answer, title)
    # 返回结果
    if history_id:
        return {
            "code": 200,
            "message": "保存成功",
            "data": history_id
        }
    return {
        "code": 500,
        "message": "保存失败",
        "data": None
    }
