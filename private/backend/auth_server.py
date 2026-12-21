"""Local member center with email recovery."""
import json
import accounts, center_access
from contextlib import closing
import os
import re
import secrets
import smtplib
from mail_check import diagnosis
import ssl
import time
from threading import Lock
from email.message import EmailMessage

LOCK = Lock()
SESSION = secrets.token_urlsafe(32)
codes = {}
sent = {}


def mail_ready():
    return all(os.getenv(k) for k in ('SMTP_HOST','SMTP_FROM','SMTP_USER','SMTP_PASSWORD'))


def deliver(address, code, purpose):
    env = os.environ
    if not mail_ready():
        return False
    msg = EmailMessage()
    msg['From'], msg['To'] = env['SMTP_FROM'], address
    label = '비밀번호 재설정' if purpose == 'password' else 'ID 찾기'
    msg['Subject'] = f'AHYUN {label} 인증번호'
    msg.set_content(f'{label} 인증번호 {code}를 10분 이내에 회원센터에 입력하세요. 직접 요청하지 않았다면 무시하세요.')
    try:
        with smtplib.SMTP_SSL(env['SMTP_HOST'], int(env.get('SMTP_PORT','465')),
                              context=ssl.create_default_context(), timeout=10) as smtp:
            smtp.login(env['SMTP_USER'], env['SMTP_PASSWORD'])
            smtp.send_message(msg)
    except (OSError, ValueError, OverflowError) as error:
        print(diagnosis(error), flush=True)
        return False
    return True


def expire_codes():
    now=time.monotonic()
    for key,entry in list(codes.items()):
        if entry[1]<=now or entry[2]<=0:
            del codes[key]
    for key,last in list(sent.items()):
        if now-last>=60:
            del sent[key]

def recover(data):
    expire_codes()
    purpose = data.get('purpose')
    if purpose not in ('id', 'password'):
        raise ValueError()
    email = data['email']
    if not isinstance(email,str) or len(email)>254 or email.count('@')!=1 or any(
            ch.isspace() or ch in ',;<>:"()\\' for ch in email):
        raise ValueError()
    if data['action']=='send' and not mail_ready():
        return {'error':'인증 메일이 설정되지 않았습니다. 운영자에게 문의해 주세요.'}
    email = email.casefold()
    now = time.monotonic()
    with closing(accounts.connect()) as db:
        key = accounts.email_id(email.casefold())
        known = db.execute('SELECT password FROM center_users WHERE email_key=?',(key,)).fetchone()
    if data['action']=='send':
        if now-sent.get(key,-60)<60:
            return {'error':'1분 후 다시 요청하세요.'}
        if not known:
            sent[key]=now
            return {'ok':True}
        sent[key] = now
        code = f'{secrets.randbelow(100000000):08d}'
        if not deliver(email,code,purpose):
            return {'ok': True}  # Keep unknown and undeliverable addresses indistinguishable.
        digest = accounts.digest(code)
        codes[key] = [digest,now+600,5,accounts.digest(known[0]),purpose]
        return {'ok':True}
    entry = codes.get(key)
    if entry and entry[4] == purpose and known and entry[3]==accounts.digest(known[0]) and entry[1]>now and entry[2]>0:
        entry[2]-=1
        code = data.get('code')
        valid = (isinstance(code, str) and re.fullmatch('[0-9]{8}',code)
                 and secrets.compare_digest(entry[0], accounts.digest(code)))
        if valid and time.monotonic() < entry[1]:
            del codes[key]
            return {'ok':True,'accountVersion':entry[3]}
    return {'error':'인증번호가 틀렸거나 만료됐습니다. 5회 실패하면 다시 요청하세요.'}


def render(path):
    html = path.read_text(encoding='utf-8-sig')
    return html.replace('<!--session-->',f'<meta name="session" content="{SESSION}">').encode()


def handle(request,token):
    if request.headers.get('X-Session') != SESSION:
        return request.send_error(403)
    try:
        size = int(request.headers.get('Content-Length','0'))
        if not 0 < size <= 8192 or request.headers.get_content_type()!='application/json':
            return request.send_error(400)
        data = json.loads(request.rfile.read(size))
        if not isinstance(data,dict):
            return request.send_error(400)
        action = data['action']
        if action in ('enroll','signin','moderate','reset','update','profile','directory','availability','withdraw','guardianInvite','guardianCheck'):
            with closing(accounts.connect()) as db, db:
                result = center_access.handle(db,token,data)
        elif action in ('send','verify'):
            with LOCK:
                result=recover(data)
            if action=='verify' and result.get('ok'):
                with closing(accounts.connect()) as db, db:
                    email=accounts.email_id(data['email'].casefold())
                    db.execute('BEGIN IMMEDIATE')
                    version=result.pop('accountVersion')
                    result['ids']=[uid for uid,pw in db.execute('SELECT id,password FROM center_users WHERE email_key=?',(email,)) if accounts.digest(pw)==version]
                    if data.get('purpose')=='password' and result['ids']:
                        proof = secrets.token_urlsafe(32)
                        db.execute('DELETE FROM center_proofs WHERE expiry<=? OR email=?',(time.time(),email))
                        db.execute('INSERT INTO center_proofs VALUES(?,?,?)',
                            (accounts.digest(proof),email,time.time()+600))
                        result['proof']=proof
        else:
            return request.send_error(400)
    except (RecursionError, UnicodeError, json.JSONDecodeError):
        return request.send_error(400)
    except PermissionError:
        return request.auth_response(403,{'error':'관리자 로그인이 필요합니다.'})
    except (ValueError,TypeError,KeyError,AttributeError,OSError,smtplib.SMTPException) as error:
        if type(error) is ValueError and str(error) and str(error).endswith(('.', '요.')):
            return request.auth_response(200,{'error':str(error)})
        result = {'error':'처리 실패 · 메일 설정을 확인하세요.'}
    request.auth_response(200,result)
