#!/usr/bin/env bash
# Claude Code 훅: main이나 dev에서 이 레포의 파일을 고치려 하면 막고 다음 행동을 알린다.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
input=$(cat)
case "$input" in
  *'"file_path":"'"$root/"* | *'"file_path": "'"$root/"*) ;;
  *) exit 0 ;;
esac

branch=$(git -C "$root" symbolic-ref --short -q HEAD || true)
if [ "$branch" = "main" ] || [ "$branch" = "dev" ]; then
  echo "${branch}에서는 파일을 고치지 않습니다. AGENTS.md의 '작업 시작'에 따라 이슈를 확인하고 dev에서 브랜치를 만든 뒤 다시 시도하세요." >&2
  exit 2
fi
