"""Server-side access for the local member center, separate from legacy IDs."""
import os
import hmac
import re
import secrets
import time
import accounts, consent

ADMIN_ID = os.environ['AHYUN_ADMIN_ID']
if not re.fullmatch(r'(?=.*[a-z])(?=.*[0-9])[a-z0-9]{8,}',ADMIN_ID):
    raise SystemExit('관리자 아이디 형식을 확인하세요.')


def can_manage(uid, role):
    return uid == ADMIN_ID and role == 1


def current(db, token):
    return db.execute("""SELECT c.id FROM center_sessions s JOIN center_users c USING(id)
        WHERE s.token=? AND s.expiry>? AND c.state='active'""",
        (accounts.digest(token),time.time())).fetchone()


def revoke(db, token):
    db.execute('DELETE FROM center_sessions WHERE token=? OR expiry<=?',
               (accounts.digest(token),time.time()))


def is_admin(db,token):
    return db.execute("""SELECT 1 FROM center_sessions s JOIN center_users c USING(id)
        WHERE s.token=? AND s.expiry>? AND c.state='active' AND c.id=? AND c.admin=1""",
        (accounts.digest(token),time.time(),ADMIN_ID)).fetchone() is not None


def directory(db, token, personal=False):
    actor = current(db, token)
    if not personal and not is_admin(db,token):
        raise PermissionError('관리자 로그인이 필요합니다.')
    if not actor:
        raise PermissionError('다시 로그인하세요.')
    rows = db.execute("""SELECT id,email,state,admin,name,held,withdraw,revision,age_group,receipt,accepted,version
        FROM center_users JOIN center_profiles USING(id) LEFT JOIN privacy_consent USING(id)
        WHERE ? OR id=? ORDER BY (state='pending') DESC, withdraw DESC, id""",(not personal,actor[0]))
    return {'me':actor[0], 'users':[
        dict(id=uid,admin=can_manage(uid,role),pending=state=='pending',blocked=state=='blocked',
             held=bool(held),withdraw=bool(withdraw),revision=revision,
             ageGroup=group,receipt=receipt,accepted=accepted,policy=policy,
             profile=dict(fullName=accounts.reveal(name) or '',email=accounts.reveal(email)))
        for uid,email,state,role,name,held,withdraw,revision,group,receipt,accepted,policy in rows]}


def review(db,token,uid,data):
    if not is_admin(db,token):
        raise PermissionError('관리자 로그인이 필요합니다.')
    row = db.execute("""SELECT state,withdraw FROM center_users JOIN center_profiles USING(id)
        WHERE id=? AND admin=0 AND revision=?""",(uid,data['revision'])).fetchone()
    if not row:
        raise ValueError('변경된 신청입니다. 명부를 새로고침하세요.')
    state,withdraw = row
    decision = data['decision']
    if decision=='삭제 요청 이행' and data.get('identityChecked') is True:
        consent.erase(db,uid)
        return {}
    request = '가입' if state=='pending' else '탈퇴' if withdraw else ''
    allowed = [request+' '+v for v in ('승인','대기','거부')] if request else [
        '정지 해제' if state=='blocked' else '이용 정지']
    if decision not in allowed:
        raise ValueError('현재 상태에서 처리할 수 없습니다.')
    if decision in ('가입 거부','탈퇴 승인'):
        consent.erase(db,uid)
    else:
        if decision in ('가입 승인','정지 해제','이용 정지'):
            state = 'blocked' if decision=='이용 정지' else 'active'
            db.execute('UPDATE center_users SET state=? WHERE id=?',(state,uid))
        db.execute('UPDATE center_profiles SET held=?,withdraw=?,revision=? WHERE id=?',
                   (int(decision.endswith(' 대기')),int(withdraw and decision!='탈퇴 거부'),secrets.token_hex(16),uid))
    if decision in ('가입 거부','탈퇴 승인','이용 정지'):
        db.execute('DELETE FROM center_sessions WHERE id=?',(uid,))
    return {}


def handle(db, token, data):
    action = data['action']
    if action=='guardianCheck':
        if data.get('ageGroup')!='under14':
            raise ValueError('연령 구분을 확인하세요.')
        consent.validate(db,data)
        return {'verified':True}
    if action=='guardianInvite':
        db.execute('BEGIN IMMEDIATE')
        if not is_admin(db,token):
            raise PermissionError()
        return consent.issue(db,data)
    if action in ('directory','profile','moderate'):
        db.execute('BEGIN IMMEDIATE' if action=='moderate' else 'BEGIN')
        if action=='moderate':
            return review(db,token,data.get('id'),data)
        return directory(db,token,personal=action=='profile')
    uid = data['id']
    if not isinstance(uid,str) or not re.fullmatch(r'(?=.*[a-z])(?=.*[0-9])[a-z0-9]{8,}',uid):
        raise ValueError('아이디를 확인하세요.')
    db.execute('BEGIN IMMEDIATE')
    if action in ('availability','enroll'):
        consent.validate(db,data)
    row = db.execute('SELECT password,email_key,state,admin FROM center_users WHERE id=?',(uid,)).fetchone()
    if action=='availability':
        return {'available':row is None}
    pw = data['password']
    if action=='withdraw':
        if current(db,token)!=(uid,) or not row or row[3] or data.get('confirm') is not True:
            raise ValueError('본인 계정과 탈퇴 동의를 확인하세요.')
    if action in ('signin','withdraw'):
        now=int(time.time())
        db.execute('DELETE FROM center_failures WHERE stamp<=?',(now-300,))
        if db.execute('SELECT count(*) FROM center_failures WHERE id=?',(accounts.email_id('login:'+uid),)).fetchone()[0]>=5:
            return {'error':'로그인 시도가 많습니다. 5분 뒤 다시 시도하세요.'}
        if not isinstance(pw,str) or len(pw)>128:
            raise ValueError('비밀번호를 확인하세요.')
        expected=row[0] if row else ''
        calculated=accounts.password(pw,expected.split(':')[0] or None)
        if not hmac.compare_digest(expected,calculated) or row[2]!='active':
            if not hmac.compare_digest(expected,calculated):
                db.execute('INSERT INTO center_failures VALUES(?,?)',(accounts.email_id('login:'+uid),now))
            elif row[2]=='pending':
                return {'error':'가입 승인 대기 중입니다. 관리자 승인 후 로그인하세요.'}
            return {'error':'아이디, 비밀번호 또는 계정 상태를 확인하세요.'}
        db.execute('DELETE FROM center_failures WHERE id=?',(accounts.email_id('login:'+uid),))
        if action=='withdraw':
            consent.erase(db,uid)
            return {'session':'','deleted':True}
        revoke(db,token)
        new = secrets.token_urlsafe(32)
        db.execute('INSERT INTO center_sessions VALUES(?,?,?)',(accounts.digest(new),uid,now+1800))
        return {'session':new,'centerAdmin':can_manage(uid,row[3])}
    if not isinstance(pw,str) or not re.fullmatch(r'(?=.*[A-Za-z])(?=.*[0-9])(?=.*[^A-Za-z0-9])[!-~]{9,24}',pw):
        raise ValueError('비밀번호 규칙을 확인하세요.')
    if action=='enroll':
        if row:
            raise ValueError('서버에 이미 등록된 아이디입니다.')
        email=data['email'].strip().casefold()
        if len(email)>254 or not re.fullmatch(r"[a-z0-9._%+'-]+@[a-z0-9.-]+[.][a-z]{2,}",email):
            raise ValueError('이메일 주소를 확인하세요.')
        if db.execute('SELECT 1 FROM center_users WHERE email_key=?',(accounts.email_id(email),)).fetchone():
            raise ValueError('이미 등록된 이메일입니다.')
        name = data['fullName'].strip()
        if not 1<=len(name)<=60:
            raise ValueError('가입 정보를 확인하세요.')
        db.execute('INSERT INTO center_users VALUES(?,?,?,?,?,?)',
                   (uid,accounts.password(pw),accounts.seal(email),'pending',0,accounts.email_id(email)))
        db.execute('INSERT INTO center_profiles(id,name,revision) VALUES(?,?,?)',
                   (uid,accounts.seal(name),secrets.token_hex(16)))
        receipt,verified=consent.validate(db,data,consume=True)
        db.execute('INSERT INTO privacy_consent VALUES(?,?,?,?,?,?)',
                   (uid,consent.VERSION,int(time.time()),data['ageGroup'],receipt,verified))
        return {'pending':True}
    if not row:
        raise ValueError('서버에 등록되지 않은 계정입니다.')
    def matches(value):
        return hmac.compare_digest(row[0],accounts.password(value,row[0].split(':')[0]))
    if action=='reset':
        proof = accounts.digest(data['proof'])
        if not db.execute('DELETE FROM center_proofs WHERE proof=? AND email=? AND expiry>?',
                          (proof,row[1],time.time())).rowcount:
            raise ValueError('이메일 인증을 다시 진행하세요.')
    elif action!='update' or current(db,token)!=(uid,) or not matches(data['current']):
        if current(db,token)==(uid,):
            return {'error':'현재 비밀번호를 확인하세요.'}
        raise ValueError('다시 로그인하세요.')
    if matches(pw):
        raise ValueError('기존과 다른 비밀번호를 사용하세요.')
    db.execute('DELETE FROM center_failures WHERE id=?',(accounts.email_id('login:'+uid),))
    db.execute('DELETE FROM center_proofs WHERE email=?',(row[1],))
    db.execute('UPDATE center_users SET password=? WHERE id=?',(accounts.password(pw),uid))
    db.execute('DELETE FROM center_sessions WHERE id=?',(uid,))
    return {}
