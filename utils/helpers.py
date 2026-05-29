"""
utils/helpers.py - 辅助工具函数
"""

import json
import re


def format_json(text: str) -> str:
    """格式化 JSON 字符串"""
    try:
        obj = json.loads(text)
        return json.dumps(obj, ensure_ascii=False, indent=2)
    except (json.JSONDecodeError, TypeError):
        return text


def truncate_text(text: str, max_len: int = 100) -> str:
    """截断文本"""
    if len(text) <= max_len:
        return text
    return text[:max_len - 3] + "..."


def find_element_centers(screenshot_path: str):
    """
    使用 OpenCV 在截图中查找 UI 元素中心坐标
    可用于辅助模型定位

    Args:
        screenshot_path: 截图路径
    """
    try:
        import cv2
        import numpy as np
    except ImportError:
        print("需要安装 opencv-python: pip install opencv-python")
        return []

    img = cv2.imread(screenshot_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 边缘检测
    edges = cv2.Canny(gray, 50, 150)

    # 查找轮廓
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL,
                                    cv2.CHAIN_APPROX_SIMPLE)

    elements = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w > 20 and h > 10:  # 过滤太小的噪声
            center_x = x + w // 2
            center_y = y + h // 2
            elements.append({
                "x": center_x,
                "y": center_y,
                "width": w,
                "height": h,
            })

    return elements
