import asyncio
import json
import re
import os
import tempfile
from llama_parse import LlamaParse

# 设置LLAMAPARSE_API_KEY环境变量
os.environ["LLAMAPARSE_API_KEY"] = "llx-3q8TJmB95CsEFK3F8HFuwm4Sf6TyBrx8e1rHxdjtFcXvHiJh"




async def parse_pdf_with_llamaparse(pdf_path: str, output_path: str):
    """使用LlamaParse解析PDF并输出JSON"""

    # 初始化解析器 - result_type="markdown" 能保留段落和标题结构
    parser = LlamaParse(
        api_key=os.getenv("LLAMAPARSE_API_KEY"),
        result_type="markdown",
        verbose=True
    )

    print(f"正在解析 PDF: {pdf_path}")
    documents = await parser.aload_data(pdf_path)
    print(f"解析完成，共 {len(documents)} 个文档块")

    # 构建JSON输出
    json_output = []

    for doc in documents:
        text = doc.text.strip()
        if not text:
            continue

        # 清洗文本
        cleaned_text = clean_text(text)
        if not cleaned_text:
            continue

        # 提取元数据
        source = extract_source(doc)

        item = {
            "completion": cleaned_text,
            "source": source
        }
        json_output.append(item)

    # 导出JSON
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(json_output, f, ensure_ascii=False, indent=2)

    print(f"\nJSON已保存到: {output_path}")
    print(f"共 {len(json_output)} 条记录")
    total_chars = sum(len(item['completion']) for item in json_output)
    print(f"总字符数: {total_chars}")


def clean_text(text: str) -> str:
    """清洗文本内容"""
    # 去除多余空行
    text = re.sub(r'\n{3,}', '\n\n', text)
    # 去除行首行尾空白
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    # 去除多余空格（保留中文之间的空格）
    text = re.sub(r'  +', ' ', text)
    return text.strip()


def extract_source(doc) -> str:
    """从文档元数据中提取来源"""
    # 尝试从extra_info获取
    if hasattr(doc, 'extra_info') and doc.extra_info:
        title = doc.extra_info.get('title', '')
        if title:
            return title
    return "运动康复技术"


# 分页解析（适合大文件，避免单次请求过大）
async def parse_pdf_in_chunks(pdf_path: str, output_path: str, chunk_size: int = 50):
    """分块解析PDF（每chunk_size页解析一次）"""
    import fitz  # PyMuPDF

    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    print(f"PDF共 {total_pages} 页，每 {chunk_size} 页分块解析")

    all_items = []

    for start in range(0, total_pages, chunk_size):
        end = min(start + chunk_size, total_pages)
        print(f"\n正在解析第 {start + 1}-{end} 页...")

        # 提取当前块的文件
        chunk_doc = fitz.open(pdf_path)
        chunk_doc.select(range(start, end))

        chunk_path = os.path.join(tempfile.gettempdir(), f"chunk_{start + 1}-{end}.pdf")
        chunk_doc.save(chunk_path)
        chunk_doc.close()

        # 使用LlamaParse解析当前块
        parser = LlamaParse(
            api_key=os.getenv("LLAMAPARSE_API_KEY"),
            result_type="markdown",
            verbose=True
        )

        try:
            docs = await parser.aload_data(chunk_path)
            for d in docs:
                text = d.text.strip()
                if text:
                    all_items.append({
                        "completion": clean_text(text),
                        "source": "运动康复技术"
                    })
        except Exception as e:
            print(f"解析块 {start + 1}-{end} 失败: {e}")

        # 清理临时文件
        if os.path.exists(chunk_path):
            os.remove(chunk_path)

    # 保存最终JSON
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_items, f, ensure_ascii=False, indent=2)

    print(f"\n全部解析完成!")
    print(f"共 {len(all_items)} 条记录")
    total_chars = sum(len(item['completion']) for item in all_items)
    print(f"总字符数: {total_chars}")


if __name__ == "__main__":
    # 配置
    PDF_PATH = r"D:\Project\rag_fastapi\create_data\运动康复技术.pdf"
    OUTPUT_PATH = r"D:\Project\rag_fastapi\create_data\sports_rehabilitation.json"

    # 检查API Key
    if not os.getenv("LLAMAPARSE_API_KEY"):
        print("错误: 未设置 LLAMAPARSE_API_KEY 环境变量")
        print("请执行: export LLAMAPARSE_API_KEY=你的API密钥")
        exit(1)

    # 检查PDF文件
    if not os.path.exists(PDF_PATH):
        print(f"错误: 找不到文件 {PDF_PATH}")
        exit(1)

    # 执行解析
    asyncio.run(parse_pdf_in_chunks(PDF_PATH, OUTPUT_PATH, chunk_size=50))


