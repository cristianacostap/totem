"""Cliente mínimo para la API de DeepSeek (formato OpenAI)."""
from __future__ import annotations

import os

import httpx

DEFAULT_TIMEOUT = httpx.Timeout(45.0, connect=10.0)


class LLMError(RuntimeError):
    pass


class DeepSeek:
    def __init__(self, cfg: dict):
        self.base_url = cfg["brain"].get("base_url", "https://api.deepseek.com").rstrip("/")
        self.model = cfg["brain"].get("model", "deepseek-flash")
        key_env = cfg["brain"].get("api_key_env", "DEEPSEEK_API_KEY")
        self.api_key = os.environ.get(key_env, "")
        if not self.api_key:
            raise LLMError(f"falta la variable de entorno {key_env}")

    async def chat(self, messages: list[dict], *, json_mode: bool = False,
                   temperature: float = 0.7, max_tokens: int = 400,
                   thinking: bool = False) -> str:
        payload: dict = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if thinking:
            payload["thinking"] = {"type": "enabled"}
            payload["reasoning_effort"] = "low"
        else:
            # Sin esto el modelo razona por defecto y se come el max_tokens: content vuelve vacío.
            payload["thinking"] = {"type": "disabled"}
            payload["temperature"] = temperature
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as client:
            r = await client.post(f"{self.base_url}/chat/completions", json=payload, headers=headers)
        if r.status_code != 200:
            raise LLMError(f"deepseek {r.status_code}: {r.text[:200]}")
        data = r.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise LLMError(f"respuesta inesperada: {data}") from exc
