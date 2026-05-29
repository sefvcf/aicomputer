"""
agents/agent.py - AI 桌面 Agent 主循环
截图 → 模型分析 → 执行操作 → 循环，直到任务完成
"""

import json
import re
import time
from pathlib import Path
from typing import Optional

from core.screen import ScreenCapture
from core.controller import Controller, ActionError, SafetyViolation
from llm.factory import create_llm, SYSTEM_PROMPT
from llm.base import LLMProvider


class DesktopAgent:
    """
    AI 桌面操控 Agent

    工作流程：
    1. 截取当前屏幕
    2. 发送截图+任务给 AI 模型
    3. 解析模型返回的 JSON 操作指令
    4. 执行操作
    5. 检查是否完成，否则回到步骤 1
    """

    def __init__(
        self,
        llm: LLMProvider = None,
        screen: ScreenCapture = None,
        controller: Controller = None,
        max_steps: int = 20,
        step_delay: float = 1.0,
        save_screenshots: bool = False,
        screenshot_dir: Path = None,
    ):
        self.llm = llm
        self.screen = screen or ScreenCapture()
        self.controller = controller or Controller()
        self.max_steps = max_steps
        self.step_delay = step_delay
        self.save_screenshots = save_screenshots
        self.screenshot_dir = screenshot_dir or Path("screenshots")
        self.history: list[dict] = []

    def run(self, task: str) -> bool:
        """
        执行一个任务

        Args:
            task: 任务描述，如 "打开计算器并计算 100+200"

        Returns:
            是否成功完成
        """
        print(f"\n{'='*50}")
        print(f"🤖 开始执行任务: {task}")
        print(f"{'='*50}\n")

        self.history = []

        for step in range(1, self.max_steps + 1):
            print(f"\n[Step {step}/{self.max_steps}]")

            # 1. 截图
            img = self.screen.capture_full()
            img_b64 = self.screen.to_base64(img)

            if self.save_screenshots:
                self.screen.save_screenshot(img, f"step_{step:03d}")

            # 2. 获取 AI 决策
            action = self._get_action(img_b64, task)
            if not action:
                print("  ❌ 模型返回无效决策")
                continue

            reason = action.get("reason", "")
            action_type = action.get("action", "")

            print(f"  🧠 {reason}")
            print(f"  🎯 {json.dumps(action, ensure_ascii=False)}")

            # 3. 检查是否完成
            if action_type == "done":
                print(f"\n✅ 任务完成! (共 {step} 步)")
                return True

            if action_type == "fail":
                print(f"\n❌ 任务失败: {reason}")
                return False

            # 4. 执行操作
            try:
                self._execute(action)
                self.history.append({"role": "assistant", "content": json.dumps(action)})
            except SafetyViolation as e:
                print(f"  ⛔ 安全拦截: {e}")
                self.history.append({"role": "assistant", "content": json.dumps({
                    "action": "fail", "reason": f"安全拦截: {e}"
                })})
                return False
            except ActionError as e:
                print(f"  ⚠️ 操作失败: {e}")
                continue
            except Exception as e:
                print(f"  ⚠️ 执行异常: {e}")
                continue

            # 5. 等待 UI 响应
            time.sleep(self.step_delay)

        print(f"\n⚠️ 达到最大步数 ({self.max_steps})，停止")
        return False

    def _get_action(self, img_b64: str, task: str) -> Optional[dict]:
        """让模型分析截图并返回操作指令"""
        try:
            resp = self.llm.chat_with_image(
                system_prompt=SYSTEM_PROMPT,
                user_text=f"任务：{task}\n请分析截图并返回下一步操作。",
                image_base64=img_b64,
            )
            return self._parse_action(resp.content)
        except Exception as e:
            print(f"  ⚠️ 模型调用失败: {e}")
            return None

    def _parse_action(self, text: str) -> Optional[dict]:
        """从模型回复中解析 JSON 操作指令"""
        # 去掉 markdown 代码块标记
        text = re.sub(r'```(?:json)?\s*', '', text)
        text = text.strip().rstrip('`').strip()

        # 尝试解析 JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 尝试用正则提取
        match = re.search(r'\{[^{}]*"action"[^{}]*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        print(f"  ⚠️ 无法解析模型输出: {text[:100]}...")
        return None

    def _execute(self, action: dict):
        """执行操作指令"""
        act = action.get("action")

        if act == "click":
            self.controller.click(action.get("x"), action.get("y"))

        elif act == "right_click":
            self.controller.right_click(action.get("x"), action.get("y"))

        elif act == "double_click":
            self.controller.double_click(action.get("x"), action.get("y"))

        elif act == "drag":
            self.controller.drag(
                action["start_x"], action["start_y"],
                action["end_x"], action["end_y"],
            )

        elif act == "scroll":
            clicks = action.get("clicks", 3)
            if action.get("direction") == "down":
                clicks = -abs(clicks)
            else:
                clicks = abs(clicks)
            self.controller.scroll(clicks)

        elif act == "type":
            self.controller.type_text(action.get("text", ""))

        elif act == "press":
            self.controller.press_key(action.get("key", ""))

        elif act == "hotkey":
            keys = action.get("keys", [])
            if isinstance(keys, list):
                self.controller.hotkey(*keys)
            else:
                self.controller.hotkey(keys)

        elif act == "wait":
            time.sleep(action.get("seconds", 1))

        else:
            print(f"  ⚠️ 未知操作: {act}")
