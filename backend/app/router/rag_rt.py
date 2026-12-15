from fastapi import APIRouter
from schemas.chat import ChatRequest
from pydantic import BaseModel

from service.core.rag.retrieval import retrieve_content

router = APIRouter()

class RagSearchRequest(BaseModel):
    query: str

@router.post("/rag/search/")
def search_knowledge_base(request: RagSearchRequest):
    results = retrieve_content(request.query)
    return {"results": results}