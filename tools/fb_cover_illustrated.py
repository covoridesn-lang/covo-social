"""Illustrated Facebook cover in the style of the feed posts. 1640x624, rendered at 2x.
Phones show about x=266..1374, so everything important stays inside that band."""
import base64, pathlib
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
b = lambda p: base64.b64encode((R / p).read_bytes()).decode()
MINT, TEAL, NAVY = "#5EEACC", "#1CA394", "#0B1B3C"
F = "".join(f"@font-face{{font-family:SG;font-weight:{w};src:url(data:font/woff2;base64,{b(f'assets/fonts/space-grotesk-latin-{w}-normal.woff2')})}}" for w in (500, 700))
F += "".join(f"@font-face{{font-family:Inter;font-weight:{w};src:url(data:font/woff2;base64,{b(f'assets/fonts/inter-latin-{w}-normal.woff2')})}}" for w in (500, 600))
LOGO = "data:image/png;base64," + b("assets/logo_white.png")
SCREEN = "data:image/png;base64," + b("assets/app-screens-v2/real/taxi_ou_allons_nous.png")

def wheel(x, y, r):
    spokes = "".join(f'<rect x="{x-1.6}" y="{y-r*.6}" width="3.2" height="{r*1.2}" fill="#8fa6bd" transform="rotate({a} {x} {y})"/>' for a in (0, 45, 90, 135))
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#050b1f"/><circle cx="{x}" cy="{y}" r="{r*.66}" fill="#dfe9f3"/>'
            f'<circle cx="{x}" cy="{y}" r="{r*.54}" fill="#24405f"/>{spokes}<circle cx="{x}" cy="{y}" r="{r*.17}" fill="#fff"/>')

def head(x, y, skin, hair, top, s=1):
    """Passenger bust, facing right."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-17 34c0-14 8-19 17-19s17 5 17 19z" fill="{top}"/>'
            f'<rect x="-4.5" y="8" width="9" height="10" fill="{skin}"/><circle r="11.5" fill="{skin}"/>{hair}'
            f'<circle cx="5.5" cy="-1" r="1.4" fill="#1b1020"/><path d="M3 4.500q4 3 7-.6" stroke="#fff" stroke-width="1.8" fill="none" stroke-linecap="round"/></g>')
SHORT = '<path d="M-12 1c-1-10 5-14 12-14 6 0 11 3 11.500 8-5-2-10-2-14-1-1 3-3 6-5 9z" fill="#140c14"/>'
BRAID = '<path d="M11 -4c-3-12-24-14-25 4-1 8-2 16-5 22 6 2 10-1 11-6 2-7 1-14 5-19 4-2 10-2 14-1z" fill="#140c14"/>'
WRAP = '<path d="M11 -4c2-9-3-17-12-17-10 0-15 8-13 19 6-3 16-4 25-2z" fill="#5EEACC"/><circle cx="-9" cy="-15" r="6" fill="#2fc7ae"/>'

def sedan():
    return f'''<ellipse cx="135" cy="104" rx="136" ry="8" fill="#000" opacity=".35"/>
<path d="M64 42C78 16 92 8 116 8h38c22 0 36 10 54 34z" fill="#0d2a4a"/>
<clipPath id="cw"><path d="M74 42C86 20 96 14 116 14h38c18 0 30 9 44 28z"/></clipPath><path d="M74 42C86 20 96 14 116 14h38c18 0 30 9 44 28z" fill="url(#glass)"/>
<g clip-path="url(#cw)">{head(106,31,"#7a4a2e",WRAP,"#f4b860",.8)}{head(162,31,"#5d3621",SHORT,"#ffffff",.8)}</g>
<path d="M132 12h7v32h-7z" fill="#fff"/><path d="M64 42C78 14 92 6 116 6h38c23 0 38 10 56 36" fill="none" stroke="#fff" stroke-width="6"/>
<path d="M12 66c0-15 8-20 24-22l28-4h148c26 3 44 8 50 20 3 8 3 16 2 26 0 6-4 8-10 8H20c-7 0-9-4-9-10z" fill="#fff"/>
<path d="M11 70h253c1 6 1 11 0 16 0 6-4 8-10 8H20c-7 0-9-4-9-10z" fill="#cfe0ec"/><path d="M11 67h253v5H11z" fill="{MINT}"/>
<path d="M135 44v48" stroke="#a9c0d3" stroke-width="2"/><rect x="112" y="52" width="14" height="4" rx="2" fill="#8fa6bd"/><rect x="176" y="52" width="14" height="4" rx="2" fill="#8fa6bd"/>
<path d="M246 50c10 3 15 7 17 14h-15c-5-4-5-10-2-14z" fill="#fff3b8"/><path d="M12 56h9v10h-10z" fill="#ff6b6b"/>
<rect x="120" y="-8" width="38" height="14" rx="5" fill="{MINT}"/><text x="139" y="3" font-family="SG" font-weight="700" font-size="10.500" text-anchor="middle" fill="{NAVY}">TAXI</text>
{wheel(62,90,20)}{wheel(212,90,20)}'''

def van():
    return f'''<ellipse cx="150" cy="126" rx="150" ry="8" fill="#000" opacity=".35"/>
<path d="M44 14l10-10h150l-8 10z" fill="#0b2740"/><rect x="66" y="-10" width="40" height="18" rx="4" fill="#f4b860"/><rect x="110" y="-15" width="32" height="23" rx="4" fill="#e2725b"/><rect x="146" y="-8" width="36" height="16" rx="4" fill="#8fd3ff"/>
<path d="M14 36c1-16 8-24 26-24h150c18 0 28 6 40 24l18 26c22 4 36 8 40 20 2 8 2 16 1 24 0 6-4 9-10 9H22c-7 0-10-4-10-10z" fill="url(#vanb)"/>
<path d="M12 88h277c1 8 1 13 0 18 0 6-4 9-10 9H22c-7 0-10-4-10-10z" fill="#0F5C68"/>
<clipPath id="vw"><path d="M28 60V38c1-9 4-14 14-14h46v36zM96 24h50v36H96zM154 24h34c14 0 20 5 28 16l14 20h-76z"/></clipPath>
<path d="M28 60V38c1-9 4-14 14-14h46v36zM96 24h50v36H96zM154 24h34c14 0 20 5 28 16l14 20h-76z" fill="url(#glass)"/>
<g clip-path="url(#vw)">{head(60,44,"#6b3f27",BRAID,"#ffffff",.95)}{head(121,44,"#8a5636",SHORT,"#f4b860",.95)}{head(186,44,"#5d3621",SHORT,"#dff7f1",.95)}</g>
<path d="M150 64v48M92 64v48" stroke="#0b4a55" stroke-width="2"/><rect x="104" y="72" width="16" height="4" rx="2" fill="#d6fff5"/><rect x="162" y="72" width="16" height="4" rx="2" fill="#d6fff5"/>
<path d="M270 70c10 4 16 8 18 16h-16c-6-4-6-11-2-16z" fill="#fff3b8"/><path d="M12 64h9v14h-9z" fill="#ff6b6b"/>
<image href="{LOGO}" x="95" y="91" width="52" height="18" preserveAspectRatio="xMidYMid meet"/>
{wheel(66,110,22)}{wheel(236,110,22)}'''

def moto():
    return f'''<ellipse cx="98" cy="166" rx="98" ry="8" fill="#000" opacity=".35"/>
{wheel(34,142,24)}{wheel(162,142,24)}
<path d="M34 142l44-18 44 6 18-52" fill="none" stroke="#8fa6bd" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M162 142l-24-62" stroke="#dfe9f3" stroke-width="7" stroke-linecap="round"/><path d="M137 114c10-9 40-9 50 8-14-5-28-4-40 4z" fill="#fff"/>
<path d="M12 112c8-14 34-16 60-14l54 0c6-6 14-10 20-6l-6 34c-14 10-46 12-66 8-14-8-40-14-62-12z" fill="#fff"/><path d="M70 116h66l-3 12c-16 6-42 7-58 4z" fill="{TEAL}"/>
<path d="M40 100c12-6 40-6 62 0l-4 6H46z" fill="#0b1430"/>
<rect x="2" y="38" width="62" height="60" rx="8" fill="{TEAL}"/><rect x="2" y="38" width="62" height="16" rx="8" fill="#5EEACC"/><rect x="2" y="48" width="62" height="6" fill="#12806f"/><image href="{LOGO}" x="8" y="62" width="50" height="24" preserveAspectRatio="xMidYMid meet"/>
<path d="M78 94c18 0 34 2 42 8l-10 34" fill="none" stroke="#1d3358" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/><path d="M102 138h24c3 0 4 8 0 8h-24z" fill="#fff"/>
<path d="M66 100c-2-26 2-48 22-52 16-2 22 12 18 30l-6 24z" fill="{MINT}"/><path d="M66 100c-1-10-1-20 1-28l35 26-2 4z" fill="#2fc7ae"/>
<path d="M92 58c6 14 18 22 42 22" fill="none" stroke="#38d3b8" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/><circle cx="137" cy="80" r="7" fill="#5d3621"/>
<path d="M128 84l18-10" stroke="#0b1430" stroke-width="5" stroke-linecap="round"/>
<path d="M88 44h14v10H88z" fill="#5d3621"/><path d="M84 28c0-1 32-2 32 0 0 12-6 20-16 20s-16-8-16-20z" fill="#5d3621"/>
<path d="M76 34C74 12 86 4 99 4c14 0 21 9 21 20l-22 2c-4 0-5 3-5 7l-1 13c-9 0-15-4-16-12z" fill="#fff"/><path d="M98 17l24-1c2 5 1 9-1 11l-21 1c-4-2-5-8-2-11z" fill="#0d2a4a" opacity=".92"/><path d="M80 14c6-8 26-12 36-2" fill="none" stroke="{TEAL}" stroke-width="5"/>
<path d="M103 40q6 3 10-1" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/><circle cx="150" cy="98" r="8" fill="#fff3b8"/>'''

def tag(x, y, t, w):
    return (f'<g transform="translate({x} {y})"><rect x="{-w/2}" y="-17" width="{w}" height="34" rx="17" fill="{MINT}"/><path d="M-7 16h14l-7 9z" fill="{MINT}"/>'
            f'<text y="6" text-anchor="middle" font-family="Inter" font-weight="600" font-size="17" fill="{NAVY}">{t}</text></g>')

def pin(x, y, s=1):
    return f'<g transform="translate({x} {y}) scale({s})"><ellipse rx="16" ry="5" fill="{MINT}" opacity=".35"/><path d="M0 0C-20-22-24-32-24-42a24 24 0 0148 0C24-32 20-22 0 0z" fill="{MINT}"/><circle cy="-42" r="9" fill="{NAVY}"/></g>'

def palm(x, y, s, c):
    leaves = "".join(f'<path d="M0 -120q{dx*.5} {dy-18} {dx} {dy}q{-dx*.45} {-10} {-dx} {-dy}z" fill="{c}"/>' for dx, dy in ((62, 4), (-62, 4), (50, 34), (-50, 34), (34, -26), (-34, -26)))
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-5 0Q4 -60 -2 -120h5Q10 -60 6 0z" fill="{c}"/>{leaves}</g>'

import random; random.seed(7)
def skyline(y, c, wc, lo, hi, step):
    out, x = [], -10
    while x < 1660:
        w = random.randint(*step); h = random.randint(lo, hi)
        out.append(f'<rect x="{x}" y="{y-h}" width="{w}" height="{h+60}" rx="3" fill="{c}"/>')
        for i in range(int((w - 12) // 13)):
            for j in range(int((h - 12) // 17)):
                if random.random() < .33: out.append(f'<rect x="{x+9+i*13}" y="{y-h+10+j*17}" width="5" height="7" rx="1" fill="{wc}"/>')
        x += w + random.randint(2, 12)
    return "".join(out)

beam = lambda x, y, l: f'<path d="M{x} {y}L{x+l} {y-14}V{y+30}z" fill="url(#beam)"/>'
svg = f'''<svg width="1640" height="624" viewBox="0 0 1640 624" xmlns="http://www.w3.org/2000/svg"><defs>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#2a6f8f"/><stop offset="1" stop-color="#123a5c"/></linearGradient>
<linearGradient id="vanb" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#35d0b5"/><stop offset="1" stop-color="#1CA394"/></linearGradient>
<linearGradient id="beam"><stop stop-color="#fff3b8" stop-opacity=".55"/><stop offset="1" stop-color="#fff3b8" stop-opacity="0"/></linearGradient>
<linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#13284f"/><stop offset="1" stop-color="#08122e"/></linearGradient>
<radialGradient id="sun"><stop stop-color="{MINT}" stop-opacity=".5"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></radialGradient></defs>
<circle cx="1205" cy="290" r="400" fill="url(#sun)"/><circle cx="1205" cy="270" r="215" fill="{TEAL}" opacity=".32"/><circle cx="1205" cy="270" r="270" fill="none" stroke="{MINT}" stroke-opacity=".22" stroke-width="2"/>
<g opacity=".55">{skyline(478,"#123558","rgba(94,234,204,.45)",40,120,(44,86))}</g>
<g>{skyline(490,"#0e2747","rgba(255,227,150,.75)",18,66,(50,100))}</g>
{palm(262,492,.75,"#0a1d3a")}{palm(1418,492,1.15,"#0a1d3a")}{palm(1500,492,.85,"#0a1d3a")}{palm(985,492,.8,"#0a1d3a")}{palm(110,492,1.0,"#0a1d3a")}
<rect y="488" width="1640" height="140" fill="url(#road)"/><rect y="486" width="1640" height="5" fill="{MINT}" opacity=".8"/>
<path d="M0 604H1640" stroke="#fff" stroke-opacity=".5" stroke-width="5" stroke-dasharray="46 34"/>
</svg>'''
front = f'''<svg width="1640" height="624" viewBox="0 0 1640 624" xmlns="http://www.w3.org/2000/svg">
<path d="M1072 262C1000 262 1010 200 950 214" fill="none" stroke="{MINT}" stroke-width="0"/>
{beam(566,562,130)}{beam(784,543,62)}{beam(1112,556,120)}
<g transform="translate(290 458)">{van()}</g><g transform="translate(628 418)">{moto()}</g><g transform="translate(858 486)">{sedan()}</g>
</svg>'''
ic = lambda d: f'<svg width="28" height="28" viewBox="0 0 80 80" fill="none" stroke="{NAVY}" stroke-width="5.500" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
html = f'''<meta charset=utf-8><style>{F}*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1640px;height:624px;overflow:hidden;position:relative;color:#fff;font-family:Inter;
background:radial-gradient(70% 90% at 100% 100%,rgba(28,163,148,.6),rgba(28,163,148,0) 65%),radial-gradient(50% 70% at 0 0,rgba(22,64,106,.9),rgba(22,64,106,0) 70%),linear-gradient(170deg,#06102a,#0B1B3C 50%,#0d3a52)}}
body>svg{{position:absolute;left:0;top:0}}
.t{{position:absolute;left:290px;top:40px}}.t img{{height:58px;display:block}}
h1{{font:700 55px/1.08 SG;letter-spacing:-.025em;margin-top:26px;white-space:nowrap}}h1 em{{font-style:normal;background:linear-gradient(90deg,{MINT},#b5fff0);-webkit-background-clip:text;color:transparent}}
.s{{font-size:22px;font-weight:500;margin-top:16px;color:rgba(255,255,255,.86)}}
.c{{display:flex;align-items:center;gap:20px;margin-top:24px;font-size:19px;font-weight:600}}.c span{{font:700 21px SG;background:#fff;color:{NAVY};padding:13px 24px;border-radius:40px;box-shadow:0 10px 26px rgba(0,0,0,.35)}}
.ph{{position:absolute;left:1122px;top:44px;width:226px;height:466px;border:9px solid #0a0f20;border-radius:40px;overflow:hidden;transform:rotate(6deg);box-shadow:0 30px 60px rgba(0,0,0,.5),0 0 0 2px rgba(255,255,255,.16)}}.ph img{{width:100%;display:block}}
.k{{position:absolute;display:flex;align-items:center;gap:12px;padding:10px 18px 10px 10px;border-radius:18px;background:rgba(38,66,104,.94);border:1.5px solid rgba(255,255,255,.2);box-shadow:0 16px 34px rgba(0,0,0,.4);font:600 17px/1.25 Inter;white-space:nowrap}}
.k i{{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,{MINT},{TEAL});display:flex;align-items:center;justify-content:center}}.k small{{display:block;font:500 13.500px Inter;color:{MINT}}}
</style><body>{svg}<div class=ph><img src="{SCREEN}"></div>{front}
<div class=k style="left:898px;top:262px"><i>{ic('<path d="M14 40l6-16c1-3 4-5 7-5h26c3 0 6 2 7 5l6 16"/><rect x="8" y="40" width="64" height="18" rx="6"/><circle cx="22" cy="58" r="6"/><circle cx="58" cy="58" r="6"/>')}</i><div><small>Covoiturage</small>Dakar → Saint-Louis</div></div>
<div class=k style="left:850px;top:340px"><i>{ic('<path d="M40 10l28 14v32L40 70 12 56V24z"/><path d="M12 24l28 14 28-14M40 38v32M26 17l28 14"/>')}</i><div><small>Livraison</small>Sandaga → Sacré-Cœur 3</div></div>
<div class=t><img src="{LOGO}"><h1>Voyagez. Déplacez-vous.<br><em>Livrez. Avec CoVo.</em></h1><div class=s>Taxi, livraison, covoiturage : tout est dans l'app.</div>
<div class=c><span>Télécharge CoVo</span>covoride.com</div></div>'''
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1640, "height": 624}, device_scale_factor=2)
    pg.set_content(html); pg.wait_for_timeout(900); pg.screenshot(path=str(R / "images/facebook_cover_illustrated.png")); br.close()
