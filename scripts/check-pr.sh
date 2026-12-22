#!/usr/bin/env bash
# PR 제목과 이슈 연결을 확인한다. 입력: PR_TITLE, PR_BODY, PR_DRAFT
# Draft에서는 안내만 하고, Ready 상태에서만 실패시킨다.
set -euo pipefail
cd "$(dirname "$0")/.."

failed=0
./scripts/check-title.sh "${PR_TITLE-}" || failed=1

case "${PR_TITLE-}" in
  feat:* | fix:*)
    # 템플릿의 안내 주석은 빼고 본다.
    body=$(printf '%s' "${PR_BODY-}" | perl -0pe 's/<!--.*?-->//gs')
    if ! printf '%s\n' "$body" | grep -qiE '(close[sd]?|fix(es|ed)?|resolve[sd]?|refs?) +#[0-9]+|이슈 없음: *[^[:space:]]'; then
      echo "feat와 fix PR은 본문에 이슈를 연결해야 합니다. 예: Closes #12" >&2
      echo "이슈가 필요 없는 작은 변경이면 이유를 한 줄 적어 주세요. 예: 이슈 없음: 오타 수정" >&2
      failed=1
    fi
    ;;
esac

if [ "$failed" -eq 0 ]; then
  echo "PR 규칙을 통과했습니다."
elif [ "${PR_DRAFT-}" = "true" ]; then
  echo "::warning::PR 규칙에 맞지 않는 항목이 있습니다. Ready로 바꾸기 전에 고쳐 주세요."
else
  exit 1
fi
