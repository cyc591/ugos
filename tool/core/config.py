"""
配置管理模块
============
职责：保存/读取"记住地址与账号"，密码永不落盘。

存储位置：%APPDATA%\\ugreen-sleep-monitor\\config.json
保存字段：设备名、IP、端口、账号（不含密码、不含密钥）
"""

import json
import os

APP_DIR_NAME = "ugreen-sleep-monitor"


def _config_path() -> str:
    """返回配置文件路径（Windows 用 APPDATA，其他系统用 home）"""
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, APP_DIR_NAME)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "config.json")


def load_config() -> dict:
    """读取配置，文件不存在或损坏时返回空字典"""
    try:
        with open(_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(name: str, host: str, port: int, user: str, remember: bool) -> None:
    """
    保存配置。remember=False 时清空已保存的连接信息（密码从不保存）。
    """
    if not remember:
        data = {}
    else:
        data = {
            "name": name or "",
            "host": host or "",
            "port": int(port),
            "user": user or "",
        }
    with open(_config_path(), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_config_path() -> str:
    """给界面显示用：配置存在哪"""
    return _config_path()


# ---------- 窗口尺寸记忆（单独文件，点"清除记录"不影响） ----------
def _window_path() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, APP_DIR_NAME, "window.json")


def load_window_size(default_w: int = 1280, default_h: int = 860) -> tuple:
    """读取上次关闭时的窗口尺寸；无记录或异常时返回默认值"""
    try:
        with open(_window_path(), "r", encoding="utf-8") as f:
            d = json.load(f)
        w, h = int(d.get("width", 0)), int(d.get("height", 0))
        if w >= 800 and h >= 600:
            return (w, h)
    except Exception:
        pass
    return (default_w, default_h)


def save_window_size(w: int, h: int) -> None:
    """关闭窗口时保存当前尺寸"""
    try:
        w, h = int(w), int(h)
        if w < 800 or h < 600:
            return
        with open(_window_path(), "w", encoding="utf-8") as f:
            json.dump({"width": w, "height": h}, f)
    except Exception:
        pass
