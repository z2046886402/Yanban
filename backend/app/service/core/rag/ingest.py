# 串起入库的三个步骤：解析 PDF、生成向量、写入 Milvus。
from hashlib import file_digest, sha256
from pathlib import Path

from service.core.rag.embedding import embed_texts
from service.core.rag.file_parse import read_pdf_chunks
from service.core.rag.milvus_store import write_chunks


def ingest_pdf(pdf_path: Path, source_name: str) -> int:
    chunks = read_pdf_chunks(pdf_path, source_name)
    # 文件名和文件内容一起生成文档 ID，相同文件重复上传时会更新原有记录。
    with pdf_path.open("rb") as pdf:
        content_hash = file_digest(pdf, "sha256").hexdigest()
    document_id = sha256(f"{source_name}\0{content_hash}".encode("utf-8")).hexdigest()

    # 先生成所有向量，再写入数据库。strict=True 会在片段和向量数量不一致时报错。
    vectors = embed_texts([chunk["text"] for chunk in chunks])
    records = [
        {"id": f"{document_id}-{index}", "embedding": vector, **chunk}
        for index, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True))
    ]
    # 返回分块数量
    return write_chunks(records)
