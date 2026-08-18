#此工具包下进行rrf融合的混合检索

#定义rrf融合函数
def rrf(vector_result,bm25_result):
    #用于存储rrf融合后的分数的字典
    score_dict={}
    #用于存储rrf融合后的检索结果字典
    docs_dict={}

    #分别处理向量检索和bm25检索结果
    #向量检索结果
    for index,item in enumerate(vector_result,start=1):
        score_dict[item.id]=score_dict.get(item.id,0)+(1/60+index)
        docs_dict[item.id]=item

    #bm25检索结果
    for index,item in enumerate(bm25_result,start=1):
        score_dict[item.id]=score_dict.get(item.id,0)+(1/60+index)
        docs_dict[item.id]=item


    #对rrf结果通过分数进行降序排序
    sort_index=sorted(score_dict.items(),key=lambda x:x[1],reverse=True)
    #返回取出的文档检索结果
    return [docs_dict[item[0]] for item in sort_index]