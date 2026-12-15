# RAG 的 HTTP 入口。这里接收文件和检索请求，具体的解析和入库交给 service 层。
import logging
from pathlib import Path, PureWindowsPath
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile
from openai import OpenAIError
from pydantic import BaseModel
from pymilvus.exceptions import MilvusException

from service.core.rag.file_parse import PDFParseError
from service.core.rag.ingest import ingest_pdf
from service.core.rag.retrieval import retrieve_content


router = APIRouter()
logger = logging.getLogger(__name__)
MAX_PDF_SIZE = 20 * 1024 * 1024


class RagSearchRequest(BaseModel):
    # FastAPI 用这个类检查请求正文是否包含字符串 query。
    query: str


class PDFUploadResponse(BaseModel):
    # 返回上传文件的原名，以及实际写进 Milvus 的片段数。
    filename: str
    chunks_written: int


@router.post("/upload_files/", response_model=PDFUploadResponse)
def upload_pdf(
    # Annotated 用 UploadFile 声明参数类型，再用 File 告诉 FastAPI 从上传表单取文件。
    file: Annotated[UploadFile, File(description="单个含文字的 PDF，最大 20 MiB")],
) -> PDFUploadResponse:
    # 只留下文件名供后续引用，实际保存时使用服务端生成的临时路径。
    filename = PureWindowsPath(file.filename or "").name
    if not filename or Path(filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=415, detail="请选择 PDF 文件。")

    # 先把读取位置移到末尾获取文件大小，再回到开头检查 PDF 文件头。
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    if file_size > MAX_PDF_SIZE:
        raise HTTPException(status_code=413, detail="PDF 不能超过 20 MiB。")
    if b"%PDF-" not in file.file.read(1024):
        raise HTTPException(status_code=415, detail="上传的内容不是有效的 PDF。")
    # 检查文件头时已经读取了一部分，复制整个文件前要回到开头。
    file.file.seek(0)

    # 解析器需要文件路径。with 结束时会清理临时目录，包括发生异常时。
    with TemporaryDirectory() as directory:
        pdf_path = Path(directory) / "document.pdf"
        with pdf_path.open("wb") as pdf:
            copyfileobj(file.file, pdf)

        # 解析错误由用户换文件解决，模型或数据库错误则需要检查服务。
        try:
            chunks_written = ingest_pdf(pdf_path, filename)
        except PDFParseError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except (OpenAIError, MilvusException, ValueError) as exc:
            logger.exception("PDF ingestion failed")
            raise HTTPException(
                status_code=502, detail="向量化或写入 Milvus 失败，请检查服务后重试。"
            ) from exc

    return PDFUploadResponse(filename=filename, chunks_written=chunks_written)


@router.post("/rag/search/")
def search_knowledge_base(request: RagSearchRequest):
    # 给 Agent 返回资料原文和来源，由 Agent 用这些资料组织回答。
    results = retrieve_content(request.query)
    return {"results": results}
