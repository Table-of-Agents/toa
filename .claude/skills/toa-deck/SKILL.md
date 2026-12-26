---
name: toa-deck
description: 무엇이든(메모·문서·PDF·URL·코드·devlog·회의록) 16:9 인터랙티브 HTML 슬라이드 덱 한 파일로 만든다. 디자인 시안과 색 조합을 골라서 시작. toa-report가 이슈 리포트를 만들 때 쓰고, "발표자료", "슬라이드", "덱으로 만들어줘"에도 사용. .pptx 파일을 명시하면 쓰지 않는다.
---

# HTML Deck

입력이 무엇이든 **1920×1080 고정 스테이지가 화면에 맞게 스케일되는 단일 HTML 파일** 발표자료로 만든다. 폰트는 **Paperlogy**(로컬 설치본 우선, 없으면 CDN), 디자인은 스킬에 정의된 **디자인 시스템 + 색 조합** 중에서 고른다.

스킬 폴더 (아래 `<스킬>`. Claude Code는 `.claude/skills/toa-deck/`, Codex는 `.agents/skills/toa-deck/`):
- `design-systems.json` — 디자인 시스템 7종과 색 조합의 **단일 원본**
- `design-preview.html` — 모든 시안·색 조합을 보여주는 미리보기 덱 (칩을 눌러 색 조합 전환)
- `template.html` — 새 덱의 시작점 (엔진 + 색 조합 CSS 포함). **엔진 CSS/JS는 고치지 않는다.**
- `example.html` — 레이아웃·컴포넌트 마크업 예시
- `scripts/build.py` — json 수정 후 template·preview·example 재생성
- `scripts/palette.py` — `check`: 대비 검사 / `suggest "#hex"`: 브랜드 컬러로 조합 3개 제안
- `scripts/check_deck.py` — 넘침 검사 + 슬라이드 스크린샷
- `src/` — 엔진·예시 원본 (build.py 입력)

## 기본 디자인 규칙

- **배경은 흰색(#ffffff) 또는 아주 옅은 회색(#f7f7f8), 글자는 적당한 검정(#2b2b2b, 제목 #1f1f1f).** 순검정(#000)은 쓰지 않는다.
- 색은 **포인트(소제목·강조·불릿·막대)**에만 쓴다. 이것이 기본 시스템 `basic`이다.
- 다크·컬러 배경 시스템(tech-night, pop 등)은 사용자가 원하거나 내용상 분명히 맞을 때만 쓴다.

## 1. 내용 파악

- 입력을 끝까지 읽고 핵심 메시지를 한 문장으로 정한다. ("이 발표를 듣고 나면 청중은 ___을 안다/한다")
- 숫자·사실은 입력에 있는 것만 쓴다. 지어내지 않는다. 부족하면 "(확인 필요)" 표시 또는 질문.

## 2. 디자인 시안 고르기

`toa-report`처럼 호출한 쪽이 시스템과 색 조합을 정해 주면 이 단계를 건너뛴다.

1. 미리보기를 연다: `open <스킬>/design-preview.html`
   (→ 로 넘기며 비교, 칩 클릭으로 색 조합 전환, O 키로 전체 비교. 마지막 두 장은 색 조합 한눈에 보기)
2. 내용에 맞는 추천을 1개 정하고, AskUserQuestion(없으면 글로)으로 **디자인 시스템**을 묻는다. 추천을 첫 번째 옵션 "(추천)"으로 둔다. 옵션은 최대 4개라서 추천 + 내용에 맞는 후보 3개만 넣고, 나머지는 "Other"로 입력할 수 있다고 안내한다.

   | id | 이름 | 배경 | 어울리는 발표 |
   |---|---|---|---|
   | `basic` | 베이직 **(기본값)** | 흰색/옅은 회색 | 모든 발표, 사내 공유, 스터디, 포트폴리오 |
   | `corporate` | 코퍼레이트 클린 | 회백색 | 사내 보고, 제안서, 분기 리뷰 |
   | `editorial` | 에디토리얼 | 종이색 | 강의, 인사이트, 회고, 스토리 |
   | `swiss` | 스위스 미니멀 | 흰색(다크 1종) | 리서치, 데이터 보고, 기획 |
   | `soft` | 소프트 파스텔 | 파스텔 | 온보딩, 교육, 팀·서비스 소개 |
   | `tech-night` | 테크 나이트 | 다크 | 개발 세미나, 기술 공유, 데모 |
   | `pop` | 볼드 팝 | 원색 | 피칭, 이벤트, 해커톤 |

3. 이어서 그 시스템의 **색 조합(제목·소제목·포인트 색)**을 묻는다. 옵션: 그 시스템 팔레트들(이름 + 분위기 한 줄, 추천 1개 표시) + "브랜드 컬러로 만들기". `basic`은 팔레트가 6개라서 추천 3개를 옵션에 넣고 나머지는 Other로 받는다.
   - 추천 기준: 개발·기술 → cobalt/violet, 성과·경고·임팩트 → coral, 지속가능·성장·헬스 → emerald, 격식·보고 → navy-amber, 디자인 리뷰·절제 → mono.
4. "브랜드 컬러로 만들기"를 고르면 hex를 받아서 `python3 scripts/palette.py suggest "#hex"` (다크 배경이면 `--dark`) → 결과 3개(브랜드 모노톤 / 보색 포인트 / 브랜드 제목)를 보여주고 고르게 한다. `_pass: true`인 것만 쓴다.
5. 사용자가 "알아서", "추천대로"라고 하거나 답할 사람이 없으면 추천 조합으로 진행하고, 보고할 때 무엇을 골랐는지 한 줄로 밝힌다.

## 3. 아웃라인

슬라이드마다 `번호. [레이아웃] 한 줄 메시지` 로 아웃라인을 짧게 보여주고 바로 진행한다(수정 요청 시 반영).
- 표지(.title) → 왜 중요한가 → 본론(섹션 2~4개, .section으로 구분) → 핵심 요약 → Q&A/다음 단계
- **한 장에 한 메시지.** 제목(h2)은 주제가 아니라 주장. ("캐싱" ✗ → "캐시 하나로 응답이 4배 빨라졌다" ✓)
- 기본 분량 8~15장.

## 4. 덱 만들기

1. `template.html`을 출력 경로로 복사하고 `<body data-ds="..." data-palette="...">`에 고른 조합을 넣는다.
   - 브랜드 컬러 조합이면: `design-systems.json`의 해당 시스템 `palettes`에 suggest 결과(`_contrast`, `_pass` 키 제외)를 추가하고 `python3 scripts/build.py`로 재생성한 뒤 복사한다. 재사용할 만하면 그대로 두고, 일회성이면 사용자에게 남길지 묻는다.
2. `{{DECK_TITLE}}`, `{{KICKER}}`, `{{SUBTITLE}}`을 채운다.
3. `SLIDES START`와 `SLIDES END` 주석 사이에 `<section class="slide ...">`를 추가한다. 슬라이드에 `data-ds`를 따로 달지 않는다 (미리보기 전용 기능).

컴포넌트 (`example.html` 참고):

| 상황 | 쓰는 것 |
|---|---|
| 표지 / 챕터 구분 | `.slide.title` / `.slide.section` |
| 요점 나열 | `ul.list` / `ol.list` + `.step`으로 하나씩 공개 |
| 2~3개 비교 | `.cols.cols-2`, `.cols-3` + `.card` (+ `.tag`) |
| 숫자 하나 강조 | `.slide.center` + `.big-number` + `.count-up[data-to][data-suffix]` |
| 수치 비교 | `.bars` (`style="--v:64%"`) |
| Before/After, 여러 관점 | `.tabs` (`.tab-bar button[data-tab]` + `.tab-panel[data-tab]`) |
| 프로세스·아키텍처 흐름 | `.flow-wrap` > `.flow` > `.node[data-detail]` + `.node-detail` |
| 퀴즈·Q&A | `.card.reveal` + `.hint` + `.answer` |
| 코드 | `pre` (토큰: `.k` 키워드, `.s` 문자열, `.f` 함수, `.c` 주석, `.n` 숫자, `.hl` 강조 줄) |
| 문장 속 강조 | `<span class="hl">` (소제목 색) |
| 핵심 문장 | `.quote` |
| 출처 | `.footer-note` |

- 색은 직접 쓰지 않는다. 인라인 `color:`/`background:` 금지 — 전부 테마 변수가 처리한다. (예외: `.bars`의 `--v`)
- 인터랙션은 이해를 돕는 곳에만 쓴다. 발표자가 말할 내용은 `<aside class="notes">`에.

## 5. 넘침 방지 규칙

- 불릿 최대 5개, 한 줄 ≈ 25자(한글). 넘치면 슬라이드를 나눈다.
- 카드 본문 2줄 이내, 코드 12줄 이내.
- 글자 크기를 줄여서 맞추지 않는다. 내용을 줄이거나 장을 나눈다.

## 6. 검사

```bash
python3 <스킬>/scripts/check_deck.py <덱.html>
```
- `overflow: 없음`, `console errors: 없음`이 나올 때까지 고친다.
- 스크린샷(`<덱>_shots/`)을 열어 겹침·빈 화면·대비를 눈으로 확인한 뒤 `_shots` 폴더는 지운다.
- playwright가 없으면 `pip install playwright && playwright install chromium`. 불가하면 브라우저에서 D 키로 확인하라고 안내.

## 7. 저장·전달

- 경로: 호출한 스킬이나 사용자가 정한 곳. 정해지지 않았으면 묻는다. 공개 레포 `toa` 안에는 저장하지 않는다.
- macOS면 `open <파일>`로 연다.
- 보고는 짧게: 파일 경로, 슬라이드 수, 디자인(시스템 · 색 조합), 단축키 한 줄
  (→ 다음 · O 전체보기 · N 노트 · T 색 조합 바꾸기 · Shift+T 시스템 바꾸기 · F 전체화면 · P PDF).
- Paperlogy가 설치되지 않은 컴퓨터에서 열면 인터넷으로 폰트를 받아 온다. 오프라인이면 시스템 고딕으로 대체된다는 점을 공유 시 참고.

## 시스템·색 조합 추가하기

`design-systems.json`에 시스템이나 팔레트를 추가한다(키: bg, bg2, card, cardFg, cardMuted, line, fg, muted, title, kicker, accent, accentInk, codeBg). 새 시스템의 모양(모서리, 소제목 장식 등)은 `src/engine.html`의 "디자인 시스템별 구조 스타일"에 `[data-ds="새id"]` 규칙으로 추가한다. 그다음:
```bash
python3 scripts/palette.py check && python3 scripts/build.py
```
