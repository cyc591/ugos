"""
UGREEN NAS 硬盘休眠排查工具 —— 启动入口
====================================
双击运行 / python main.py 均可。基于 pywebview + 系统自带 WebView2，
低内存占用，无需公网服务端。

窗口尺寸会自动记住上一次关闭时的大小（存在 %APPDATA%\\...\\window.json）。

打包 exe：见 build.bat
"""

import os
import sys
import webview

from core.api import Api, resource_path
from core.config import load_window_size, save_window_size


def build_html() -> str:
    """
    把 index.html / style.css / app.js 合并成一个完整 HTML 字符串。

    为什么不直接用 url=本地文件：
      pywebview 加载 file:// 页面时会在 127.0.0.1 起一个临时 HTTP 服务，
      打包成 exe 后资源在 _MEIPASS 临时目录，该服务常起不来 →
      WebView2 报 "127.0.0.1 拒绝连接 / ERR_CONNECTION_REFUSED"。
    改成 html= 直接注入字符串，完全不走本地服务，打包后稳定。
    """
    web_dir = os.path.join(resource_path("web"))
    with open(os.path.join(web_dir, "index.html"), "r", encoding="utf-8") as f:
        html = f.read()
    with open(os.path.join(web_dir, "style.css"), "r", encoding="utf-8") as f:
        css = f.read()
    with open(os.path.join(web_dir, "app.js"), "r", encoding="utf-8") as f:
        js = f.read()

    html = html.replace(
        '<link rel="stylesheet" href="style.css">',
        "<style>\n" + css + "\n</style>",
    )
    html = html.replace(
        '<script src="app.js"></script>',
        "<script>\n" + js + "\n</script>",
    )
    return html


def main():
    api = Api()
    w, h = load_window_size()
    window = {}

    def on_close(*args):
        # 关闭时记下当前窗口尺寸，下次启动沿用
        try:
            if window.get("w"):
                save_window_size(window["w"].width, window["w"].height)
        except Exception:
            pass

    win = webview.create_window(
        title="UGREEN NAS 硬盘休眠排查工具",
        html=build_html(),
        js_api=api,
        width=w,
        height=h,
        min_size=(940, 640),
        resizable=True,
        text_select=True,
        confirm_close=False,
    )
    window["w"] = win
    win.events.closing += on_close
    # 不开启 debug，避免额外占用；如需调试把 debug=True
    webview.start(debug=False)


if __name__ == "__main__":
    main()
