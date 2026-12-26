#!/usr/bin/env python3
"""색 조합 도구.

  python3 palette.py check                       # design-systems.json 모든 조합의 명도 대비 검사
  python3 palette.py suggest "#FF6B00" [--dark]  # 브랜드 컬러 하나로 제목/소제목 색 조합 3가지 제안
                                                 # (기본은 흰 배경 + 적당한 검정 글자, --dark면 어두운 배경)

suggest 출력은 design-systems.json의 palettes 배열에 그대로 붙여 넣을 수 있는 JSON이다.
대비 기준(WCAG 2.x): 본문·보조·카드 글자 4.5:1, 제목 4.5:1, 소제목(28px 굵게 = 큰 글자) 3:1,
accent 위 글자 3:1, accent 그래픽(불릿·막대) 대 배경 3:1.
"""
import colorsys, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = [  # (전경, 배경, 최소 대비, 설명)
    ("title", "bg", 4.5, "제목"), ("kicker", "bg", 3.0, "소제목"), ("fg", "bg", 4.5, "본문"),
    ("muted", "bg", 4.5, "보조 글자"), ("cardFg", "card", 4.5, "카드 글자"), ("cardMuted", "card", 4.5, "카드 보조"),
    ("accentInk", "accent", 3.0, "강조색 위 글자"), ("accent", "bg", 3.0, "강조 그래픽"),
]


def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb2hex(c):
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02x}" for v in c)


def lum(h):
    def ch(v): return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = map(ch, hex2rgb(h)); return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)


def hls(h, l=None, s=None, dh=0.0):
    H, L, S = colorsys.rgb_to_hls(*hex2rgb(h))
    return rgb2hex(colorsys.hls_to_rgb((H + dh) % 1, L if l is None else l, S if s is None else s))


def fit(color, bg, target, dark_text=True):
    """color의 색상은 유지하고 명도만 움직여 bg 대비 target 이상을 만든다."""
    H, L, S = colorsys.rgb_to_hls(*hex2rgb(color)); c = color
    for _ in range(100):
        if contrast(c, bg) >= target: return c
        L = max(0, L - 0.01) if dark_text else min(1, L + 0.01)
        c = rgb2hex(colorsys.hls_to_rgb(H, L, S))
    return c


def check_palette(p):
    out = []
    for fg, bg, need, label in RULES:
        r = contrast(p[fg], p[bg]); out.append((label, fg, bg, r, need, r >= need))
    return out


def cmd_check():
    data = json.loads((ROOT / "design-systems.json").read_text(encoding="utf-8"))
    bad = 0
    for s in data["systems"]:
        for p in s["palettes"]:
            res = check_palette(p); fails = [r for r in res if not r[5]]
            mark = "OK " if not fails else "FAIL"
            print(f"[{mark}] {s['id']}/{p['id']:<10} 제목 {res[0][3]:.1f} · 소제목 {res[1][3]:.1f} · 본문 {res[2][3]:.1f} · 보조 {res[3][3]:.1f}")
            for f in fails:
                bad += 1; print(f"       ✗ {f[0]} {f[1]}/{f[2]} = {f[3]:.2f} (최소 {f[4]})")
    sys.exit(1 if bad else 0)


def cmd_suggest(brand, dark):
    brand = "#" + brand.lstrip("#").lower()
    if dark:
        bg = hls(brand, l=0.07, s=0.35); bg2 = hls(brand, l=0.11, s=0.3); card = hls(brand, l=0.12, s=0.3)
        line = hls(brand, l=0.2, s=0.25); fg = hls(brand, l=0.9, s=0.15); title = "#ffffff"
        muted = fit(hls(brand, l=0.65, s=0.15), bg, 4.5, dark_text=False); code = hls(brand, l=0.04, s=0.3)
        kick = lambda c: fit(c, bg, 4.5, dark_text=False)
        accent = fit(brand, bg, 3.0, dark_text=False)
    else:
        # 기본 규칙: 배경은 흰색(또는 #f7f7f8), 글자는 적당한 검정. 브랜드색은 포인트에만.
        bg = "#ffffff"; bg2 = "#f0f1f3"; card = "#f6f7f9"
        line = "#e4e5e8"; fg = "#2b2b2b"; title = "#1f1f1f"
        muted = "#666666"; code = "#1f2328"
        kick = lambda c: fit(c, bg, 4.5)
        accent = fit(brand, bg, 3.0)
    ink = "#ffffff" if contrast("#ffffff", accent) >= contrast("#111111", accent) else "#111111"
    base = dict(bg=bg, bg2=bg2, card=card, cardFg=fg if not dark else fg, cardMuted=muted, line=line,
                fg=fg, muted=muted, accent=accent, accentInk=ink, codeBg=code)
    combos = [
        dict(id="brand-mono", name="브랜드 모노톤", mood="제목은 짙은 브랜드 톤, 소제목은 브랜드색. 가장 안전",
             title=title, kicker=kick(brand)),
        dict(id="brand-complement", name="보색 포인트", mood="소제목에 보색을 써서 리듬감. 발표용으로 생동감",
             title=title, kicker=kick(hls(brand, dh=0.5))),
        dict(id="brand-title", name="브랜드 제목", mood="제목 자체를 브랜드색으로, 소제목은 무채색. 브랜드 각인",
             title=fit(brand, bg, 4.5, dark_text=not dark), kicker=muted),
    ]
    result = []
    for c in combos:
        p = {**base, **c}
        p = {k: p[k] for k in ["id", "name", "mood", "bg", "bg2", "card", "cardFg", "cardMuted", "line", "fg", "muted",
                               "title", "kicker", "accent", "accentInk", "codeBg"]}
        res = check_palette(p)
        p["_contrast"] = {r[0]: round(r[3], 2) for r in res}
        p["_pass"] = all(r[5] for r in res)
        result.append(p)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "suggest"): sys.exit(__doc__)
    if a[0] == "check": cmd_check()
    else: cmd_suggest(a[1], "--dark" in a)
