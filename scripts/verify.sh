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

echo "==> go vet"
go vet ./...
echo "==> go test"
go test -race ./...
echo "==> go build"
go build -o bin/toa ./cmd/toa

if [ -z "${CI-}" ] && [ "$(git config core.hooksPath || true)" != ".githooks" ]; then
  echo "참고: git 훅이 꺼져 있습니다. ./scripts/setup.sh를 한 번 실행해 주세요."
fi
echo "검증을 모두 통과했습니다."
