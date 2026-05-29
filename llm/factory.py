"""
llm/factory.py - LLM Provider 工厂
根据配置自动选择合适的 AI 模型后端
"""

from .base import LLMProvider
from .openai_client import OpenAIProvider
from .ollama_client import OllamaProvider

# 内置推荐 prompt（agent 会在此基础上补充）
SYSTEM_PROMPT = """你是一个桌面操作助手。你会看到用户的屏幕截图和一个任务。
请分析截图中的 UI 元素位置和状态，返回下一步操作。

可用的操作（返回 JSON，不要多余文字）:

## 鼠标操作
{"action":"click","x":100,"y":200,"reason":"点击搜索框"}
{"action":"right_click","x":100,"y":200,"reason":"右键菜单"}
{"action":"double_click","x":100,"y":200,"reason":"双击打开"}
{"action":"drag","start_x":100,"start_y":200,"end_x":300,"end_y":400,"reason":"拖拽文件"}
{"action":"scroll","direction":"down","clicks":5,"reason":"向下滚动"}

## 键盘操作
{"action":"type","text":"hello world","reason":"输入文字"}
{"action":"press","key":"enter","reason":"确认"}
{"action":"hotkey","keys":["ctrl","c"],"reason":"复制"}
{"action":"hotkey","keys":["alt","tab"],"reason":"切换窗口"}

## 控制
{"action":"done","reason":"任务完成"}
{"action":"fail","reason":"无法完成，说明原因"}

规则：
1. 坐标基于截图分辨率，左上角为 (0,0)
2. 优先用 tab/enter 操作表单，不到最后才用鼠标
3. 需要输入文字时，先 click 定位再 type
4. 复杂任务分多步完成，每次只做一个操作
5. 操作前先确认目标元素在截图中可见"""


def create_llm(
    provider: str = "openai",
    api_key: str = "",
    model: str = "",
    base_url: str = "",
) -> LLMProvider:
    """
    创建 LLM 供应商实例

    Args:
        provider: "openai" | "anthropic" | "ollama"
        api_key: API 密钥
        model: 模型名称
        base_url: API 地址

    Returns:
        LLMProvider 实例
    """
    provider = provider.lower().strip()

    if provider == "ollama":
        return OllamaProvider(
            base_url=base_url or "http://localhost:11434",
            model=model or "qwen2.5-vl-7b",
        )

    # OpenAI 兼容（包括 Anthropic 通过代理层）
    return OpenAIProvider(
        api_key=api_key,
        model=model or "gpt-4o",
        base_url=base_url or "https://api.openai.com/v1",
    )
