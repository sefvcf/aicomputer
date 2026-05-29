"""
llm/openai_client.py - OpenAI / Anthropic 兼容接口
支持 OpenAI、Anthropic、Azure、自部署等兼容接口
"""

from typing import Optional

from openai import OpenAI

from .base import LLMProvider, LLMResponse


class OpenAIProvider(LLMProvider):
    """
    OpenAI 兼容接口客户端
    支持：OpenAI、Anthropic（通过 API 聚合层）、Azure、自部署 vLLM 等
    """

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o",
        base_url: str = "https://api.openai.com/v1",
    ):
        self._model = model
        self._client = OpenAI(api_key=api_key, base_url=base_url)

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
        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_text},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_base64}",
                            "detail": "high",  # high/auto/low
                        },
                    },
                ],
            },
        ]
        return self._call(messages, max_tokens, temperature)

    def chat(
        self,
        messages: list[dict],
        max_tokens: int = 500,
        temperature: float = 0,
    ) -> LLMResponse:
        return self._call(messages, max_tokens, temperature)

    def _call(
        self,
        messages: list[dict],
        max_tokens: int = 500,
        temperature: float = 0,
    ) -> LLMResponse:
        resp = self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return LLMResponse(
            content=resp.choices[0].message.content,
            model=resp.model,
            usage={
                "prompt": resp.usage.prompt_tokens if resp.usage else 0,
                "completion": resp.usage.completion_tokens if resp.usage else 0,
                "total": resp.usage.total_tokens if resp.usage else 0,
            } if resp.usage else None,
        )
