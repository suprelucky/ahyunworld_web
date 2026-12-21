"""Consent records and single-use invitations after in-person guardian verification."""
import re
import secrets
import time
import accounts

VERSION = '2026-12-21-2'
GROUPS = ('14plus', 'under14')

def migrate(db):
    db.execute("""CREATE TABLE IF NOT EXISTS privacy_consent(
        id TEXT PRIMARY KEY, version TEXT NOT NULL, accepted INTEGER NOT NULL,
        age_group TEXT NOT NULL, receipt TEXT UNIQUE, verified INTEGER)""")
    db.execute("""CREATE TABLE IF NOT EXISTS guardian_invites(
        proof TEXT PRIMARY KEY, email_key TEXT NOT NULL, receipt TEXT UNIQUE,
        verified INTEGER NOT NULL, expiry INTEGER NOT NULL, version TEXT NOT NULL)""")

def email_key(value):
    if not isinstance(value,str) or not re.fullmatch(r"[a-z0-9._%+'-]+@[a-z0-9.-]+[.][a-z]{2,}",value.strip().casefold()) or len(value)>254:
        raise ValueError('법정대리인 이메일을 확인하세요.')
    return accounts.email_id(value.strip().casefold())

def issue(db,data):
    if data.get('verified') is not True or data.get('version')!=VERSION:
        raise ValueError('법정대리인의 신원, 관계와 서명한 동의서를 먼저 확인하세요.')
    key=email_key(data.get('email'))
    now=int(time.time())
    code=secrets.token_urlsafe(18)
    receipt=secrets.token_hex(8)
    db.execute('DELETE FROM guardian_invites WHERE expiry<=? OR email_key=?',(now,key))
    db.execute('INSERT INTO guardian_invites VALUES(?,?,?,?,?,?)',
               (accounts.digest(code),key,receipt,now,now+86400,VERSION))
    return {'code':code,'receipt':receipt}

def validate(db,data,consume=False):
    group=data.get('ageGroup')
    if group not in GROUPS or data.get('consent') is not True or data.get('version')!=VERSION:
        raise ValueError('연령 구분과 최신 개인정보 수집·이용 동의를 확인하세요.')
    if group=='14plus':
        return None,None
    code=data.get('guardianCode')
    if not isinstance(code,str) or not code:
        raise ValueError('법정대리인 확인 코드가 필요합니다.')
    proof=accounts.digest(code)
    record=db.execute("""SELECT receipt,verified FROM guardian_invites
        WHERE proof=? AND email_key=? AND expiry>? AND version=?""",
        (proof,email_key(data.get('email')),time.time(),VERSION)).fetchone()
    if not record:
        raise ValueError('법정대리인 이메일과 확인 코드 또는 유효기간을 확인하세요.')
    if consume:
        db.execute('DELETE FROM guardian_invites WHERE proof=?',(proof,))
    return record

def erase(db,uid):
    row=db.execute('SELECT email_key FROM center_users WHERE id=? AND admin=0',(uid,)).fetchone()
    if not row:
        raise ValueError('삭제 가능한 회원 계정이 아닙니다.')
    db.execute('DELETE FROM center_proofs WHERE email=?',row)
    db.execute('DELETE FROM guardian_invites WHERE email_key=?',row)
    db.execute('DELETE FROM center_failures WHERE id=?',(accounts.email_id('login:'+uid),))
    for table in ('center_sessions','privacy_consent','center_profiles','center_users'):
        db.execute('DELETE FROM '+table+' WHERE id=?',(uid,))

def cleanup(db):
    now=int(time.time())
    db.execute('BEGIN IMMEDIATE')
    db.execute('DELETE FROM guardian_invites WHERE expiry<=?',(now,))
    db.execute('DELETE FROM center_proofs WHERE expiry<=?',(now,))
    db.execute('DELETE FROM center_sessions WHERE expiry<=?',(now,))
    db.execute('DELETE FROM center_failures WHERE stamp<=?',(now-300,))
    pending=db.execute("""SELECT id FROM center_users JOIN privacy_consent USING(id)
        WHERE state='pending' AND admin=0 AND accepted<=?""",(now-30*86400,)).fetchall()
    for uid, in pending:
        erase(db,uid)
