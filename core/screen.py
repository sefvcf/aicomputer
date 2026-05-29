"""
screen.py - 屏幕截图与图像处理模块
支持多显示器、Retina 缩放、区域截图
"""

import io
import base64
from pathlib import Path
from PIL import Image

import mss
import mss.tools


class ScreenCapture:
    """屏幕截图 """

    def __init__(self, scale: float = 1.0, save_dir: Path = None):
        self.scale = scale
        self.save_dir = save_dir
        self._sct = mss.mss()

    def capture_full(self) -> Image.Image:
        """截取全屏，返回 PIL Image"""
        raw = self._sct.grab(self._sct.monitors[1])  # monitor 1 = 主屏
        img = Image.frombytes("RGB", raw.size, raw.raw, "raw", "BGRX")
        if self.scale != 1.0:
            w, h = int(img.width * self.scale), int(img.height * self.scale)
            img = img.resize((w, h), Image.LANCZOS)
        return img

    def capture_monitor(self, monitor_index: int = 1) -> Image.Image:
        """截取指定显示器"""
        raw = self._sct.grab(self._sct.monitors[monitor_index])
        img = Image.frombytes("RGB", raw.size, raw.raw, "raw", "BGRX")
        if self.scale != 1.0:
            w, h = int(img.width * self.scale), int(img.height * self.scale)
            img = img.resize((w, h), Image.LANCZOS)
        return img

    def capture_region(self, left: int, top: int, width: int, height: int) -> Image.Image:
        """截取指定区域"""
        region = {"left": left, "top": top, "width": width, "height": height}
        raw = self._sct.grab(region)
        return Image.frombytes("RGB", raw.size, raw.raw, "raw", "BGRX")

    def to_base64(self, img: Image.Image, format: str = "PNG") -> str:
        """将 PIL Image 转为 base64 字符串"""
        buf = io.BytesIO()
        img.save(buf, format=format)
        return base64.b64encode(buf.getvalue()).decode("utf-8")

    def save_screenshot(self, img: Image.Image, name: str = "screenshot") -> Path:
        """保存截图到文件"""
        if not self.save_dir:
            self.save_dir = Path("screenshots")
        self.save_dir.mkdir(parents=True, exist_ok=True)
        path = self.save_dir / f"{name}.png"
        img.save(path)
        return path

    def get_monitor_info(self) -> list[dict]:
        """获取所有显示器信息"""
        return [
            {
                "index": i,
                "width": m["width"],
                "height": m["height"],
                "left": m["left"],
                "top": m["top"],
            }
            for i, m in enumerate(self._sct.monitors)
            if i > 0  # skip monitor 0 (virtual)
        ]

    def release(self):
        """释放资源"""
        self._sct.close()
