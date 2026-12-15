# 网页问答和 Agent 工具都从这里进入检索流程。
from service.core.rag.embedding import embed_texts
from service.core.rag.milvus_store import search_chunks


def retrieve_content(question: str) -> list[dict]:
    # 公共函数接收一组文本。这里只有一个问题，所以取返回列表中的第一条向量。
    vector = embed_texts([question])[0]
    return search_chunks(vector)
