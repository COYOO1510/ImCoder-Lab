"""Export a Sphinx HTML build as a password-encrypted, static site."""
import base64
import hashlib
import html
import json
import os
import secrets
import shutil
import sys
import tempfile
from getpass import getpass
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HERE = Path(__file__).resolve().parent
ITERATIONS = 600_000

def validate(password):
    if not password or len(password.strip()) < 12:
        raise ValueError('请设置至少 12 个字符的独立访问密码，建议使用随机长密码。')
    if len(password.encode('utf8'))>1024:
        raise ValueError('密码过长，请控制在 1024 字节内。')

def export(root, password):
    validate(password)
    build = Path(root).resolve()/'build'
    origin = build/'html'
    target = build/'protected'
    if not (origin/'index.html').is_file():
        raise ValueError('请先成功编译文档首页。')
    if build.resolve().parent!=Path(root).resolve() or origin.resolve()!=origin or target.resolve()!=target:
        raise ValueError('编译目录不允许使用外部链接。')
    if target.exists() and not (target/'_access'/'site.json').is_file():
        raise ValueError('build/protected 已有其他文件，请移走后重试。')
    # Use a fresh salt on every export.
    salt = secrets.token_bytes(16)
    key = hashlib.pbkdf2_hmac('sha256',password.encode(),salt,ITERATIONS)
    cipher = AESGCM(key)
    layout = (HERE/'gate.html').read_text('utf8')
    with tempfile.TemporaryDirectory(dir=build) as temp:
        folder = Path(temp)/'site'
        assets = folder/'_access'
        assets.mkdir(parents=True)
        config = dict(salt=base64.b64encode(salt).decode(),rounds=ITERATIONS)
        (assets/'site.json').write_text(json.dumps(config),encoding='ascii')
        for name in ('gate.js','gate.css','core.js'):
            shutil.copyfile(HERE/name,assets/name)
        shutil.copyfile(HERE/'worker.js',folder/'reader-worker.js')
        (folder/'.nojekyll').touch()
        count=0
        for path in origin.rglob('*'):
            if not path.is_file():
                continue
            if not path.resolve().is_relative_to(origin):
                raise ValueError('工程输出中包含外部文件链接')
            name=path.relative_to(origin).as_posix()
            if name.startswith('_access/') or name=='reader-worker.js':
                raise ValueError('文件名与加密入口重复：'+name)
            nonce=secrets.token_bytes(12)
            associated=name.encode('utf8')
            data=path.read_bytes()
            # The bundled Sphinx Chinese search uses the English stemmer for Latin terms.
            # Some versions export that class under a name they never define.
            if (name=='_static/language_data.js' and b'var EnglishStemmer=' in data
                    and b'var ChineseStemmer' not in data):
                data=data.replace(b'window.Stemmer = ChineseStemmer;',b'window.Stemmer = EnglishStemmer;')
            sealed=nonce+cipher.encrypt(nonce,data,associated)
            resource=hashlib.sha256(associated).hexdigest()+'.bin'
            (assets/resource).write_bytes(sealed)
            if name.endswith('.html'):
                page=folder/name
                page.parent.mkdir(parents=True,exist_ok=True)
                prefix='../'*name.count('/')
                page.write_text(layout.replace('%%ROOT%%',prefix).replace('%%PAGE%%',html.escape(name)),encoding='utf8')
            count+=1
        if target.exists():
            backup = Path(temp)/'previous'
            target.rename(backup)
            try:
                folder.rename(target)
            except OSError:
                backup.rename(target)
                raise
        else:
            folder.rename(target)
    return count

if __name__=='__main__':
    root=HERE.parents[1]
    if '--prompt' in sys.argv:
        password=getpass('Site password (12+ characters): ')
        if password!=getpass('Confirm password: '):
            sys.exit('Password confirmation did not match.')
    else:
        password=os.environ.get('READDOCS_PASSWORD','')
    try:
        print('Protected files:',export(root,password))
    except ValueError as error:
        sys.exit(str(error))
