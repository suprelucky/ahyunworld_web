# Render Free + Supabase PostgreSQL

기존 Render 서비스를 사용합니다. 새 Blueprint를 중복 생성하지 마세요. GitHub Pages는 정적 미리보기입니다.

- 빌드 명령은 `python -m pip install -r requirements.txt`, 시작 명령은 `python -B private/backend/app.py`, 상태 확인 경로는 `/healthz`입니다.
- 전용 스키마 `ahyun` 및 로그인 역할 `ahyun_app`이 필요합니다. 로컬 운영용 SQL은 빈 프로젝트에서만 한 번 실행합니다. 이 역할의 비밀번호는 SQL 기록에 남기지 마세요.
- Render의 비공개 환경변수에 `AHYUN_DATABASE_URL`을 PostgreSQL 세션 풀러 URI로 설정합니다. 호스트는 프로젝트 Connect 메뉴에서 확인하고 사용자 이름은 `ahyun_app.프로젝트ID`, 포트는 5432를 사용합니다. 관리자 DB 계정은 사용하지 않습니다.
- `AHYUN_PROFILE_KEY`는 별도 생성한 Fernet 키입니다. 안전한 보관소에 백업하고 재배포 때 기존 키를 유지하세요. 키가 바뀌면 기존 회원 정보를 복호화할 수 없습니다.
- `AHYUN_ADMIN_ID`는 영문 소문자와 숫자를 포함한 8자 이상입니다. `PRIVACY_CONTACT`는 웹에 공개할 담당자명과 이메일입니다.
- 기본 Render 주소는 자동 인식합니다. 사용자 도메인을 등록하고 인증서 발급을 확인한 뒤 `AHYUN_HOST`를 대표 호스트명으로 설정합니다. www는 대표 호스트로 리디렉션합니다.
- 최초 운영자는 본인이 신청한 계정임을 확인하고 Supabase SQL Editor에서 해당 계정만 승인합니다. 관리자 역할은 애플리케이션에서 변경할 수 없습니다. 이후 회원은 관리자가 가입을 승인해야 로그인됩니다.
- Render Free에서는 SMTP 메일 발송을 사용할 수 없습니다. 비밀번호 복구 메일을 활성화하기 전 HTTPS 메일 연동이 필요합니다. 기존 로컬 회원 데이터 및 회원 전용 미디어는 이 배포에 포함되지 않습니다.
