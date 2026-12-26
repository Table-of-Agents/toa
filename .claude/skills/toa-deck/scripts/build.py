#!/usr/bin/env python3
"""design-systems.json + src/engine.html → template.html, example.html, design-preview.html 생성.

디자인 시스템이나 색 조합을 추가·수정한 뒤 실행한다:
    python3 scripts/build.py
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "design-systems.json").read_text(encoding="utf-8"))
engine = (ROOT / "src" / "engine.html").read_text(encoding="utf-8")
VARS = {"bg": "--bg", "bg2": "--bg2", "card": "--card", "cardFg": "--card-fg", "cardMuted": "--card-muted",
        "line": "--line", "fg": "--fg", "muted": "--muted", "title": "--title", "kicker": "--kicker",
        "accent": "--accent", "accentInk": "--accent-ink", "codeBg": "--code-bg"}
E = html.escape


def palette_css():
    out = []
    for s in data["systems"]:
        for i, p in enumerate(s["palettes"]):
            sel = f'[data-ds="{s["id"]}"][data-palette="{p["id"]}"]'
            if i == 0:
                sel += f',\n[data-ds="{s["id"]}"]:not([data-palette])'
            body = ";".join(f"{v}:{p[k]}" for k, v in VARS.items())
            out.append(f"/* {s['name']} · {p['name']} */\n{sel}{{{body}}}")
    return "\n".join(out)


def ds_data():
    return json.dumps({s["id"]: {"name": s["name"], "palettes": [{"id": p["id"], "name": p["name"]} for p in s["palettes"]]}
                       for s in data["systems"]}, ensure_ascii=False)


def render(slides, title, extra_css="", body_attrs=None):
    t = engine.replace("/*@@PALETTES*/\n/*@@END*/", palette_css())
    t = t.replace("/*@@DSDATA*/{}/*@@END*/", ds_data())
    t = t.replace("<!--@@SLIDES-->", slides.strip())
    t = t.replace("/*@@EXTRA_CSS*/", extra_css)
    t = t.replace("{{DECK_TITLE}}", title) if title else t
    if body_attrs is not None:
        t = t.replace('<body data-ds="basic" data-palette="cobalt">', f"<body{body_attrs}>")
    return t


# ---------- template.html (새 덱의 시작점) ----------
TEMPLATE_SLIDES = """
<section class="slide title">
  <div class="kicker">{{KICKER}}</div>
  <h1>{{DECK_TITLE}}</h1>
  <p class="lead">{{SUBTITLE}}</p>
  <aside class="notes">발표자 노트는 aside.notes 안에 쓴다. N 키로 열린다.</aside>
</section>

<!-- 여기에 슬라이드를 추가한다. 마크업은 example.html 참고 -->
"""

# ---------- design-preview.html (시안 고르기) ----------
PREVIEW_CSS = """
.chips{display:flex;flex-wrap:wrap;gap:20px}
.chip{flex:1 1 30%;display:flex;align-items:center;gap:18px;text-align:left;cursor:pointer;font-family:var(--font);
  background:var(--card);color:var(--card-fg);border:3px solid var(--line);border-radius:calc(var(--radius) / 1.5 + 6px);padding:16px 20px}
.chip.on{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 35%,transparent)}
.chip .sw{display:flex;flex:none;width:96px;height:64px;border-radius:10px;overflow:hidden;border:1px solid rgba(127,127,127,.35)}
.chip .sw i{flex:1}
.chip b{display:block;font-size:24px;font-weight:700}
.chip small{display:block;font-size:19px;color:var(--card-muted);margin-top:4px}
.chip code{font-size:16px;background:transparent;color:var(--card-muted);padding:0}
.combo-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:18px}\n.combo-grid{grid-template-columns:repeat(var(--cols,6),1fr)}
.combo-head{font-size:24px;font-weight:700;color:var(--title)}
.combo{border:1px solid;border-radius:14px;padding:20px 20px 16px;display:flex;flex-direction:column;gap:6px;height:190px;position:relative}
.combo .k{font-size:18px;font-weight:700;letter-spacing:.05em}
.combo .t{font-size:34px;font-weight:800;line-height:1.15}
.combo .a{width:56px;height:8px;border-radius:4px;margin-top:4px}
.combo .n{margin-top:auto;font-size:16px;font-family:var(--mono)}
"""


def sw(p):
    return f'<span class="sw"><i style="background:{p["bg"]}"></i><i style="background:{p["title"]}"></i><i style="background:{p["kicker"]}"></i><i style="background:{p["accent"]}"></i></span>'


def preview_slides():
    systems = data["systems"]
    names = "".join(f"<li><b>{E(s['name'])}</b> <code>{s['id']}</code></li>" for s in systems)
    out = [f"""
<section class="slide" data-ds="swiss" data-palette="signal">
  <div class="kicker">html-deck · 디자인 시안</div>
  <h1>디자인 시스템 {len(systems)}종 ×<br>색 조합 {sum(len(s['palettes']) for s in systems)}가지</h1>
  <p class="lead">→ 로 넘기며 비교하고, 아래 칩을 눌러 제목·소제목 색 조합을 바꿔 보세요. O 키로 한눈에 비교할 수 있어요.</p>
  <ol class="list" style="columns:2;display:block;column-gap:80px">{names.replace('<li>', '<li style="margin-bottom:12px">')}</ol>
</section>"""]
    for n, s in enumerate(systems, 1):
        p0 = s["palettes"][0]
        chips = "".join(
            f'<button class="chip" data-set-palette="{p["id"]}" data-for="{s["id"]}">{sw(p)}'
            f'<span><b>{E(p["name"])}</b><small>{E(p["mood"])}</small><code>{s["id"]}/{p["id"]}</code></span></button>'
            for p in s["palettes"])
        best = " · ".join(s["bestFor"])
        out.append(f"""
<section class="slide" data-ds="{s['id']}" data-palette="{p0['id']}">
  <div class="kicker">{n:02d} · {E(s['name'])} · 소제목은 이 색</div>
  <h2>제목은 이 색, 주장으로 짧게 쓴다</h2>
  <div class="cols cols-21" style="gap:48px;align-items:stretch">
    <div style="display:flex;flex-direction:column;gap:26px">
      <p class="lead" style="font-size:36px">{E(s['desc'])}</p>
      <ul class="list"><li>본문은 이 색, <span class="hl">강조는 이렇게</span></li><li>추천 용도: {E(best)}</li></ul>
    </div>
    <div class="card"><span class="tag">카드</span><h3>카드 제목</h3><p>카드 안 본문과 보조 글자 색 예시.</p></div>
  </div>
  <div class="chips">{chips}</div>
</section>""")
    # 색 조합 한눈에: 베이직(기본값) 따로, 나머지 시스템 따로
    base = [s for s in systems if s["id"] == "basic"]
    if base:
        b = base[0]
        cells = "".join(
            f'<div class="combo" style="background:{p["bg"]};border-color:{p["line"]};height:250px">'
            f'<span class="k" style="color:{p["kicker"]};font-size:22px">소제목 · {E(p["name"])}</span>'
            f'<span class="t" style="color:{p["title"]};font-size:44px">제목 예시</span>'
            f'<span style="color:{p["fg"]};font-size:22px">본문은 적당한 검정 {p["fg"]}</span>'
            f'<i class="a" style="background:{p["accent"]}"></i>'
            f'<span class="n" style="color:{p["muted"]}">basic/{p["id"]} · bg {p["bg"]}</span></div>' for p in b["palettes"])
        out.append(f"""
<section class="slide" data-ds="basic" data-palette="mono" style="gap:32px">
  <div class="kicker">기본값 · 베이직</div>
  <h2>배경은 흰색·옅은 회색, 포인트 색만 고른다</h2>
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px">{cells}</div>
</section>""")
    systems = [s for s in systems if s["id"] != "basic"]
    heads = "".join(f'<div class="combo-head">{E(s["name"])}</div>' for s in systems)
    rows = ""
    for i in range(max(len(s["palettes"]) for s in systems)):
        for s in systems:
            if i >= len(s["palettes"]):
                rows += "<div></div>"; continue
            p = s["palettes"][i]
            rows += (f'<div class="combo" style="background:{p["bg"]};border-color:{p["line"]}">'
                     f'<span class="k" style="color:{p["kicker"]}">소제목 · {E(p["name"])}</span>'
                     f'<span class="t" style="color:{p["title"]}">제목 예시</span>'
                     f'<i class="a" style="background:{p["accent"]}"></i>'
                     f'<span class="n" style="color:{p["muted"]}">{s["id"]}/{p["id"]}</span></div>')
    out.append(f"""
<section class="slide" data-ds="swiss" data-palette="red" style="gap:28px;justify-content:flex-start;padding-top:120px">
  <div class="kicker">한눈에 비교 · 다크·컬러 배경 옵션</div>
  <h2>제목 · 소제목 색 조합 {sum(len(s['palettes']) for s in systems)}가지</h2>
  <div class="combo-grid">{heads}{rows}</div>
</section>""")
    return "\n".join(out)


(ROOT / "template.html").write_text(render(TEMPLATE_SLIDES, None), encoding="utf-8")
(ROOT / "example.html").write_text(
    render((ROOT / "src" / "gallery.slides.html").read_text(encoding="utf-8"), "html-deck 컴포넌트 갤러리"), encoding="utf-8")
(ROOT / "design-preview.html").write_text(
    render(preview_slides(), "html-deck 디자인 시안", PREVIEW_CSS, body_attrs=""), encoding="utf-8")
print("built: template.html, example.html, design-preview.html")
