
import os

from dotenv import load_dotenv
from autogen import LLMConfig


load_dotenv(override=True)


def get_llm_config():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env")

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    config = LLMConfig(
        {
            "api_type": "openai",
            "model": model,
            "api_key": api_key,
            "base_url": "https://api.groq.com/openai/v1"
        },
        temperature=0.2
    )

    return config
