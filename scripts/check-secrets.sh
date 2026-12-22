#!/usr/bin/env bash
# 실수로 넣기 쉬운 비밀값을 찾는다. 값은 출력하지 않고 파일 이름만 알린다.
# 사용법: check-secrets.sh [--cached]  (--cached: 커밋할 내용만 확인)
set -euo pipefail
cd "$(dirname "$0")/.."

scope=${1:---untracked}
pattern='-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40}|sk-(ant|proj)-[A-Za-z0-9_-]{20}|AKIA[0-9A-Z]{16}'

status=0
found=$(git grep -lIE "$scope" -e "$pattern") || status=$?
if [ "$status" -gt 1 ]; then
  echo "비밀값 검사를 실행하지 못했습니다." >&2
  exit 1
fi
env_files=$(git ls-files | grep -E '(^|/)\.env(\.|$)' | grep -vE '\.example$' || true)

if [ -n "$found$env_files" ]; then
  echo "비밀값으로 보이는 내용이 있습니다. 커밋에서 빼 주세요:" >&2
  printf '%s\n' "$found" "$env_files" | sed '/^$/d' >&2
  exit 1
fi
