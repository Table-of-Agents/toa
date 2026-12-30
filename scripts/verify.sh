#!/usr/bin/env bash
# 커밋과 PR 전에 실행하는 전체 검증.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> 스킬 동기화"
if ! diff -r .agents/skills .claude/skills; then
  echo "두 스킬 폴더가 다릅니다. .agents/skills를 고친 뒤 ./scripts/sync-skills.sh를 실행하세요." >&2
  echo "이름을 바꾸거나 지운 스킬은 .claude/skills에서도 직접 지워야 합니다." >&2
  exit 1
fi

echo "==> 비밀값 검사"
./scripts/check-secrets.sh

echo "==> gofmt"
unformatted=$(gofmt -l .)
if [ -n "$unformatted" ]; then
  echo "gofmt -w 가 필요한 파일:" >&2
  echo "$unformatted" >&2
  exit 1
fi

echo "==> 서버와 로컬 CLI 의존성 검사"
module=$(go list -m)
check_deps() {
  local forbidden="$module/$1"
  shift
  # 진입점과 하위 패키지의 테스트, 간접 의존성까지 확인한다.
  go list -deps -test "$@" | while read -r pkg _; do
    if [[ "$pkg" == "$forbidden" || "$pkg" == "$forbidden/"* ]]; then
      echo "허용되지 않은 의존성: $* → $pkg" >&2
      exit 1
    fi
  done
}
check_deps internal/local ./cmd/toa-server ./internal/server/...
check_deps internal/server ./cmd/toa ./internal/local/...

echo "==> go vet"
go vet ./...
echo "==> go test"
if [ -z "${TOA_TEST_DATABASE_URL-}" ]; then
  if [ -n "${CI-}" ]; then
    echo "CI에서는 TOA_TEST_DATABASE_URL이 필요합니다." >&2
    exit 1
  fi
  echo "참고: TOA_TEST_DATABASE_URL이 없어 DB 테스트를 건너뜁니다. README의 'DB 테스트'를 참고하세요."
fi
go test -race ./...
echo "==> go build"
go build -o bin/ ./cmd/toa-server ./cmd/toa

if [ -z "${CI-}" ] && [ "$(git config core.hooksPath || true)" != ".githooks" ]; then
  echo "참고: git 훅이 꺼져 있습니다. ./scripts/setup.sh를 한 번 실행해 주세요."
fi
echo "검증을 모두 통과했습니다."
