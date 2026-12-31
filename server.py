"""在本机预览公开的 Sphinx 文档。"""
import sys
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class PreviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main():
    root = Path(__file__).resolve().parent / "build" / "html"
    if not (root / "index.html").is_file():
        raise SystemExit("请先运行 make.bat html 生成文档。")
    url = "http://127.0.0.1:8000/"
    with ThreadingHTTPServer(("127.0.0.1", 8000), PreviewHandler) as server:
        print(f"本机预览 {url} · 按 Ctrl+C 停止")
        if "--open" in sys.argv:
            webbrowser.open(url)
        server.serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
