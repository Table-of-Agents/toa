#!/usr/bin/env bash
# .agents/skills의 toa-* 스킬을 .claude/skills로 복사한다.
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p .claude/skills
for dir in .agents/skills/toa-*/; do
  name=$(basename "$dir")
  mkdir -p ".claude/skills/$name"
  cp -R "$dir." ".claude/skills/$name/"
done
echo "스킬을 동기화했습니다."
