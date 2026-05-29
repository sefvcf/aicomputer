# AI Computer Control Agent
# 配置中心

import os
from pathlib import Path

# 根目录
ROOT = Path(__file__).parent

# ===== LLM 配置 =====
# 支持的 provider: "openai" | "anthropic" | "ollama" | "custom"
LLM_PROVIDER = os.getenv("AICC_LLM_PROVIDER", "openai")

# OpenAI / 兼容接口
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# Anthropic
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

# Ollama (本地部署)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-vl-7b")  # 视觉模型

# ===== Agent 配置 =====
MAX_STEPS = int(os.getenv("AICC_MAX_STEPS", "20"))       # 最大执行步数
STEP_DELAY = float(os.getenv("AICC_STEP_DELAY", "1.0"))  # 步间延时(秒)
FAILSAFE = True                                           # 鼠标移到左上角紧急停止
CONFIRM_DANGER = True                                     # 危险操作前确认

# ===== 截图配置 =====
SCREENSHOT_SCALE = float(os.getenv("AICC_SCALE", "1.0"))  # Retina 缩放因子
SAVE_SCREENSHOTS = False                                  # 保存中间截图用于调试
SCREENSHOT_DIR = ROOT / "screenshots"

# ===== 安全规则 =====
# 包含这些关键词的操作需要二次确认
DANGEROUS_KEYWORDS = [
    "delete", "remove", "format", "shutdown", "reboot",
    "rm -rf", "del /f", "format c:",
]

# 禁止执行的快捷键组合
BLOCKED_HOTKEYS = [
    ("ctrl", "alt", "del"),
    ("win", "r"),
]
