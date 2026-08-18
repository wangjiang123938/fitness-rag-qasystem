from langchain_ollama import ChatOllama
import os
import json
from dotenv import load_dotenv
load_dotenv()


#意图识别函数
def intention_recognition(question):
    #加载ollama小模型
    llm=ChatOllama(
        base_url=os.getenv("OLLAMA_BASE_URL"),
        model=os.getenv("OLLAMA_MODEL_NAME")
    )
    #设置提示词
    intention_prompt = """
    你是一个专业的健身与运动康复意图识别专家。你的任务是判断用户的输入是否包含【健身、运动康复或健康营养相关】内容。

    # Definition: 什么是"健身与康复知识相关"
    包括但不限于以下范畴：
    1. 训练与动作（力量训练、有氧运动、动作规范、训练计划、肌肉发力感等）
    2. 运动康复与损伤（肌肉酸痛、关节疼痛、扭伤处理、体态矫正、物理治疗等）
    3. 营养与补剂（蛋白质摄入、减脂饮食、运动补剂、热量计算等）
    4. 生理与科学原理（肌肉生长机制、代谢原理、心率区间、运动生理学等）
    5. 健康常识与数据（BMI计算、体脂率、睡眠与运动的关系等客观事实）

    # Definition: 什么是"不相关"
    1. 纯情感倾诉且未提及任何具体健身/康复/健康问题
    2. 纯粹的道德伦理讨论（不涉及客观事实评价）
    3. 日常生活闲聊、无意义字符、单纯的问候（如"你好"、"在吗"）
    4. 主观创作类需求（如"帮我写一首诗"、"帮我写个周报"、"编一个故事"）
    5. 复杂的代码编写或数学计算（除非是询问代码/数学在运动科学中的应用原理）
    6. 与健身/康复/健康完全无关的通用百科（如历史事件、明星八卦、非健康类的地理知识等）

    # Output Format
    仅输出一个JSON对象，不要包含任何其他解释文字：
    {
        "is_legal": True/False,
        "confidence": "high/medium/low"
    }

    # Examples
    User: "深蹲时膝盖能不能超过脚尖？"
    Assistant: {"is_legal": true, "confidence": "high"}

    User: "跑步后膝盖外侧疼，可能是髂胫束综合征吗？"
    Assistant: {"is_legal": true, "confidence": "high"}

    User: "今天心情好差，感觉活着没意思"
    Assistant: {"is_legal": false, "confidence": "high"}

    User: "Python怎么读取Excel文件"
    Assistant: {"is_legal": false, "confidence": "high"}

    User: "第二次世界大战爆发的标志是什么"
    Assistant: {"is_legal": false, "confidence": "high"}
    """

    #创建非流式输出对象
    rs=llm.invoke([
        {"role": "assistant", "content": intention_prompt},
        {"role": "user", "content": question}
    ])
    #返回json格式的数据内容
    return json.loads(rs.content)

if __name__ == '__main__':
    print(intention_recognition("hi"))