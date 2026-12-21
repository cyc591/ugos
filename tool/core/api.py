"""
API 桥接层
==========
暴露给前端界面（pywebview 的 JS）调用的所有方法。
前端只调这里的方法，不接触 SSH 细节；改诊断逻辑请改 scripts/*.sh。
"""

import os
import sys

from core.config import load_config, save_config, get_config_path
from core.ssh_client import SSHClient


def resource_path(rel: str) -> str:
    """兼容"源码直接运行"和"PyInstaller 打包"两种情况下的资源路径"""
    base = getattr(sys, "_MEIPASS", None)  # 打包后 PyInstaller 的临时目录
    if base:
        return os.path.join(base, rel)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, rel)


class Api:
    def __init__(self):
        self.ssh = SSHClient()

    # ---------------- 连接管理 ----------------
    def connect(self, host, port, user, password, remember=False):
        """连接 NAS。密码只留在内存，不写盘。remember 只保存 IP/端口/账号。"""
        try:
            port = int(port)
        except (ValueError, TypeError):
            return {"ok": False, "error": "端口必须是数字"}
        r = self.ssh.connect(host, port, user, password)
        if r.get("ok") and remember:
            save_config("", host, port, user, True)
        return r

    def disconnect(self):
        self.ssh.close()
        return {"ok": True, "text": "已断开连接"}

    def status(self):
        return {"connected": self.ssh.is_connected(), "info": dict(self.ssh.info)}

    # ---------------- 本地配置 ----------------
    def load_config(self):
        return load_config()

    def clear_config(self):
        save_config("", "", 22, "", False)
        return {"ok": True}

    def get_config_path(self):
        return get_config_path()

    # ---------------- 诊断功能 ----------------
    def _run_script(self, name: str, timeout: int = 90) -> dict:
        """执行内置诊断脚本，统一返回 {ok, text}"""
        if not self.ssh.is_connected():
            return {"ok": False, "text": "请先连接 NAS 再执行检测。"}
        path = resource_path(os.path.join("scripts", name))
        r = self.ssh.run_script(path, timeout=timeout)
        text = r["stdout"].rstrip()
        if r["stderr"].strip():
            text += "\n[命令提示] " + r["stderr"].strip()
        ok = bool(text.strip()) or r["code"] == 0
        return {"ok": ok, "text": text or "(脚本无输出)"}

    def run_sleep_status(self):
        """功能1：硬盘休眠状态一览"""
        return self._run_script("sleep_status.sh", 90)

    def run_find_hog(self):
        """功能2：找出不休眠的盘和占用它的应用（含10秒IO采样）"""
        return self._run_script("find_hog.sh", 90)

    def run_force_sleep(self):
        """功能4：强制硬盘休眠（hdparm -y，用于复现抓取）"""
        return self._run_script("force_sleep.sh", 60)

    def start_catch_wakeup(self):
        """功能3a：启动'唤醒瞬间抓现场'驻留监听"""
        return self._run_script("catch_wakeup_start.sh", 60)

    def read_catch_wakeup(self):
        """功能3b：读取抓取结果"""
        return self._run_script("catch_wakeup_read.sh", 60)

    def stop_catch_wakeup(self):
        """功能3c：停止驻留监听"""
        return self._run_script("catch_wakeup_stop.sh", 60)

    # ---------------- 剪贴板 ----------------
    def copy_text(self, text: str) -> dict:
        """
        把文本写入 Windows 系统剪贴板。
        注意：必须正确声明 ctypes 的 argtypes/restype——
        64 位系统上 GlobalAlloc/GlobalLock 返回的句柄是指针，默认 c_int 会截断导致失败。
        """
        try:
            import ctypes
            from ctypes import wintypes

            kernel32 = ctypes.windll.kernel32
            user32 = ctypes.windll.user32
            CF_UNICODETEXT = 13
            GMEM_MOVEABLE = 0x0002

            # 关键：声明参数与返回类型，避免 64 位指针被截断
            kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
            kernel32.GlobalAlloc.restype = wintypes.HANDLE
            kernel32.GlobalLock.argtypes = [wintypes.HANDLE]
            kernel32.GlobalLock.restype = wintypes.LPVOID
            kernel32.GlobalUnlock.argtypes = [wintypes.HANDLE]
            kernel32.GlobalUnlock.restype = wintypes.BOOL
            user32.OpenClipboard.argtypes = [wintypes.HWND]
            user32.OpenClipboard.restype = wintypes.BOOL
            user32.EmptyClipboard.argtypes = []
            user32.EmptyClipboard.restype = wintypes.BOOL
            user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
            user32.SetClipboardData.restype = wintypes.HANDLE
            user32.CloseClipboard.argtypes = []
            user32.CloseClipboard.restype = wintypes.BOOL

            data = text.encode("utf-16-le") + b"\x00\x00"
            h = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
            if not h:
                return {"ok": False, "error": "GlobalAlloc 失败"}
            ptr = kernel32.GlobalLock(h)
            if not ptr:
                kernel32.GlobalFree(h)
                return {"ok": False, "error": "GlobalLock 失败"}
            ctypes.memmove(ptr, data, len(data))
            kernel32.GlobalUnlock(h)

            if not user32.OpenClipboard(None):
                kernel32.GlobalFree(h)
                return {"ok": False, "error": "无法打开剪贴板（可能被其他程序占用）"}
            user32.EmptyClipboard()
            ret = user32.SetClipboardData(CF_UNICODETEXT, h)
            user32.CloseClipboard()
            if not ret:
                kernel32.GlobalFree(h)
                return {"ok": False, "error": "SetClipboardData 失败"}
            # 成功后内存归系统所有，不要再 GlobalFree(h)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}
