# ToA

개인별로 흩어진 AI 에이전트(Claude Code, Codex 등)를 MCP로 연결해, 한 팀원의 AI 사용 한도가 소진되면 작업을 여유 있는 팀원의 에이전트로 인계하는 팀 협업 도구입니다.

**이동하는 것은 토큰이 아니라 작업입니다.**

> 초기 개발 단계입니다. 현재는 서버(`toa-server`)의 상태 확인과 팀원용 CLI(`toa`)의 버전 확인을 지원합니다. MCP 연동과 인계 기능은 아직 없습니다.

## 원칙

- 구독 토큰을 공유하거나 풀링하지 않습니다.
- AI 서비스의 로그인 정보, 세션 토큰, API 키를 수집하지 않습니다.
- 에이전트 결과물은 Draft PR까지만 만들고, 머지는 사람이 합니다.
- 다른 사람의 한도를 쓰는 큰 작업은 소유자 승인 후 실행합니다.

## 실행

Go 1.27 이상이 필요합니다.

### 서버 (`toa-server`)

```bash
go run ./cmd/toa-server
```

다른 터미널에서 서버 상태를 확인합니다.

```bash
curl http://127.0.0.1:8080/healthz
# {"status":"ok"}
```

서버 주소는 환경 변수 `TOA_ADDR`로 바꿉니다(기본값 `127.0.0.1:8080`).

### 팀원용 CLI (`toa`)

서버를 실행하지 않고도 로컬에서 버전을 확인할 수 있습니다.

```bash
go run ./cmd/toa version
# toa dev
```

지원하지 않는 명령을 입력하면 사용법을 표준 오류로 출력하고 0이 아닌 코드로 종료합니다.

## 개발

레포를 받은 뒤 한 번 실행해 git 훅을 켭니다.

```bash
./scripts/setup.sh
```

비밀값, 포맷, 패키지 의존성, 정적 분석, 테스트를 확인하고 `bin/toa-server`와 `bin/toa`를 빌드합니다.

```bash
./scripts/verify.sh
```

작업 전에 [팀 그라운드 규칙](CONTRIBUTING.md)을 읽어 주세요. AI 에이전트는 [AGENTS.md](AGENTS.md)에서 시작합니다.

## 구조

두 실행 파일은 하나의 Go 모듈에서 빌드합니다. 서버와 CLI는 서로의 내부 패키지에 의존할 수 없습니다. `verify.sh`는 테스트와 간접 의존성도 검사합니다.

```text
cmd/toa-server/   서버 실행 진입점
cmd/toa/          팀원용 CLI 실행 진입점
internal/server/  HTTP 라우팅과 핸들러
internal/local/   로컬 CLI 명령 처리
docs/             공개 문서
specs/            도메인별 동작 명세
scripts/          설정, 검증, 스킬 동기화
.githooks/        커밋·푸시 전 확인
.agents/skills/   Codex 스킬(원본)
.claude/skills/   Claude Code 스킬(복사본)
```

## 라이선스

[GPL-3.0](LICENSE)
