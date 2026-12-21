"""Local administrator bootstrap and legacy member recovery."""
import getpass
import hmac
import os
import secrets
import time

import accounts
from center_access import ADMIN_ID


def members(db):
    rows = db.execute('SELECT id,approved FROM users WHERE lower(id)<>? ORDER BY id DESC',(ADMIN_ID,))
    return {'members':[dict(id=uid,approved=ok) for uid,ok in rows]}


def issue_reset(db, uid):
    if uid.lower()==ADMIN_ID or not db.execute('SELECT 1 FROM users WHERE id=?',(uid,)).fetchone():
        raise ValueError('회원 정보를 확인하세요.')
    code = secrets.token_urlsafe(18)
    db.execute('INSERT INTO member_reset VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET proof=excluded.proof,expiry=excluded.expiry',
               (uid,accounts.digest(code),int(time.time())+600))
    return {'code':code}


def reset(db, data):
    uid, pw = data['id'], data['password']
    if not 12 <= len(pw) <= 128 or not pw.strip():
        raise ValueError('비밀번호는 12~128자로 입력하세요.')
    if uid.lower()==ADMIN_ID or not db.execute(
            'DELETE FROM member_reset WHERE id=? AND proof=? AND expiry>?',
            (uid,accounts.digest(data['code']),time.time())).rowcount:
        raise ValueError('아이디와 재설정 코드 또는 유효 시간을 확인하세요.')
    db.execute('UPDATE users SET password=? WHERE id=?',(accounts.password(pw),uid))
    db.execute('DELETE FROM sessions WHERE id=?',(uid,))
    return {'message':'비밀번호를 변경했습니다. 새 비밀번호로 로그인하세요.'}


def bootstrap():
    if os.getenv('AHYUN_DATABASE_URL'):
        raise SystemExit('Supabase 관리자 승인은 SQL Editor에서 직접 처리하세요.')
    # Only a local operator may approve the first administrator.
    uid = input('관리자 승격 대상 아이디 > ').strip()
    if uid != ADMIN_ID:
        raise SystemExit('관리자 지정 대상이 아닙니다.')
    with accounts.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if db.execute('SELECT 1 FROM center_users WHERE admin=1').fetchone():
            raise SystemExit('이미 관리자가 있습니다.')
        row = db.execute("SELECT email,password FROM center_users WHERE id=? AND state='pending'",(uid,)).fetchone()
        if not row or getpass.getpass('가입 이메일 확인 > ').strip().casefold()!=accounts.reveal(row[0]):
            raise SystemExit('가입 정보를 확인하세요.')
        if os.getenv('RENDER') == 'true':
            supplied = getpass.getpass('신청 시 입력한 관리자 비밀번호 확인 > ')
            if not hmac.compare_digest(row[1], accounts.password(supplied,row[1].split(':')[0])):
                raise SystemExit('가입 정보를 확인하세요.')
        db.execute("UPDATE center_users SET admin=1,state='active' WHERE id=?",(uid,))
        db.execute('DELETE FROM center_sessions WHERE id=?',(uid,))

if __name__ == '__main__':
    import sys
    if sys.argv[1:]==['bootstrap']:
        bootstrap()
    else:
        raise SystemExit('python3 member_admin.py bootstrap')
