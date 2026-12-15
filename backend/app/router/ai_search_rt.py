from fastapi import APIRouter
from schemas.chat import ChatRequest
from service.core.chat import get_model_answer

router = APIRouter()

@router.post("/ai_search/")
def ai_search(request: ChatRequest):
    answer = get_model_answer(request.message)
    return {"answer": answer}