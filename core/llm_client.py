"""Small Ollama HTTP client. It refuses non-loopback endpoints."""
from __future__ import annotations

from typing import Any

import requests

from config.settings import validate_local_ollama_url


class OllamaClient:
    def __init__(self, base_url: str, model: str = "qwen3:4b", timeout: int = 120, session: Any = None):
        self.base_url = validate_local_ollama_url(base_url)
        self.model = model
        self.timeout = timeout
        self.session = session or requests.Session()

    def is_available(self) -> bool:
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=3)
            return response.ok
        except requests.RequestException:
            return False

    def chat(self, system_prompt: str, user_prompt: str) -> str:
        try:
            response = self.session.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "stream": False,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "options": {"temperature": 0.1},
                    "think": False,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
            answer = payload.get("message", {}).get("content", "")
            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError("Ollama returned an empty response")
            return answer.strip()
        except requests.RequestException as exc:
            raise RuntimeError(f"Could not reach local Ollama at {self.base_url}. Is Ollama running? ({exc})") from exc
