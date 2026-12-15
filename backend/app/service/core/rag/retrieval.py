import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pymilvus import MilvusClient

load_dotenv(Path(__file__).resolve().parents[3] / ".env")


def retrieve_content(question: str) -> list[dict]:
    with OpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1",
    ) as client:
        result = client.embeddings.create(
            model="qwen3.7-text-embedding",
            input=question,
            dimensions=1024,
        )

    vector = result.data[0].embedding

    milvus = MilvusClient(uri="http://127.0.0.1:19530")
    try:
        results = milvus.search(
            collection_name="yanban_kb",
            data=[vector],
            anns_field="embedding",
            limit=2,
            output_fields=["text", "source"],
        )
        return [hit["entity"] for hit in results[0]]
    finally:
        milvus.close()