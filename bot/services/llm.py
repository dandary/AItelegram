from __future__ import annotations

from openai import AsyncOpenAI

from bot.config import CEREBRAS_API_KEY, CEREBRAS_BASE_URL


def get_llm_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=CEREBRAS_API_KEY,
        base_url=CEREBRAS_BASE_URL,
    )
