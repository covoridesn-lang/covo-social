"""Transparent headline overlay (1640x624) placed on the photo cover in Canva."""
import base64, pathlib
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
b = lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
faces = "".join(f"@font-face{{font-family:I;font-weight:{n};src:url(data:font/otf;base64,{b(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf')})}}" for w, n in (("Medium", 500), ("SemiBold", 600), ("ExtraBold", 800)))
html = f"""<meta charset=utf-8><style>{faces}*{{margin:0;padding:0}}body{{width:1640px;height:624px;font-family:I;color:#fff;
background:linear-gradient(90deg,rgba(5,15,74,.92) 0%,rgba(5,15,74,.75) 30%,rgba(5,15,74,0) 56%)}}
.t{{position:absolute;left:285px;top:70px;text-shadow:0 2px 14px rgba(0,0,0,.35)}}img{{height:72px;display:block;margin-bottom:30px}}
h1{{font-size:54px;line-height:1.14;font-weight:800;letter-spacing:-1.4px}}em{{font-style:normal;color:#6ff0cd}}
.c{{display:flex;gap:10px;margin-top:30px}}.c span{{font-size:19px;font-weight:600;padding:10px 18px;border-radius:40px;background:rgba(255,255,255,.14);border:1.5px solid rgba(255,255,255,.3)}}
.f{{margin-top:26px;font-size:18px;font-weight:500}}.f b{{color:#6ff0cd;font-weight:600}}</style><body><div class=t>
<img src="data:image/png;base64,{b(R/'assets/logo_white.png')}"><h1>Voyagez.<br>Déplacez-vous.<br>Livrez. <em>Avec CoVo.</em></h1>
<div class=c><span>Taxi</span><span>Livraison</span><span>Covoiturage</span></div>
<div class=f>Disponible sur Android et iOS · <b>covoride.com</b></div></div>"""
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1640, "height": 624})
    pg.set_content(html); pg.wait_for_timeout(700); pg.screenshot(path=str(R / "images/facebook_cover_overlay.png"), omit_background=True); br.close()
