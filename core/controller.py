"""
controller.py - 鼠标和键盘控制模块
封装 pyautogui，提供安全的操作接口
"""

import time
import pyautogui

# 安全模式：鼠标移到左上角(0,0)紧急停止
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1  # 每次操作后短暂停顿


class ActionError(Exception):
    """操作执行失败"""
    pass


class SafetyViolation(Exception):
    """安全规则违规"""
    pass


# 危险操作关键词
DANGEROUS_ACTIONS = ["delete", "remove", "format", "shutdown", "reboot", "wipe"]

# 禁止的快捷键
BLOCKED_HOTKEYS = [
    ("ctrl", "alt", "del"),
    ("win", "r"),
    ("ctrl", "shift", "esc"),
]


class Controller:
    """安全的鼠标键盘控制器"""

    def __init__(self, confirm_danger: bool = True):
        self.confirm_danger = confirm_danger
        self.screen_width, self.screen_height = pyautogui.size()

    # ===== 鼠标操作 =====

    def move_to(self, x: int, y: int, duration: float = 0.3):
        """移动鼠标到指定坐标"""
        self._validate_coords(x, y)
        pyautogui.moveTo(x, y, duration=duration)

    def click(self, x: int = None, y: int = None, button: str = "left"):
        """点击鼠标"""
        if x is not None and y is not None:
            self._validate_coords(x, y)
            pyautogui.click(x, y, button=button)
        else:
            pyautogui.click(button=button)

    def double_click(self, x: int = None, y: int = None):
        """双击"""
        if x is not None and y is not None:
            self._validate_coords(x, y)
            pyautogui.doubleClick(x, y)
        else:
            pyautogui.doubleClick()

    def right_click(self, x: int = None, y: int = None):
        """右键点击"""
        self.click(x, y, button="right")

    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int, duration: float = 0.5):
        """拖拽"""
        self._validate_coords(start_x, start_y)
        self._validate_coords(end_x, end_y)
        pyautogui.moveTo(start_x, start_y, duration=0.2)
        pyautogui.drag(end_x - start_x, end_y - start_y, duration=duration)

    def scroll(self, clicks: int = -3):
        """滚动。负数=向下，正数=向上"""
        pyautogui.scroll(clicks)

    # ===== 键盘操作 =====

    def type_text(self, text: str, interval: float = 0.05):
        """输入文本"""
        pyautogui.write(text, interval=interval)

    def press_key(self, key: str):
        """按单个键"""
        pyautogui.press(key)

    def hotkey(self, *keys: str):
        """组合键： hotkey('ctrl', 'c') = 复制"""
        self._check_blocked_hotkeys(keys)
        pyautogui.hotkey(*keys)

    # ===== 实用组合 =====

    def select_all(self):
        """全选 Ctrl+A"""
        self.hotkey("ctrl", "a")

    def copy(self):
        """复制 Ctrl+C"""
        self.hotkey("ctrl", "c")

    def paste(self):
        """粘贴 Ctrl+V"""
        self.hotkey("ctrl", "v")

    def cut(self):
        """剪切 Ctrl+X"""
        self.hotkey("ctrl", "x")

    def undo(self):
        """撤销 Ctrl+Z"""
        self.hotkey("ctrl", "z")

    def enter(self):
        """回车"""
        self.press_key("enter")

    def tab(self):
        """Tab"""
        self.press_key("tab")

    def escape(self):
        """Esc"""
        self.press_key("escape")

    def backspace(self):
        """退格"""
        self.press_key("backspace")

    # ===== 安全与辅助 =====

    def get_position(self) -> tuple:
        """获取当前鼠标位置"""
        return pyautogui.position()

    def _validate_coords(self, x: int, y: int):
        """校验坐标是否在屏幕范围内"""
        margin = 10  # 允许少许越界
        if x < -margin or x > self.screen_width + margin:
            raise ActionError(f"x={x} 超出屏幕范围 (0~{self.screen_width})")
        if y < -margin or y > self.screen_height + margin:
            raise ActionError(f"y={y} 超出屏幕范围 (0~{self.screen_height})")

    def _check_blocked_hotkeys(self, keys: tuple):
        """检查是否为禁止的快捷键"""
        for blocked in BLOCKED_HOTKEYS:
            if all(k.lower() in [key.lower() for key in keys] for k in blocked):
                raise SafetyViolation(
                    f"禁止执行快捷键: {'+'.join(keys)} (系统安全)"
                )

    def is_safe_action(self, action_text: str) -> bool:
        """检查操作描述是否包含危险关键词"""
        text = action_text.lower()
        for keyword in DANGEROUS_ACTIONS:
            if keyword in text:
                return False
        return True
