"""Check SMTP authentication without sending a message or logging secrets."""
import os
import smtplib
import ssl


def diagnosis(error):
    if isinstance(error, smtplib.SMTPAuthenticationError):
        return 'SMTP 인증 실패 · 로그인 아이디와 앱 비밀번호, 외부 메일 사용 설정을 확인하세요.'
    if isinstance(error, ssl.SSLError):
        return 'SMTP SSL 연결 실패 · 서버 주소, SSL 포트와 인증서를 확인하세요.'
    if isinstance(error, smtplib.SMTPException):
        return '메일 서버가 요청을 거부했습니다. 발신 주소와 계정 상태를 확인하세요.'
    if isinstance(error, ValueError):
        return 'SMTP 포트 또는 로그인 정보 형식을 확인하세요.'
    return 'SMTP 연결 실패 · 네트워크와 서버 주소, 포트를 확인하세요.'


if __name__ == '__main__':
    env = os.environ
    try:
        with smtplib.SMTP_SSL(env['SMTP_HOST'], int(env['SMTP_PORT']),
                              context=ssl.create_default_context(), timeout=10) as smtp:
            smtp.login(env['SMTP_USER'], env['SMTP_PASSWORD'])
    except (OSError, ValueError, OverflowError) as error:
        raise SystemExit(diagnosis(error)) from None
    print('SMTP 인증 성공 · 메일을 발송하지 않았습니다.')
