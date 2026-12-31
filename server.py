"""本机预览只提供受密码保护的静态导出目录。"""
from pathlib import Path
from tool.access.preview import preview

if __name__ == '__main__':
    try:
        with preview(Path(__file__).resolve().parent,8000) as server:
            print("站点地址 http://127.0.0.1:8000/ · 按 Ctrl+C 退出")
            server.serve_forever()
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc))
    except KeyboardInterrupt:
        pass
