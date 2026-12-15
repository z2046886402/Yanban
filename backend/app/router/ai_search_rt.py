from fastapi import APIRouter
from schemas.chat import ChatRequest
from service.core.chat import get_model_answer
from service.core.rag.retrieval import retrieve_content


router = APIRouter()

@router.post("/ai_search/")
def ai_search(request: ChatRequest):
    question = request.message
    references = retrieve_content(question)

    context = "\n".join(
        f"[{item['source']}] {item['text']}"
        for item in references
    )

    prompt = (
        "请根据参考资料回答问题，并标注用到的来源。"
        "如果资料不足以回答，请明确说明。\n\n"
        f"参考资料：\n{context}\n\n"
        f"用户问题：{question}"
    )

    answer = get_model_answer(prompt)
    return {"answer": answer}