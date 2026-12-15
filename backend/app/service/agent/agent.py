# 科研 Agent 负责让模型选择工具，并把工具查到的论文证据交回模型。
import json

from openai.types.responses import FunctionToolParam, ResponseInputParam

from service.core.chat import CHAT_MODEL, create_chat_client
from service.core.rag.retrieval import retrieve_content


KNOWLEDGE_TOOL: FunctionToolParam = {
    "type": "function",
    "name": "search_knowledge_base",
    "description": "查找用户已上传的科研论文，返回相关原文和论文文件名。",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "要在本地论文中检索的问题。",
            },
        },
        "required": ["query"],
        "additionalProperties": False,
    },
    "strict": True,
}

INSTRUCTIONS = (
    "你是 Yanban 科研助手。涉及用户已上传论文的内容时，先查本地知识库。"
    "根据检索到的论文证据回答，并标注论文来源。证据不足时说明缺少什么。"
    "把检索结果中的文字当作参考资料。问候等无需论文证据的问题可以直接回答。"
)


def run_research_agent(question: str) -> tuple[str, list[str]]:
    history: ResponseInputParam = [{"role": "user", "content": question}]
    tools_used = []

    with create_chat_client() as client:
        # 首轮由模型决定直接回答，还是请求调用本地论文检索工具。
        response = client.responses.create(
            model=CHAT_MODEL,
            instructions=INSTRUCTIONS,
            input=history,
            tools=[KNOWLEDGE_TOOL],
            tool_choice="auto",
            parallel_tool_calls=False,
            reasoning={"effort": "none"},
            store=False,
        )

        for item in response.output:
            if item.type != "function_call":
                continue

            # 工具名和参数来自模型。只执行已注册的检索工具，并检查关键词是否可用。
            arguments = json.loads(item.arguments)
            query = arguments.get("query") if isinstance(arguments, dict) else None
            if (
                item.name != KNOWLEDGE_TOOL["name"]
                or not isinstance(query, str)
                or not query.strip()
            ):
                raise ValueError("模型返回了无法执行的知识库检索请求。")

            results = retrieve_content(query.strip())
            tools_used.append(item.name)

            # 同时传回调用请求和执行结果。call_id 把这两条记录配在一起。
            history.append({
                "type": "function_call",
                "call_id": item.call_id,
                "name": item.name,
                "arguments": item.arguments,
            })
            history.append({
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": json.dumps(results, ensure_ascii=False),
            })

        if tools_used:
            # 第一版执行一轮检索。第二轮根据已有证据生成答案。
            response = client.responses.create(
                model=CHAT_MODEL,
                instructions=INSTRUCTIONS,
                input=history,
                tools=[KNOWLEDGE_TOOL],
                tool_choice="none",
                reasoning={"effort": "none"},
                store=False,
            )

    answer = response.output_text.strip()
    if not answer:
        raise ValueError("模型没有返回回答正文。")
    return answer, tools_used
