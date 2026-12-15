# 集中管理向量集合的创建、写入和查询。向量由 embedding.py 生成。
from pymilvus import MilvusClient
from pymilvus.exceptions import MilvusException

from service.core.rag.embedding import EMBEDDING_DIMENSION


MILVUS_URI = "http://127.0.0.1:19530"
COLLECTION_NAME = "yanban_kb"
WRITE_BATCH_SIZE = 100


def write_chunks(records: list[dict]) -> int:
    milvus = MilvusClient(uri=MILVUS_URI)
    try:
        if not milvus.has_collection(collection_name=COLLECTION_NAME):
            try:
                # id 和 embedding 是固定字段，原文和来源由动态字段保存。
                milvus.create_collection(
                    collection_name=COLLECTION_NAME,
                    dimension=EMBEDDING_DIMENSION,
                    vector_field_name="embedding",
                    metric_type="COSINE",
                    id_type="string",
                    max_length=128,
                    enable_dynamic_field=True,
                )
            except MilvusException:
                # 两次上传同时到达时，另一个请求可能已经创建了集合。
                if not milvus.has_collection(collection_name=COLLECTION_NAME):
                    raise

        # 分批写入。upsert 按固定 ID 更新记录，入库中途失败后也可以用原文件重试。
        written = 0
        for start in range(0, len(records), WRITE_BATCH_SIZE):
            batch = records[start : start + WRITE_BATCH_SIZE]
            result = milvus.upsert(collection_name=COLLECTION_NAME, data=batch)
            if result["upsert_count"] != len(batch):
                raise ValueError("Milvus 返回的写入数量不完整。")
            written += result["upsert_count"]
        return written
    finally:
        milvus.close()


def search_chunks(vector: list[float]) -> list[dict]:
    milvus = MilvusClient(uri=MILVUS_URI)
    try:
        if not milvus.has_collection(collection_name=COLLECTION_NAME):
            return []
        # Milvus 按查询向量找相近片段，这里只取回答需要的原文和来源。
        results = milvus.search(
            collection_name=COLLECTION_NAME,
            data=[vector],
            anns_field="embedding",
            limit=2,
            output_fields=["text", "source"],
            consistency_level="Strong",  # 上传成功后，紧接着查询也能读到新资料。
        )
        return [hit["entity"] for hit in results[0]]
    finally:
        milvus.close()
