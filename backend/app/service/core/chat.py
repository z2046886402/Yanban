import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

env_file = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_file)

CHAT_MODEL = "qwen3.8-flash"


def create_chat_client() -> OpenAI:
    # 普通问答和科研 Agent 共用百炼的地址与密钥配置。
    return OpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1",
    )


def get_model_answer(message: str) -> str:
    with create_chat_client() as client:
        response = client.responses.create(
            model=CHAT_MODEL,
            input=message,
        )

    return response.output_text
