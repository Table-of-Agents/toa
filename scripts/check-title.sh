#!/usr/bin/env bash
# 커밋 제목과 PR 제목의 형식을 확인한다. 사용법: check-title.sh "<제목>"
set -euo pipefail

title=${1-}
if printf '%s\n' "$title" | grep -qE '^(feat|fix|refactor|test|docs|chore): [^ ]'; then
  exit 0
fi
cat >&2 <<MSG
제목 형식이 맞지 않습니다: $title
"<type>: <변경 내용>"으로 써 주세요. 예: fix: 만료된 선점의 결과 제출 거절
type: feat, fix, refactor, test, docs, chore
MSG
exit 1
