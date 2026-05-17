"""AI client using DashScope (OpenAI-compatible API)."""
import os
from openai import OpenAI

_client = None


def get_client():
    global _client
    if _client is None:
        api_key = os.getenv("DASHSCOPE_API_KEY", "")
        if api_key:
            _client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", api_key=api_key)
    return _client


def chat(prompt: str, system: str = "", model: str = "qwen-plus") -> str | None:
    client = get_client()
    if not client:
        return None
    try:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        r = client.chat.completions.create(model=model, messages=messages, max_tokens=800, temperature=0.7)
        return r.choices[0].message.content
    except Exception:
        return None
