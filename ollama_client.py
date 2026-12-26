"""The one seam to the local Ollama server.

Everything Ollama-specific lives here: where the server is, which model
answers, how long to wait, and how the reply is parsed. Callers (the
pipeline) just pass messages and get text back, so changing the model or
the server address is a one-line change in one place.

Tests cross this seam with an in-memory adapter instead of a real server:
pass fake ``chat``/``chat_json`` callables to ``pipeline.generate``.
"""

import json
import os

import httpx

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL = os.environ.get("PROMPTER_MODEL", "qwen2.5:3b")


async def _post(messages, timeout, json_mode):
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
    }
    if json_mode:
        payload["format"] = "json"

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        return response.json()["message"]["content"]


async def chat(messages, timeout=180):
    """Send messages to the model and return the reply text."""
    return await _post(messages, timeout, json_mode=False)


async def chat_json(messages, timeout=120):
    """Send messages and parse the reply as JSON."""
    content = await _post(messages, timeout, json_mode=True)
    return json.loads(content)
