# 把 PDF 转成可入库的文本片段，每段都带有资料来源。
from pathlib import Path

from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter


class PDFParseError(ValueError):
    """Raised when a PDF cannot be read or contains no extractable text."""


def read_pdf_chunks(pdf_path: Path, source_name: str) -> list[dict[str, str]]:
    try:
        # 用上传时的文件名作为元数据，避免临时路径改变可用于分段的空间。
        documents = SimpleDirectoryReader(
            input_files=[str(pdf_path)],
            file_metadata=lambda _: {"file_name": source_name},
            raise_on_error=True,
        ).load_data()
    except Exception as exc:
        raise PDFParseError("无法读取 PDF，请确认文件完整且未加密。") from exc

    # 相邻片段重叠一小段文字，让段落边界附近的内容保留一些上下文。
    splitter = SentenceSplitter(chunk_size=256, chunk_overlap=32)

    chunks = []
    for node in splitter.get_nodes_from_documents(documents):
        text = node.get_content().strip()
        if text:
            chunks.append({"text": text, "source": source_name})

    if not chunks:
        raise PDFParseError("PDF 没有可提取的文字。扫描件需要先做文字识别。")

    return chunks
