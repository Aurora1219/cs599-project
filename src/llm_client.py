from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

import requests

from config import settings


@dataclass
class LLMResponse:
    content: str
    provider: str
    ok: bool
    error: Optional[str] = None


class DeepSeekClient:
    def __init__(self, api_key: str | None = None, base_url: str | None = None, model: str | None = None):
        self.api_key = api_key or settings.deepseek_api_key
        self.base_url = (base_url or settings.deepseek_base_url).rstrip("/")
        self.model = model or settings.deepseek_model

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.3, timeout: int = 45) -> LLMResponse:
        if not self.api_key:
            return LLMResponse(content="", provider="offline", ok=False, error="未配置 DEEPSEEK_API_KEY，系统已切换为离线规则模式。")

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": False,
                },
                timeout=timeout,
            )
            response.raise_for_status()
            payload = response.json()
            content = payload["choices"][0]["message"]["content"]
            return LLMResponse(content=content, provider="deepseek", ok=True)
        except Exception as exc:
            return LLMResponse(content="", provider="deepseek", ok=False, error=str(exc))
