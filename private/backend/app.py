"""Serve Ahyun's World locally with Python 3.8+."""
import html
import accounts
import consent
import time
import threading
import sqlite3
import auth_server
import center_access
import member_admin
import json
from contextlib import closing
from http.cookies import SimpleCookie, CookieError
import os
import shutil
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unicodedata import normalize
from urllib.parse import parse_qs, unquote, urlsplit

PROJECT = Path(__file__).resolve().parents[2]
DB_ERRORS = ()
if os.getenv('AHYUN_DATABASE_URL'):
    import psycopg
    DB_ERRORS = (psycopg.Error,)

RENDER = os.getenv('RENDER') == 'true'
ROOT = PROJECT / "public" if (PROJECT / "public").is_dir() else PROJECT
MEMBERS = PROJECT / 'private' / 'members'


def assets(folder, patterns):
    return {
        normalize("NFC", path.relative_to(folder).as_posix()): (path, mime)
        for pattern, mime in patterns.items()
        for path in folder.glob(pattern)
        if path.is_file() and not path.is_symlink()
    }


PUBLIC_FILES = assets(ROOT, {
    "privacy.html": "text/html; charset=utf-8",
    "landing.css": "text/css; charset=utf-8",
    "account.js": "text/javascript; charset=utf-8",
    "images/autumn-sky.jpg": "image/jpeg",
    "audio/join-piano.mp3": "audio/mpeg",
    "audio/autumn-piano.mp3": "audio/mpeg",
    "images/meadow.jpg": "image/jpeg",
    "images/forest.svg": "image/svg+xml",
    "images/noto/emoji_u1f42f.png": "image/png",
    "audio/동요 - 곰세마리 ....mp3": "audio/mpeg",
})
MEMBER_FILES = assets(MEMBERS, {
    "lab.js": "text/javascript; charset=utf-8",
    "images/noto/*.png": "image/png",
    "images/noto/LICENSE.txt": "text/plain",
    "images/mummu-?.png": "image/png",
    "images/thumbs/*.jpg": "image/jpeg",
    "images/*.jpg": "image/jpeg",
})


PUBLIC_HOST = (os.getenv('AHYUN_HOST') or (os.getenv('RENDER_EXTERNAL_HOSTNAME','') if RENDER else '')).strip().lower()
ALLOWED_HOSTS = {PUBLIC_HOST}
if RENDER:
    ALLOWED_HOSTS.update({'ahyunworld.com','www.ahyunworld.com'})
    if os.getenv('RENDER_EXTERNAL_HOSTNAME'):
        ALLOWED_HOSTS.add(os.environ['RENDER_EXTERNAL_HOSTNAME'].lower())
if RENDER and not PUBLIC_HOST:
    raise SystemExit('Render hostname missing')
CONTACT = os.getenv('PRIVACY_CONTACT','').strip()

def privacy_page():
    page = (ROOT / 'privacy.html').read_text(encoding='utf-8')
    if CONTACT:
        if not re.search(r'[^ @]+@[^ @]+[.][^ @]+',CONTACT):
            raise ValueError('개인정보 문의 이메일을 확인하세요.')
        page = re.sub(r'<p data-contact(?:-pending)?>.*?</p>',
                      lambda _: '<p>개인정보 문의 · '+html.escape(CONTACT)+'</p>',page,flags=re.S)
    return page.encode('utf-8')

if (RENDER or 'AHYUN_HOST' in os.environ) and not re.fullmatch(r'[a-z0-9-]+(?:[.][a-z0-9-]+)+', PUBLIC_HOST):
    raise SystemExit('AHYUN_HOST에는 도메인만 지정하세요.')

class Preview(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        ancestors = "'self'" if getattr(self,'account_panel',False) else "'none'"
        self.send_header('Content-Security-Policy',f"object-src 'none'; frame-ancestors {ancestors}; base-uri 'none'; form-action 'self'")
        super().end_headers()

    def log_message(self, *args):
        pass

    def valid_host(self):
        if PUBLIC_HOST:
            return (self.headers.get('Host') in ALLOWED_HOSTS and
                    self.headers.get('X-Forwarded-Proto') == 'https')
        return not self.headers.get('X-Forwarded-Proto') and self.headers.get('Host') in (f'{host}:{self.server.server_port}' for host in ('localhost','127.0.0.1'))

    def auth_response(self, status, result):
        session = result.pop('session', None)
        body = json.dumps(result).encode()
        self.send_response(status)
        if session is not None:
            age = (1800 if 'centerAdmin' in result else 3600) if session else 0
            secure = '; Secure' if PUBLIC_HOST else ''
            self.send_header('Set-Cookie', f'ahyun={session}; Path=/; HttpOnly; SameSite=Strict; Max-Age={age}{secure}')
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def token(self):
        try:
            cookie = SimpleCookie(self.headers.get('Cookie',''))
            return cookie['ahyun'].value if 'ahyun' in cookie else ''
        except CookieError:
            return ''

    def authorized(self):
        token = self.token()
        if not token:
            return False
        with closing(accounts.connect()) as db:
            return bool(center_access.current(db,token) or accounts.active(db,token))

    def do_POST(self):
        try:
            self.post_request()
        except DB_ERRORS:
            self.auth_response(503,{'error':'회원 저장소에 연결하지 못했습니다.'})

    def post_request(self):
        if ('Transfer-Encoding' in self.headers or
                any(len(self.headers.get_all(key, [])) > 1 for key in
                    ('Content-Length', 'Content-Type', 'Origin', 'Host', 'X-Session', 'X-Forwarded-Proto')) or
                not re.fullmatch(r'[0-9]{1,6}', self.headers.get('Content-Length', ''))):
            return self.send_error(400)
        if not self.valid_host() or self.headers.get('Origin') != ('https://' if PUBLIC_HOST else 'http://') + self.headers['Host']:
            return self.send_error(403)
        if self.path == "/auth/center":
            return auth_server.handle(self,self.token())
        fields = {
                  'login': {'id','password'}, 'logout': set(), 'me': set(),
                  'members': set(), 'issue': {'id'}, 'change': {'id','code','password'}}
        route = self.path.split('/')[-1]
        if route not in fields or self.path != '/auth/'+route:
            return self.send_error(404)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 4096 or self.headers.get_content_type() != 'application/json':
                return self.send_error(400)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict) or set(data) != fields[route] or not all(isinstance(v,str) for v in data.values()):
                return self.send_error(400)
            cookie = SimpleCookie(self.headers.get('Cookie',''))
            token = cookie['ahyun'].value if 'ahyun' in cookie else ''
            with closing(accounts.connect()) as db, db:
                if route in ('members','issue'):
                    db.execute('BEGIN IMMEDIATE' if route=='issue' else 'BEGIN')
                    if not center_access.is_admin(db,token):
                        return self.auth_response(403,{'message':'관리자 로그인이 필요합니다.'})
                    result = member_admin.members(db) if route=='members' else member_admin.issue_reset(db,data['id'])
                elif route == 'change':
                    result = member_admin.reset(db,data)
                elif route == 'me':
                    db.execute('BEGIN')
                    center = center_access.current(db, token)
                    admin = center_access.is_admin(db,token)
                    legacy = admin and bool(db.execute('SELECT 1 FROM users LIMIT 1').fetchone())
                    result = {'loggedIn': bool(center or accounts.active(db,token)), 'admin':legacy,
                              'center':center[0] if center else None, 'centerAdmin':admin}
                else:
                    result = accounts.action(db,route,data,token)
                    if 'session' in result:
                        center_access.revoke(db,token)
                        db.execute('DELETE FROM admin_sessions WHERE token=?',(accounts.digest(token),))
                        db.execute('DELETE FROM sessions WHERE token=?',(accounts.digest(token),))
                        result['loggedIn'] = route=='login'
        except (CookieError, UnicodeError, json.JSONDecodeError, RecursionError):
            return self.send_error(400)
        except ValueError as error:
            return self.auth_response(400,{'message':str(error)})
        self.auth_response(401 if route=='login' and 'session' not in result else 200,result)

    def do_GET(self):
        try:
            self.get_request()
        except DB_ERRORS:
            self.send_error(503)

    def get_request(self):
        if self.path == '/healthz':
            if DB_ERRORS:
                with closing(accounts.connect()) as db:
                    db.execute('SELECT 1 FROM center_users LIMIT 1')
            self.send_response(204)
            self.end_headers()
            return
        if not self.valid_host():
            return self.send_error(403)
        name = unquote(urlsplit(self.path).path[1:]) or "index.html"
        if name=='auth/ready':
            origin=self.headers.get('Origin','')
            if not PUBLIC_HOST and re.fullmatch(r'http://(?:localhost|127[.]0[.]0[.]1):[0-9]{1,5}',origin):
                self.send_response(204)
                self.send_header('Access-Control-Allow-Origin',origin)
                self.send_header('Access-Control-Expose-Headers','X-Ahyun-App')
            else:
                self.send_response(204)
            self.send_header('X-Ahyun-App','ahyunworld_web')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            return
        if name=='admin.html':
            with closing(accounts.connect()) as db:
                if not center_access.is_admin(db,self.token()):
                    return self.send_error(403)
            name='auth.html'
        if name=='privacy.html' and CONTACT:
            body = privacy_page()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)
            return
        if name in ('index.html','auth.html'):
            body = auth_server.render(ROOT/name)
            if name=='index.html' and self.authorized():
                member_page = MEMBERS/'members.html'
                if not member_page.is_file() or not (MEMBERS/'lab.js').is_file():
                    return self.send_error(503)
                content = member_page.read_bytes()
                body = body.replace(b'<!--members-->',content)
            self.send_response(200)
            self.send_header('X-Ahyun-App', 'ahyunworld_web')
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.account_panel = name=='auth.html' and parse_qs(urlsplit(self.path).query).get('panel')==['1']
            self.send_header('X-Frame-Options','SAMEORIGIN' if self.account_panel else 'DENY')
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)
            return
        key = normalize("NFC", name)
        entry = PUBLIC_FILES.get(key)
        if entry is None:
            entry = MEMBER_FILES.get(key)
            if entry is None:
                return self.send_error(404)
            if not self.authorized():
                return self.send_error(401)
        path, mime = entry
        cache = "no-store"
        if mime.startswith("image/"):
            cache = "public, max-age=3600" if key in PUBLIC_FILES else "private, no-cache"
        try:
            with path.open("rb") as stream:
                info = os.fstat(stream.fileno())
                etag = f'"{info.st_mtime_ns}-{info.st_size}"'
                if self.headers.get("If-None-Match") == etag:
                    self.send_response(304)
                    self.send_header("Cache-Control", cache)
                    self.send_header("ETag", etag)
                    self.end_headers()
                    return
                size = info.st_size
                start, end = 0, size-1
                partial = mime == 'audio/mpeg' and 'Range' in self.headers
                if partial:
                    match = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers['Range'])
                    if not match or not any(match.groups()):
                        return self.send_error(416)
                    left, right = match.groups()
                    start = int(left) if left else max(0,size-int(right))
                    if left and right:
                        end = min(end,int(right))
                    if start>end:
                        return self.send_error(416)
                    stream.seek(start)
                self.send_response(206 if partial else 200)
                if mime == 'audio/mpeg':
                    self.send_header('Accept-Ranges','bytes')
                if partial:
                    self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(end-start+1))
                self.send_header("Cache-Control", cache)
                self.send_header("ETag", etag)
                self.send_header("X-Frame-Options", "DENY")
                self.end_headers()
                if self.command != "HEAD":
                    if partial:
                        self.wfile.write(stream.read(end-start+1))
                    else:
                        shutil.copyfileobj(stream, self.wfile)
        except FileNotFoundError:
            self.send_error(404)
        except (BrokenPipeError, ConnectionResetError):
            pass

    do_HEAD = do_GET


def maintain():
    while True:
        try:
            with closing(accounts.connect()) as db, db:
                consent.cleanup(db)
            with auth_server.LOCK:
                auth_server.expire_codes()
        except (sqlite3.Error,OSError,*DB_ERRORS):
            print('회원 정보 정리 실패. 저장소 상태를 점검하세요.',file=sys.stderr)
        time.sleep(300)

if __name__ == "__main__":
    required = ('AHYUN_PROFILE_KEY','AHYUN_ADMIN_ID') if os.getenv('AHYUN_DATABASE_URL') else ('AHYUN_DB','AHYUN_KEY_DIR','AHYUN_ADMIN_ID')
    if RENDER and not all(os.getenv(k) for k in required):
        raise SystemExit('Render storage and administrator configuration required')
    if PUBLIC_HOST:
        if b'data-contact-pending' in privacy_page():
            raise SystemExit('공개 운영 전에 개인정보 담당자와 문의처를 설정하세요.')
        if not auth_server.mail_ready() and not os.getenv('AHYUN_DATABASE_URL'):
            raise SystemExit('공개 운영 전에 인증 메일 설정을 완료하세요.')
    with closing(accounts.connect()) as db, db:
        consent.cleanup(db)
    port = int(os.getenv("PORT", "8000"))
    bind = "0.0.0.0" if RENDER else "127.0.0.1"
    with ThreadingHTTPServer((bind, port), Preview) as server:
        threading.Thread(target=maintain,daemon=True).start()
        print(f"Ahyun's World  http://{bind}:{server.server_port}/", flush=True)
        if '--open' in sys.argv:
            import webbrowser
            webbrowser.open(f'http://{bind}:{server.server_port}/')
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
