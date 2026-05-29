"""
llm/ollama_client.py - 本地 Ollama API 客户端
支持 Qwen-VL、LLaVA、Gemma 等本地视觉模型
"""

import json
from typing import Optional

import requests

from .base import LLMProvider, LLMResponse


class OllamaProvider(LLMProvider):
    """Ollama 本地模型客户端"""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5-vl-7b",
    ):
        self._base_url = base_url.rstrip("/")
        self._model = model

    @property
    def name(self) -> str:
        return self._model

    def chat_with_image(
        self,
        system_prompt: str,
        user_text: str,
        image_base64: str,
        max_tokens: int = 500,
        temperature: float = 0,
    ) -> LLMResponse:
        payload = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": user_text,
                    "images": [image_base64],  # Ollama 原生图片支持
                },
            ],
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            },
            "stream": False,
        }
        return self._call(payload)

    def chat(
        self,
        messages: list[dict],
        max_tokens: int = 500,
        temperature: float = 0,
    ) -> LLMResponse:
        payload = {
            "model": self._model,
            "messages": messages,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            },
            "stream": False,
        }
        return self._call(payload)

    def _call(self, payload: dict) -> LLMResponse:
        try:
            resp = requests.post(
                f"{self._base_url}/api/chat",
                json=payload,
                timeout=60,
            )
            resp.raise_for_status()
            data = resp.json()
            return LLMResponse(
                content=data["message"]["content"],
                model=data.get("model", self._model),
                usage={
                    "prompt_eval": data.get("prompt_eval_count", 0),
                    "eval": data.get("eval_count", 0),
                },
            )
        except requests.ConnectionError:
            raise ConnectionError(
                f"无法连接到 Ollama ({self._base_url})，请确认 Ollama 正在运行"
            )

    def list_models(self) -> list[str]:
        """列出本地已安装的模型"""
        try:
            resp = requests.get(f"{self._base_url}/api/tags", timeout=5)
            resp.raise_for_status()
            return [m["name"] for m in resp.json().get("models", [])]
        except requests.ConnectionError:
            return []
