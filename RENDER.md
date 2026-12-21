# Render 회원 서버

GitHub Pages는 정적 미리보기입니다. 가입, 승인, 로그인은 Render의 HTTPS 주소에서 같은 출처로 처리합니다.
이 저장소에는 기존 회원 데이터와 회원 전용 미디어가 없습니다. 새 DB에서 시작합니다.

1. Render Blueprint로 render.yaml을 적용하기 전 Starter 및 1GB 디스크 요금을 확인합니다. 서버는 단일 인스턴스입니다. 자동 배포는 꺼져 있습니다.
2. Render 환경 변수에 AHYUN_ADMIN_ID(영문 소문자와 숫자를 포함한 8자 이상), PRIVACY_CONTACT(공개 담당자명 및 이메일), SMTP_HOST, SMTP_FROM, SMTP_USER, SMTP_PASSWORD를 설정합니다. 메일은 SSL 465를 사용합니다. 비밀값을 Git에 저장하지 않습니다.
3. Render 기본 도메인을 사용할 때 AHYUN_HOST는 비워 둡니다. 사용자 지정 도메인을 연결했다면 AHYUN_HOST에 해당 호스트명만 지정하고 그 주소로 이용합니다.
4. /healthz 응답이 204인지 확인하고 홈페이지에서 관리자 본인이 지정한 아이디로 가입합니다. Render Shell에서 `python private/backend/member_admin.py bootstrap`을 실행해 직접 신청한 아이디, 이메일, 비밀번호를 확인합니다. 기존 관리자가 있으면 중단합니다.
5. 관리자 로그인 후 회원관리에서 가입 신청을 승인합니다. 일반 회원은 승인 후 로그인할 수 있습니다. 재배포 전에 DB 및 별도 키 폴더가 있는 /var/data 전체를 안전하게 백업합니다. 디스크를 삭제하면 회원 자료와 복호화 키가 사라집니다.
