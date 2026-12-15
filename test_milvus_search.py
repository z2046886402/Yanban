import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pymilvus import MilvusClient


load_dotenv(Path(__file__).resolve().parent / "backend" / "app" / ".env")

text = "充满电能跑多远？"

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

milvus = MilvusClient(uri="http://127.0.0.1:19530")

results = milvus.search(
    collection_name="yanban_kb",
    data=[vector],
    anns_field="embedding",
    limit=2,
    output_fields=["text", "source"],
)

for hit in results[0]:
    entity = hit["entity"]
    print(f"相似度 {hit['distance']:.3f}  {entity['text']}")
    print(f"来源 {entity['source']}")

milvus.close()