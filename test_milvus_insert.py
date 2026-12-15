import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pymilvus import MilvusClient


load_dotenv(Path(__file__).resolve().parent / "backend" / "app" / ".env")

text = "这辆车从 30% 充到 80% 大约需要 25 分钟。"

with OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1",
) as embedding_client:
    result = embedding_client.embeddings.create(
        model="qwen3.7-text-embedding-flash",
        input=text,
        dimensions=1024,
    )

vector = result.data[0].embedding

record = {
    "id": "demo-charge-001",
    "embedding": vector,
    "text": text,
    "source": "示例车辆充电资料",
}

milvus = MilvusClient(uri="http://127.0.0.1:19530")
result = milvus.upsert(collection_name="yanban_kb", data=[record])
print(result)
milvus.close()