#!/usr/bin/env python3
"""html-deck 검사: 슬라이드별 넘침(overflow) 확인 + 스크린샷 저장.

사용법:
    python3 check_deck.py deck.html [--out shots_dir] [--ds editorial --palette forest]

- 모든 단계(.step)와 퀴즈 답(.reveal)을 펼친 '최악의 상태'로 검사한다.
- 넘친 슬라이드 번호와 콘솔 에러를 출력하고, 문제가 있으면 exit 1.
- playwright가 없으면: pip install playwright && playwright install chromium
"""
import argparse, pathlib, sys

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright 없음 → pip install playwright && playwright install chromium\n"
             "(대안: 브라우저로 열고 D 키를 눌러 빨간 테두리 슬라이드를 확인)")

ap = argparse.ArgumentParser()
ap.add_argument("deck")
ap.add_argument("--out", default=None, help="스크린샷 폴더 (기본: <deck>_shots)")
ap.add_argument("--ds", default=None, help="다른 디자인 시스템으로 검사")
ap.add_argument("--palette", default=None)
a = ap.parse_args()

deck = pathlib.Path(a.deck).resolve()
out = pathlib.Path(a.out or deck.with_name(deck.stem + "_shots"))
out.mkdir(parents=True, exist_ok=True)

errors = []
with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:
        b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    # 폰트 CDN 등 외부 리소스 실패는 오프라인에서 흔하므로 경고로만 취급
    pg.on("console", lambda m: m.type == "error" and not m.text.startswith("Failed to load resource")
          and errors.append(m.text))
    q = f"?ds={a.ds}" + (f"&palette={a.palette}" if a.palette else "") if a.ds else ""
    pg.goto(deck.as_uri() + q)
    pg.wait_for_timeout(600)
    n = pg.evaluate("document.querySelectorAll('#deck > .slide').length")

    # 최악의 상태로 펼치기
    pg.evaluate("""() => {
      document.querySelectorAll('.step').forEach(e => e.classList.add('shown'));
      document.querySelectorAll('.reveal').forEach(e => e.classList.add('open'));
    }""")
    bad = pg.evaluate("window.__deckOverflow ? window.__deckOverflow() : []")

    for i in range(1, n + 1):
        pg.evaluate(f"location.hash='#/{i}'")
        pg.wait_for_timeout(750)
        pg.evaluate("""() => {
          const s = document.querySelector('.slide.active');
          s.querySelectorAll('.step').forEach(e => e.classList.add('shown'));
        }""")
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out / f"slide-{i:02d}.png"))
    b.close()

print(f"slides: {n}")
print(f"screenshots: {out}")
print("overflow: " + (", ".join(map(str, bad)) if bad else "없음"))
print("console errors: " + (" | ".join(errors) if errors else "없음"))
sys.exit(1 if bad or errors else 0)
