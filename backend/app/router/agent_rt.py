# 科研 Agent 的 HTTP 入口。工具选择和执行由 service.agent 负责。
import logging

from fastapi import APIRouter, HTTPException
from openai import OpenAIError
from pydantic import BaseModel
from pymilvus.exceptions import MilvusException

from schemas.chat import ChatRequest
from service.agent.agent import run_research_agent


router = APIRouter()
logger = logging.getLogger(__name__)


class ResearchResponse(BaseModel):
    answer: str
    # 记录本次实际执行的工具，便于在 /docs 查看模型有没有选择检索。
    tools_used: list[str]


@router.post("/deep_research/", response_model=ResearchResponse)
def deep_research(request: ChatRequest) -> ResearchResponse:
    question = request.message.strip()
    if not question:
        raise HTTPException(status_code=422, detail="请输入研究问题。")

    try:
        answer, tools_used = run_research_agent(question)
    except (OpenAIError, MilvusException, ValueError) as exc:
        logger.exception("科研 Agent 调用失败")
        raise HTTPException(status_code=502, detail="科研助手暂时无法完成请求。") from exc

    return ResearchResponse(answer=answer, tools_used=tools_used)
