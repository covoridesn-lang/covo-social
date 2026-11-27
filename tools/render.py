"""Render COVO social posts (1080x1350 JPEG) from a week JSON file.

Usage (from the repo root):  python3 tools/render.py posts/<week>.json images
Each post in the JSON needs: id, date, tag, headline, sub, visual, text
(optional: cta, footnote). Visual kinds: route, chips, list, cities, hero.
Icons available: car, box, pin, check, phone, store, gift, star.
"""
import base64, json, sys, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
b64 = lambda p: base64.b64encode((ROOT / p).read_bytes()).decode()
LOGO = b64("assets/logo_white.png")
SG5 = b64("assets/fonts/space-grotesk-latin-500-normal.woff2")
SG7 = b64("assets/fonts/space-grotesk-latin-700-normal.woff2")
INTER = "".join(
    f'@font-face{{font-family:Inter;font-weight:{w};src:url(data:font/woff2;base64,{b64(f"assets/fonts/inter-latin-{w}-normal.woff2")})}}'
    for w in (400, 500, 600, 700))

ICONS = {
 "car": '<path d="M14 40l6-16c1-3 4-5 7-5h26c3 0 6 2 7 5l6 16" /><rect x="8" y="40" width="64" height="18" rx="6"/><circle cx="22" cy="58" r="6"/><circle cx="58" cy="58" r="6"/><path d="M8 48h8M64 48h8"/>',
 "box": '<path d="M40 10l28 14v32L40 70 12 56V24z"/><path d="M12 24l28 14 28-14M40 38v32M26 17l28 14"/>',
 "pin": '<path d="M40 70s-22-22-22-38a22 22 0 0144 0c0 16-22 38-22 38z"/><circle cx="40" cy="32" r="8"/>',
 "check": '<path d="M12 42l18 18 38-38"/>',
 "phone": '<rect x="22" y="8" width="36" height="64" rx="7"/><path d="M34 62h12"/>',
 "store": '<path d="M12 30l6-18h44l6 18M12 30v38h56V30M12 30c0 6 5 9 9 9s9-3 9-9c0 6 5 9 10 9s10-3 10-9c0 6 4 9 9 9s9-3 9-9"/><path d="M32 68V52h16v16"/>',
 "gift": '<rect x="12" y="30" width="56" height="38" rx="3"/><path d="M8 22h64v10H8zM40 22v46M40 22c-6-12-20-12-18-2 1 4 10 2 18 2 8 0 17 2 18-2 2-10-12-10-18 2"/>',
 "star": '<path d="M40 8l9 20 22 2-17 15 5 22-19-11-19 11 5-22L9 30l22-2z"/>',
}

def icon(name, size=80, color="#5EEACC", sw=4):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 80 80" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'

def visual(v):
    k = v["kind"]
    if k == "route":
        return f'''<div class="card route">
          <div class="stop"><span class="dot"></span><span>{v["from"]}</span></div>
          <div class="line"><span class="dash"></span>{icon("car",96)}<span class="dash"></span></div>
          <div class="stop right"><span>{v["to"]}</span><span class="dot"></span></div>
          {f'<div class="price"><b>{v["price"]}</b><small>{v.get("unit","")}</small></div>' if v.get("price") else ''}
        </div>'''
    if k == "chips":
        chips = "".join(f'<span class="chip">{c}</span>' for c in v["items"])
        return f'<div class="card"><div class="cardhead">{icon(v["icon"],72)}<span>{v["title"]}</span></div><div class="chips">{chips}</div></div>'
    if k == "list":
        rows = "".join(f'<div class="row">{icon("check",44)}<span>{t}</span></div>' for t in v["items"])
        return f'<div class="card list">{rows}</div>'
    if k == "cities":
        rows = "".join(f'<div class="row">{icon("pin",44)}<span>{t}</span></div>' for t in v["items"])
        return f'<div class="card list two">{rows}</div>'
    if k == "hero":
        return f'<div class="hero">{icon(v["icon"],260,sw=2.6)}</div>'
    raise ValueError(k)

CSS = INTER + f"""
@font-face{{font-family:SG;font-weight:500;src:url(data:font/woff2;base64,{SG5})}}
@font-face{{font-family:SG;font-weight:700;src:url(data:font/woff2;base64,{SG7})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;
 background:linear-gradient(165deg,#081530 0%,#0B1B3C 42%,#0F5C68 82%,#1CA394 112%);position:relative}}
.glow{{position:absolute;width:900px;height:900px;border-radius:50%;right:-380px;top:-300px;
 background:radial-gradient(circle,rgba(94,234,204,.16),rgba(94,234,204,0) 65%)}}
.arc{{position:absolute;left:-200px;bottom:-520px;width:1500px;height:900px;border-radius:50%;border:2px solid rgba(94,234,204,.18)}}
.wrap{{position:absolute;inset:0;padding:80px 84px;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top img{{height:74px}}
.tag{{font:600 24px Inter;letter-spacing:.18em;text-transform:uppercase;color:#5EEACC;
 border:2px solid rgba(94,234,204,.5);padding:12px 22px;border-radius:40px}}
h1{{font-family:SG;font-weight:700;font-size:92px;line-height:1.02;letter-spacing:-.02em;margin-top:92px}}
h1 em{{font-style:normal;color:#5EEACC}}
.sub{{font-size:36px;line-height:1.35;color:rgba(255,255,255,.86);margin-top:30px;max-width:880px}}
.mid{{flex:1;display:flex;align-items:center;justify-content:center}}
.card{{width:100%;background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.16);border-radius:36px;padding:44px 48px}}
.route{{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:18px;row-gap:34px}}
.stop{{display:flex;align-items:center;gap:16px;font:700 44px SG}}
.dot{{width:22px;height:22px;border-radius:50%;background:#5EEACC;box-shadow:0 0 0 8px rgba(94,234,204,.2)}}
.line{{display:flex;align-items:center;gap:10px}}
.dash{{flex:1;border-top:4px dashed rgba(94,234,204,.6)}}
.price{{grid-column:1/-1;display:flex;align-items:baseline;justify-content:center;gap:14px;
 background:#5EEACC;color:#081530;border-radius:24px;padding:20px}}
.price b{{font:700 64px SG}} .price small{{font:600 30px Inter}}
.cardhead{{display:flex;align-items:center;gap:22px;font:700 40px SG;margin-bottom:32px}}
.chips{{display:flex;flex-wrap:wrap;gap:16px}}
.chip{{font:600 34px Inter;padding:16px 30px;border-radius:40px;background:rgba(94,234,204,.14);border:2px solid rgba(94,234,204,.45)}}
.list{{display:flex;flex-direction:column;gap:30px}}
.list.two{{display:grid;grid-template-columns:1fr 1fr;gap:30px}}
.row{{display:flex;align-items:center;gap:22px;font:600 38px Inter}}
.hero{{width:440px;height:440px;border-radius:50%;display:flex;align-items:center;justify-content:center;
 background:rgba(255,255,255,.06);border:1.5px solid rgba(255,255,255,.16);box-shadow:0 0 0 40px rgba(94,234,204,.05)}}
.foot{{display:flex;justify-content:space-between;align-items:center;border-top:1.5px solid rgba(255,255,255,.18);padding-top:34px}}
.cta{{font:700 34px SG;background:#fff;color:#081530;padding:20px 34px;border-radius:50px}}
.pay{{font:500 26px Inter;color:rgba(255,255,255,.8);text-align:right;line-height:1.4}}
.pay b{{color:#fff;font-weight:700}}
"""

def nb(s):
    # French typography: keep ':' '?' '!' ';' attached to the previous word
    for c in ":?!;":
        s = s.replace(" " + c, "&nbsp;" + c)
    return s

def page(p):
    p = {**p, "headline": nb(p["headline"]), "sub": nb(p["sub"])}
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="glow"></div><div class="arc"></div>
<div class="wrap">
 <div class="top"><img src="data:image/png;base64,{LOGO}"><span class="tag">{p["tag"]}</span></div>
 <h1>{p["headline"]}</h1>
 <p class="sub">{p["sub"]}</p>
 <div class="mid">{visual(p["visual"])}</div>
 <div class="foot"><span class="cta">{p.get("cta","Téléchargez l'app COVO")}</span>
  <span class="pay">{p.get("footnote","Paiement <b>Wave</b> · <b>Orange Money</b><br>covoride.com")}</span></div>
</div></body></html>"""

def main(src, outdir):
    posts = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for p in posts:
            pg.set_content(page(p)); pg.wait_for_timeout(250)
            f = out / f'{p["id"]}.jpg'  # JPEG: TikTok photo posts reject PNG
            pg.screenshot(path=str(f), type="jpeg", quality=92); print(f)
        b.close()

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
