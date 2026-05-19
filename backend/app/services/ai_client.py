"""AI client using DashScope (OpenAI-compatible API)."""
import os
import logging
from openai import OpenAI

logger = logging.getLogger("subsai")

_client = None


def get_client():
    global _client
    if _client is None:
        api_key = os.getenv("DASHSCOPE_API_KEY", "")
        if api_key:
            _client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", api_key=api_key)
    return _client


def chat(prompt: str, system: str = "", model: str = os.getenv("DASHSCOPE_MODEL", "qwen-plus"), max_tokens: int = 800) -> str | None:
    client = get_client()
    if not client:
        return None
    try:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        r = client.chat.completions.create(model=model, messages=messages, max_tokens=max_tokens, temperature=0.7)
        return r.choices[0].message.content
    except Exception as e:
        logger.warning("AI call failed: %s", e)
        return None


async def ask_ai(prompt: str, system: str = "", model: str = os.getenv("DASHSCOPE_MODEL", "qwen-plus"), max_tokens: int = 800) -> str | None:
    """Async wrapper around chat()."""
    return chat(prompt, system, model, max_tokens)
