# 入库和检索共用这里的模型、维度和接口地址，保证两边的向量可以比较。
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# 从这个文件的位置往上找到 backend/app，读取那里的配置。
load_dotenv(Path(__file__).resolve().parents[3] / ".env")

BATCH_SIZE = 10
EMBEDDING_MODEL = "qwen3.7-text-embedding-flash"
EMBEDDING_DIMENSION = 1024


def embed_texts(texts: list[str]) -> list[list[float]]:
    vectors = []

    with OpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1",
    ) as client:
        # 长文档会切出多段，按批发送，避免在一次请求里塞进所有片段。
        for start in range(0, len(texts), BATCH_SIZE):
            batch = texts[start : start + BATCH_SIZE]
            result = client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=batch,
                dimensions=EMBEDDING_DIMENSION,
            )
            # 根据响应的索引还原输入顺序，确保每条向量和对应的原文配对。
            items = sorted(result.data, key=lambda item: item.index)
            if [item.index for item in items] != list(range(len(batch))) or any(
                len(item.embedding) != EMBEDDING_DIMENSION for item in items
            ):
                raise ValueError("百炼返回的向量数量、索引或维度不符合预期。")
            vectors.extend(item.embedding for item in items)

    return vectors
