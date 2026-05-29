"""
llm/base.py - LLM Provider 抽象基类
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class LLMResponse:
    """模型响应"""
    content: str
    model: str
    usage: Optional[dict] = None


class LLMProvider(ABC):
    """LLM 供应商抽象基类"""

    @abstractmethod
    def chat_with_image(
        self,
        system_prompt: str,
        user_text: str,
        image_base64: str,
        max_tokens: int = 500,
        temperature: float = 0,
    ) -> LLMResponse:
        """发送截图+文本给模型，获取决策"""
        pass

    @abstractmethod
    def chat(
        self,
        messages: list[dict],
        max_tokens: int = 500,
        temperature: float = 0,
    ) -> LLMResponse:
        """纯文本对话"""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """模型名称"""
        pass
