import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

env_file = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_file)

def get_model_answer(message: str) -> str:
    with OpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1",
    ) as client:
        response = client.responses.create(
            model="qwen3.8-flash",
            input=message,
        )

    return response.output_text