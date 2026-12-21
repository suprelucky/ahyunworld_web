"""Local operator commands and account storage."""
from cryptography.fernet import Fernet
from functools import lru_cache
import hashlib, hmac, os, re, secrets, sqlite3, sys, time
from pathlib import Path
from unicodedata import normalize

DB = Path(os.getenv('AHYUN_DB', Path(__file__).resolve().parents[1] / 'data' / '.auth' / '.accounts.sqlite3'))

KEY_DIR = Path(os.environ.get('AHYUN_KEY_DIR') or
               Path.home() / 'Library' / 'Application Support' / 'Ahyun' / 'Keys')

def private_bytes(path):
    info = path.lstat()
    if path.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise PermissionError('키 파일의 소유자와 접근 권한을 확인하세요.')
    return path.read_bytes()

def provision(path):
    marker = path.with_name('.key-id')
    if marker.exists():
        return
    legacy = path.with_name('.profile.key')
    if not legacy.exists() and path.exists() and path.stat().st_size:
        raise RuntimeError('기존 DB의 키가 없습니다. 키와 식별자를 복원하세요.')
    key = private_bytes(legacy) if legacy.exists() else Fernet.generate_key()
    Fernet(key)
    KEY_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    if (KEY_DIR.is_symlink() or KEY_DIR.stat().st_mode & 0o077 or
        KEY_DIR.stat().st_uid != os.getuid() or path.parent.resolve() in KEY_DIR.resolve().parents
        or KEY_DIR.resolve() == path.parent.resolve()):
        raise PermissionError('DB와 분리된 사용자 전용 키 폴더가 필요합니다.')
    identifier = secrets.token_hex(16)
    for destination, value in ((KEY_DIR / identifier,key),(marker,identifier.encode())):
        with os.fdopen(os.open(destination,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as out:
            out.write(value)
            out.flush()
            os.fsync(out.fileno())
        if private_bytes(destination) != value:
            raise RuntimeError('키 저장 검증 실패')

@lru_cache
def profile_key(path):
    if os.getenv('AHYUN_DATABASE_URL'):
        key = os.environ['AHYUN_PROFILE_KEY'].encode('ascii')
        Fernet(key)
        return key
    identifier = private_bytes(path.with_name('.key-id')).decode()
    if not re.fullmatch('[a-f0-9]{32}',identifier):
        raise RuntimeError('키 식별자 오류')
    return private_bytes(KEY_DIR / identifier)

@lru_cache
def cipher(path):
    return Fernet(profile_key(path))

def seal(value):
    return cipher(DB).encrypt(value.encode()).decode() if value else value

def reveal(value):
    return cipher(DB).decrypt(value.encode()).decode() if value else value

def email_id(value):
    return hmac.new(profile_key(DB), value.encode(), 'sha256').hexdigest()

def connect():
    if os.getenv('AHYUN_DATABASE_URL'):
        from postgres_store import Store
        cipher(DB)
        return Store()
    DB.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    DB.touch(mode=0o600, exist_ok=True)
    db = sqlite3.connect(DB, timeout=10)
    db.execute('PRAGMA secure_delete=ON')
    if db.execute('PRAGMA user_version').fetchone()[0] < 3:
        with db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute('PRAGMA user_version').fetchone()[0] < 3:
                provision(DB)
                cipher(DB)
                migrate(db)
                db.execute('PRAGMA user_version=3')
        db.execute('VACUUM')
    cipher(DB)
    if db.execute('PRAGMA user_version').fetchone()[0] < 4:
        import consent
        with db:
            db.execute('BEGIN IMMEDIATE')
            consent.migrate(db)
            db.execute('PRAGMA user_version=4')
    return db

def migrate(db):
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for table in ('reviews','verification','delivery','center_outbox','center_proofs',
                  'center_failures','admin_failures','member_profiles','auth'):
        db.execute(f'DROP TABLE IF EXISTS {table}')
    if 'users' in tables:
        db.execute('ALTER TABLE users RENAME TO old_users')
    if 'center_profiles' in tables:
        db.execute('ALTER TABLE center_profiles RENAME TO old_profiles')
    schema = """
    CREATE TABLE users(id TEXT PRIMARY KEY,password TEXT,approved INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS social_accounts(
      provider TEXT, subject TEXT, id TEXT, PRIMARY KEY(provider,subject), UNIQUE(provider,id));
    CREATE TABLE IF NOT EXISTS admin_sessions(token TEXT PRIMARY KEY, expiry INTEGER);
    CREATE TABLE admin_failures(stamp INTEGER);
    CREATE TABLE IF NOT EXISTS member_reset(id TEXT PRIMARY KEY, proof TEXT, expiry INTEGER);
    CREATE TABLE IF NOT EXISTS center_users(id TEXT PRIMARY KEY,password TEXT,email TEXT,state TEXT,admin INTEGER);
    CREATE TABLE center_profiles(id TEXT PRIMARY KEY,name TEXT,held INTEGER DEFAULT 0,
        withdraw INTEGER DEFAULT 0,revision TEXT NOT NULL);
    CREATE TABLE center_failures(id TEXT, stamp INTEGER);
    CREATE TABLE IF NOT EXISTS center_sessions(token TEXT PRIMARY KEY,id TEXT,expiry INTEGER);
    CREATE TABLE center_proofs(proof TEXT PRIMARY KEY,email TEXT,expiry INTEGER);
    CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, id TEXT, expiry INTEGER);
    """
    for statement in schema.split(';'):
        if statement.strip():
            db.execute(statement)
    if 'users' in tables:
        db.execute('INSERT INTO users SELECT id,password,approved FROM old_users')
        db.execute('DROP TABLE old_users')
    if 'center_profiles' in tables:
        for uid,name,held,withdraw,rev in db.execute('SELECT id,name,held,withdraw,revision FROM old_profiles'):
            db.execute('INSERT INTO center_profiles VALUES(?,?,?,?,?)',(uid,seal(name),held,withdraw,rev))
        db.execute('DROP TABLE old_profiles')
    db.execute('ALTER TABLE center_users ADD COLUMN email_key TEXT')
    for uid,email in db.execute('SELECT id,email FROM center_users').fetchall():
        db.execute('UPDATE center_users SET email=?,email_key=? WHERE id=?',(seal(email),email_id(email),uid))
    db.execute('CREATE UNIQUE INDEX center_email ON center_users(email_key)')
    db.execute('INSERT OR IGNORE INTO center_profiles(id,revision) SELECT id,lower(hex(randomblob(16))) FROM center_users')

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def password(value, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ':' + hashlib.pbkdf2_hmac('sha256',value.encode(),salt.encode(),600000).hex()

def active(db, token):
    return db.execute('SELECT 1 FROM sessions JOIN users USING(id) WHERE approved=1 AND token=? AND sessions.expiry>?',
                      (digest(token),time.time())).fetchone() is not None

def new_session(db,uid):
    key = secrets.token_urlsafe(32)
    db.execute('INSERT INTO sessions VALUES(?,?,?)',(digest(key),uid,int(time.time())+3600))
    return key

def action(db, route, data, token):
    uid, pw = normalize('NFC',data.get('id','')), data.get('password','')
    now = int(time.time())
    db.execute('DELETE FROM sessions WHERE expiry<=?',(now,))
    if route == 'logout':
        db.execute('DELETE FROM sessions WHERE token=?',(digest(token),))
        return {'session':''}
    if route == 'login':
        bucket = email_id('legacy:'+uid)
        db.execute('DELETE FROM center_failures WHERE stamp<=?',(now-300,))
        if db.execute('SELECT count(*) FROM center_failures WHERE id=?',(bucket,)).fetchone()[0]>=5:
            return {'message':'로그인 시도가 많습니다. 5분 뒤 다시 시도하세요.'}
        row = db.execute('SELECT password,approved FROM users WHERE id=?',(uid,)).fetchone()
        check = password(pw,row[0].split(':')[0] if row and row[0] else None)
        if not row or not row[0] or not hmac.compare_digest(row[0],check):
            db.execute('INSERT INTO center_failures VALUES(?,?)',(bucket,now))
            return {'message':'아이디와 비밀번호를 확인하세요.'}
        db.execute('DELETE FROM center_failures WHERE id=?',(bucket,))
        if not row[1]:
            raise ValueError('소유자 승인이 필요합니다. 사이트 소유자에게 문의하세요.')
        return {'session':new_session(db,uid)}
    raise ValueError('잘못된 요청입니다.')
