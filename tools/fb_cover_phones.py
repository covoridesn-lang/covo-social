"""Adds three app-screen phones onto the photo cover. Mobile crops to about x=266..1374."""
import base64, pathlib, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
b = lambda p: "data:image/png;base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
S = R / "assets/app-screens-v2/real"
phones = "".join(f'<div class="ph {c}"><img src="{b(S / (n + ".png"))}"></div>' for n, c in
                 (("voyage_trouver_trajet_2", "l"), ("livraison_moto_formulaire", "r"), ("taxi_ou_allons_nous", "c")))
html = f"""<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1640px;height:624px;overflow:hidden;position:relative}}
.bg{{position:absolute;left:0;top:0;width:1640px}}
.ph{{position:absolute;width:124px;border:6px solid #0b0d18;border-radius:27px;background:#0b0d18;box-shadow:0 18px 40px rgba(0,0,0,.65),0 0 34px rgba(111,240,205,.35)}}
.ph img{{width:100%;display:block;border-radius:21px}}
.box,.chest{{position:absolute;filter:drop-shadow(0 1px 1px rgba(0,0,0,.45))}}
.box{{left:1140px;top:304px;width:32px;opacity:.95}}.chest{{left:1076px;top:314px;width:32px;opacity:.9;transform:rotate(-4deg)}}
.l{{left:1154px;top:352px;transform:rotate(-8deg)}}.r{{left:1244px;top:352px;transform:rotate(8deg)}}.c{{left:1199px;top:336px}}</style>
<body><img class=bg src="{b(sys.argv[1])}">{phones}<img class=box src="{b(R / "assets/logo_white.png")}"><img class=chest src="{b(R / "assets/logo_white.png")}">"""
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1640, "height": 624})
    pg.set_content(html); pg.wait_for_timeout(800); pg.screenshot(path=str(R / "images/facebook_cover_C.png")); br.close()
