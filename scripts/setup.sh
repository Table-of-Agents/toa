#!/usr/bin/env bash
# 레포를 받은 뒤 한 번 실행한다. 이 레포의 git 훅을 켠다.
set -euo pipefail
cd "$(dirname "$0")/.."

git config core.hooksPath .githooks
echo "git 훅을 켰습니다."
