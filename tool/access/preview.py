"""Serve only the encrypted static export on a loopback origin."""

from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlsplit

def preview(root,port=0):
    folder=Path(root).resolve()/'build/protected'
    if not (folder/'_access/site.json').is_file():
        raise ValueError('请先设置访问密码并生成 build/protected。')
    class Reader(SimpleHTTPRequestHandler):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,directory=str(folder),**kwargs)

        def log_message(self,*args):
            pass

        def end_headers(self):
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            super().end_headers()

        def list_directory(self,path):
            self.send_error(404)

        def send_head(self):
            if self.headers.get('Host') not in {f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}:
                return self.send_error(403)
            key=unquote(urlsplit(self.path).path).strip('/')
            if '\\' in key or ':' in key or '..' in key.split('/'):
                return self.send_error(404)
            target=(folder/key).resolve()
            if not target.is_relative_to(folder) or not (target.is_dir() or key.endswith('.html')
                or key=='reader-worker.js' or key.startswith('_access/')):
                return self.send_error(404)
            return super().send_head()
    return ThreadingHTTPServer(('127.0.0.1',port), Reader)
