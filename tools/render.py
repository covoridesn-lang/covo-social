"""Render COVO social posts (1080x1350 JPEG) from a week JSON file. Template v2.

Usage (from the repo root):  python3 tools/render.py posts/<week>.json images

Each post needs: id, date, tag, headline, sub, visual, text (optional: cta, footnote, scene).
The illustrated scene is chosen from "scene" if given, otherwise from the tag/visual:
  map        covoiturage / fêtes: Senegal map with the route and car marker
             visual: {"kind":"route","from":"Dakar","to":"Saint-Louis"}
             or      {"kind":"cities","items":["Dakar","Thiès","Saint-Louis","Kaolack"]}
  taxi       phone mockup of the taxi booking screen (5 vehicle types) + floating badges
  delivery   3D parcel + live tracking card; visual.items (3) become the tracking steps
  gift       same as delivery with a gift box
  driver     CoVo Pro phone mockup with a "Nouvelle course" card + floating badges
  business   order-tracking dashboard for online sellers + floating badges
  pmr        accessibility scene with floating badges
  list       glass list (fallback)
visual.items (up to 3 short lines) are used as floating badges / steps.
Never put prices or amounts in a scene: prices are set by COVO's partners.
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

TEAL, MINT, NAVY = "#1CA394", "#5EEACC", "#081530"

ICONS = {
 "car": '<path d="M14 40l6-16c1-3 4-5 7-5h26c3 0 6 2 7 5l6 16" /><rect x="8" y="40" width="64" height="18" rx="6"/><circle cx="22" cy="58" r="6"/><circle cx="58" cy="58" r="6"/><path d="M8 48h8M64 48h8"/>',
 "box": '<path d="M40 10l28 14v32L40 70 12 56V24z"/><path d="M12 24l28 14 28-14M40 38v32M26 17l28 14"/>',
 "pin": '<path d="M40 70s-22-22-22-38a22 22 0 0144 0c0 16-22 38-22 38z"/><circle cx="40" cy="32" r="8"/>',
 "check": '<path d="M14 42l16 16 36-36"/>',
 "phone": '<rect x="22" y="8" width="36" height="64" rx="7"/><path d="M34 62h12"/>',
 "store": '<path d="M12 30l6-18h44l6 18M12 30v38h56V30M12 30c0 6 5 9 9 9s9-3 9-9c0 6 5 9 10 9s10-3 10-9c0 6 4 9 9 9s9-3 9-9"/><path d="M32 68V52h16v16"/>',
 "gift": '<rect x="12" y="30" width="56" height="38" rx="3"/><path d="M8 22h64v10H8zM40 22v46M40 22c-6-12-20-12-18-2 1 4 10 2 18 2 8 0 17 2 18-2 2-10-12-10-18 2"/>',
 "star": '<path d="M40 8l9 20 22 2-17 15 5 22-19-11-19 11 5-22L9 30l22-2z"/>',
 "bolt": '<path d="M44 8L18 46h20l-4 26 28-40H40z"/>',
 "shield": '<path d="M40 8l26 10v20c0 16-11 28-26 34C25 66 14 54 14 38V18z"/><path d="M28 40l9 9 16-18"/>',
 "clock": '<circle cx="40" cy="40" r="28"/><path d="M40 24v18l12 8"/>',
 "wallet": '<rect x="10" y="20" width="60" height="44" rx="8"/><path d="M52 36h18v14H52a7 7 0 010-14z"/>',
 "scooter": '<circle cx="20" cy="56" r="9"/><circle cx="62" cy="56" r="9"/><path d="M20 56h22l10-26h10M52 30l10 26M30 44h18M58 22h8"/>',
 "access": '<circle cx="40" cy="14" r="6"/><path d="M40 22v20h16l6 18M40 32H26"/><path d="M34 44a14 14 0 1020 16"/>',
}

def icon(name, size=80, color=MINT, sw=4):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 80 80" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')

def pick_icon(text):
    t = text.lower()
    for words, ic in ((("prix", "tarif", "fcfa"), "wallet"), (("solde",), "wallet"), (("suivi", "direct", "temps réel"), "clock"),
                      (("vérifi", "fiable", "confiance", "sécur"), "shield"), (("livr", "colis", "récupér"), "box"),
                      (("gagn", "gains", "revenu"), "star"), (("véhicule", "luxe", "berline", "taxi"), "car"),
                      (("seconde", "rapide", "clic"), "bolt"), (("conseiller", "rappel"), "phone"), (("adapt", "pmr"), "access")):
        if any(w in t for w in words):
            return ic
    return "check"

def badge(text, x, y, w=None, delay=""):
    style = f"left:{x}px;top:{y}px;" + (f"width:{w}px;" if w else "")
    return f'<div class="badge" style="{style}"><span class="bi">{icon(pick_icon(text), 40, NAVY, 5)}</span><span>{text}</span></div>'

# ---------------------------------------------------------------- map of Senegal
LON0, LAT0, S = -17.75, 16.75, 118
def P(lon, lat, ox=0, oy=0):
    return ((lon - LON0) * S + ox, (LAT0 - lat) * S + oy)

OUTLINE = [(-16.53,16.05),(-16.45,16.45),(-16.0,16.5),(-15.4,16.55),(-14.9,16.62),(-14.35,16.6),(-13.95,16.25),(-13.45,15.75),
 (-13.0,15.45),(-12.6,15.05),(-12.25,14.75),(-12.15,14.3),(-12.05,13.9),(-11.6,13.55),(-11.4,13.1),(-11.45,12.45),(-12.4,12.4),
 (-13.7,12.62),(-15.2,12.68),(-16.72,12.36),(-16.78,12.9),(-16.75,13.08),(-15.9,13.15),(-15.2,13.18),(-14.4,13.28),(-13.82,13.32),
 (-13.8,13.52),(-14.4,13.55),(-15.1,13.8),(-15.6,13.62),(-16.55,13.6),(-16.75,13.95),(-16.95,14.4),(-17.2,14.62),(-17.53,14.74),
 (-17.3,14.82),(-17.1,14.95),(-16.85,15.3),(-16.6,15.8)]
CITIES = {"Dakar": (-17.45,14.69), "Thiès": (-16.93,14.79), "Mbour": (-16.96,14.42), "Kaolack": (-16.07,14.15),
          "Saint-Louis": (-16.49,16.02), "Touba": (-15.88,14.85), "Ziguinchor": (-16.27,12.56)}
LABEL_SIDE = {"Dakar": "left", "Mbour": "left", "Saint-Louis": "left", "Thiès": "right", "Kaolack": "right", "Touba": "right", "Ziguinchor": "right"}

def senegal_map(active, route=None, ox=0, oy=0):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (P(*q, ox, oy) for q in OUTLINE))
    gx = "".join(f'<line x1="{ox+i*60}" y1="{oy-40}" x2="{ox+i*60}" y2="{oy+600}" />' for i in range(-2, 14))
    gy = "".join(f'<line x1="{ox-120}" y1="{oy+i*60}" x2="{ox+900}" y2="{oy+i*60}" />' for i in range(-1, 11))
    svg = [f'<g stroke="rgba(94,234,204,.07)" stroke-width="1.5">{gx}{gy}</g>',
           f'<polygon points="{pts}" fill="url(#land)" stroke="rgba(94,234,204,.55)" stroke-width="3" stroke-linejoin="round" filter="url(#soft)"/>',
           f'<polygon points="{pts}" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="14" stroke-linejoin="round"/>']
    # ocean waves
    for i in range(4):
        x, y = P(-17.65, 15.9 - i * 0.55, ox, oy)
        svg.append(f'<path d="M{x-40:.0f} {y:.0f}q15 -10 30 0t30 0" stroke="rgba(94,234,204,.25)" stroke-width="3" fill="none"/>')
    if route:
        a, b = P(*CITIES[route[0]], ox, oy), P(*CITIES[route[1]], ox, oy)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        cx, cy = mx + dy * 0.28, my - dx * 0.28
        d = f"M{a[0]:.1f} {a[1]:.1f} Q{cx:.1f} {cy:.1f} {b[0]:.1f} {b[1]:.1f}"
        svg.append(f'<path d="{d}" stroke="{MINT}" stroke-opacity=".25" stroke-width="22" fill="none" stroke-linecap="round" filter="url(#blur)"/>')
        svg.append(f'<path d="{d}" stroke="url(#routeg)" stroke-width="7" fill="none" stroke-linecap="round" stroke-dasharray="2 16" class="route-glow"/>')
        svg.append(f'<path d="{d}" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".9" pathLength="1" class="route-draw"/>')
        # car marker at the curve midpoint
        qx, qy = 0.25 * a[0] + 0.5 * cx + 0.25 * b[0], 0.25 * a[1] + 0.5 * cy + 0.25 * b[1]
        svg.append(f'<g class="car"><g transform="translate({qx-34:.0f},{qy-34:.0f})"><circle cx="34" cy="34" r="34" fill="{MINT}"/>'
                   f'<circle cx="34" cy="34" r="46" fill="none" stroke="{MINT}" stroke-opacity=".35" stroke-width="4"/>'
                   f'<g transform="translate(10,10) scale(.6)"><g fill="none" stroke="{NAVY}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{ICONS["car"]}</g></g></g></g>')
    for name in active:
        x, y = P(*CITIES[name], ox, oy)
        svg.append(f'<g class="pin"><circle cx="{x:.1f}" cy="{y:.1f}" r="26" fill="{MINT}" opacity=".18"/>'
                   f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{MINT}" stroke="#fff" stroke-width="4"/>')
        left = LABEL_SIDE.get(name) == "left"
        tx = x - 26 if left else x + 26
        svg.append(f'<text x="{tx:.0f}" y="{y+12:.0f}" text-anchor="{"end" if left else "start"}" class="city">{name}</text></g>')
    defs = f'''<defs>
      <linearGradient id="land" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16406a"/><stop offset="1" stop-color="#0f5c68"/></linearGradient>
      <linearGradient id="routeg" x1="0" x2="1"><stop offset="0" stop-color="{MINT}"/><stop offset="1" stop-color="#fff"/></linearGradient>
      <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#000" flood-opacity=".45"/></filter>
      <filter id="blur"><feGaussianBlur stdDeviation="8"/></filter></defs>'''
    return f'<svg class="mapsvg" width="912" height="640" viewBox="0 0 912 640">{defs}{"".join(svg)}</svg>'

def scene_map(v):
    if v.get("kind") == "route":
        a, b = v["from"], v["to"]
        html = senegal_map([a, b], (a, b), ox=150, oy=-10)
        # No prices on images: prices are set by COVO's partners (owner's rule, Dec 2026).
        html += badge("Conducteurs vérifiés", 0, 420, 360)
        return html
    cities = [c for c in v.get("items", []) if c in CITIES] or ["Dakar", "Thiès", "Saint-Louis", "Kaolack"]
    far = max(cities, key=lambda c: (CITIES[c][0] - CITIES["Dakar"][0]) ** 2 + (CITIES[c][1] - CITIES["Dakar"][1]) ** 2)
    html = senegal_map(cities, ("Dakar", far) if far != "Dakar" else None, ox=150, oy=-10)
    return html + badge("Trajets entre les villes", 0, 430, 380)

# ---------------------------------------------------------------- phone mockups
def phone(screen, x, y, rot=-6, w=360, h=650):
    return (f'<div class="phone" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;--r:{rot}deg;transform:rotate({rot}deg)">'
            f'<div class="notch"></div><div class="screen">{screen}</div></div>')

def mini_map(h=250, label_a="Départ", label_b="Arrivée"):
    roads = "".join(f'<path d="{d}" stroke="rgba(255,255,255,.10)" stroke-width="{w}" fill="none"/>' for d, w in (
        ("M-10 60 L420 20", 10), ("M-10 180 L420 140", 14), ("M80 -10 L120 300", 10), ("M260 -10 L300 300", 8), ("M-10 250 L420 230", 6)))
    return (f'<svg width="100%" height="{h}" viewBox="0 0 400 {h}" preserveAspectRatio="xMidYMid slice" class="mm">'
            f'<rect width="400" height="{h}" fill="#0c2446"/>{roads}'
            f'<path d="M70 200 C150 190 170 90 320 70" stroke="{MINT}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<circle cx="70" cy="200" r="12" fill="#fff"/><circle cx="70" cy="200" r="6" fill="{TEAL}"/>'
            f'<path d="M320 44a16 16 0 0116 16c0 12-16 26-16 26s-16-14-16-26a16 16 0 0116-16z" fill="{MINT}"/><circle cx="320" cy="60" r="6" fill="{NAVY}"/>'
            f'</svg>')

def taxi_screen(items):
    vehicles = ["Luxe", "ComfortX", "4x4", "Berline", "Van"]
    rows = "".join(
        f'<div class="vrow{" sel" if i == 1 else ""}"><span class="vic">{icon("car", 36, NAVY if i == 1 else MINT, 6)}</span>'
        f'<span class="vn">{n}</span><span class="vp">{"Prix affiché" if i == 1 else ""}</span></div>' for i, n in enumerate(vehicles))
    return (f'<div class="sb"><span>COVO</span><span>●●●</span></div>{mini_map(150)}'
            f'<div class="sheet"><div class="grab"></div><div class="sh">Choisissez votre véhicule</div>{rows}'
            f'<div class="btn">Réserver</div></div>')

def scene_taxi(v):
    items = v.get("items") or ["Prix affiché avant de réserver", "5 types de véhicules"]
    items = [i for i in items if "Luxe" not in i][:2] or ["Prix affiché avant de réserver"]
    html = phone(taxi_screen(items), 520, 0, rot=-5)
    for k, t in enumerate(items):
        html += badge(t, 0, 150 + k * 190, 500)
    return html

def driver_screen():
    return (f'<div class="sb"><span>CoVo Pro</span><span class="online">● En ligne</span></div>{mini_map(250)}'
            f'<div class="sheet"><div class="grab"></div><div class="sh">Nouvelle course</div>'
            f'<div class="trip"><div><i class="d1"></i>Point de départ</div><div class="vl"></div><div><i class="d2"></i>Destination</div></div>'
            f'<div class="fare"><span>Prix de la course</span><b>Affiché ✓</b></div>'
            f'<div class="btns"><span class="no">Refuser</span><span class="yes">Accepter</span></div></div>')

def scene_driver(v):
    items = (v.get("items") or ["Aucun solde exigé", "Prix affiché avant d'accepter", "Gagnez plus à chaque course"])[:3]
    html = phone(driver_screen(), 540, 0, rot=5)
    for k, t in enumerate(items):
        html += badge(t, 0, 90 + k * 180, 520)
    return html

# ---------------------------------------------------------------- isometric parcel / gift
def iso_box(gift=False, scale=1.0):
    ribbon = ""
    if gift:
        r = MINT
        ribbon = (f'<line x1="95" y1="62.5" x2="225" y2="127.5" stroke="{r}" stroke-width="20"/>'
                  f'<line x1="225" y1="62.5" x2="95" y2="127.5" stroke="{r}" stroke-width="20"/>'
                  f'<line x1="225" y1="127.5" x2="225" y2="267.5" stroke="#3fc9ad" stroke-width="20"/>'
                  f'<line x1="95" y1="127.5" x2="95" y2="267.5" stroke="#4fdcbf" stroke-width="20"/>'
                  f'<path d="M160 92c-34-46-86-34-58-8 14 12 44 10 58 8zM160 92c34-46 86-34 58-8-14 12-44 10-58 8z" fill="none" stroke="{r}" stroke-width="11" stroke-linejoin="round"/>'
                  f'<circle cx="160" cy="92" r="12" fill="{r}"/>')
    else:
        ribbon = (f'<polygon points="114,76 134,66 214,106 194,116" fill="rgba(255,255,255,.55)"/>'
                  f'<polygon points="194,116 214,106 214,150 194,160" fill="rgba(255,255,255,.35)"/>')
    return (f'<svg width="{320*scale:.0f}" height="{330*scale:.0f}" viewBox="0 0 320 330">'
            f'<ellipse cx="160" cy="300" rx="140" ry="26" fill="#000" opacity=".35"/>'
            f'<polygon points="160,30 290,95 160,160 30,95" fill="url(#top)"/>'
            f'<polygon points="30,95 160,160 160,300 30,235" fill="url(#left)"/>'
            f'<polygon points="160,160 290,95 290,235 160,300" fill="url(#right)"/>'
            f'<polyline points="30,95 160,160 290,95" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="2"/>'
            f'{ribbon}'
            f'<defs><linearGradient id="top" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9c48f"/><stop offset="1" stop-color="#d6a96b"/></linearGradient>'
            f'<linearGradient id="left" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c8955a"/><stop offset="1" stop-color="#a87640"/></linearGradient>'
            f'<linearGradient id="right" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b07d45"/><stop offset="1" stop-color="#8a5f31"/></linearGradient></defs></svg>')

def tracking_card(steps, x, y, w=470):
    rows = ""
    for i, s in enumerate(steps):
        state = "done" if i == 0 else ("live" if i == 1 else "todo")
        mark = icon("check", 30, NAVY, 7) if state == "done" else (icon("scooter", 34, NAVY, 5) if state == "live" else "")
        rows += (f'<div class="st {state}"><span class="sd">{mark}</span><span class="stx">{s}</span>'
                 f'{"<span class=lv>En direct</span>" if state == "live" else ""}</div>')
    return (f'<div class="track" style="left:{x}px;top:{y}px;width:{w}px"><div class="th">'
            f'<span>Suivi de livraison</span><span class="dotlive">●</span></div>{rows}</div>')

def scene_delivery(v, gift=False):
    steps = (v.get("items") or ["Colis récupéré", "En route vers votre destinataire", "Livré"])[:3]
    while len(steps) < 3:
        steps.append(["Colis récupéré", "En route", "Livré"][len(steps)])
    return (f'<div class="halo" style="left:-40px;top:40px"></div><div class="floaty" style="position:absolute;left:-10px;top:60px">{iso_box(gift, 1.25)}</div>'
            + tracking_card(steps, 430, 70, 482))

def scene_business(v):
    items = (v.get("items") or ["Livreurs fiables", "Suivi en temps réel", "Un conseiller dédié"])[:3]
    statuses = [("Récupérée", "s1"), ("En route", "s2"), ("Livrée", "s3"), ("En route", "s2")]
    rows = "".join(f'<div class="orow"><span class="oic">{icon("box", 34, MINT, 5)}</span><span class="on">Commande client</span>'
                   f'<span class="os {c}">{t}</span></div>' for t, c in statuses)
    dash = (f'<div class="dash" style="left:400px;top:20px;width:512px"><div class="dh"><span>Mes livraisons</span>'
            f'<span class="dtag">Aujourd\'hui</span></div>{rows}</div>')
    html = dash
    for k, t in enumerate(items):
        html += badge(t, 0, 70 + k * 165, 420)
    return html

def scene_pmr(v):
    items = (v.get("items") or ["Véhicules adaptés", "Réservation dans l'app"])[:3]
    html = (f'<div class="halo" style="left:430px;top:20px"></div><div class="bigicon" style="left:500px;top:70px">'
            f'{icon("access", 300, MINT, 3)}</div>')
    for k, t in enumerate(items):
        html += badge(t, 0, 80 + k * 165, 460)
    return html

def scene_list(v):
    items = v.get("items", [])[:3]
    rows = "".join(f'<div class="lrow"><span class="lic">{icon(pick_icon(t), 48, NAVY, 5)}</span><span>{t}</span></div>' for t in items)
    return f'<div class="glist">{rows}</div>'

def choose_scene(p):
    if p.get("scene"):
        return p["scene"]
    v, tag = p["visual"], p.get("tag", "").lower()
    if v.get("kind") in ("route", "cities"):
        return "map"
    if "taxi" in tag:
        return "taxi"
    if "livraison" in tag:
        return "gift" if v.get("icon") == "gift" else "delivery"
    if "chauffeur" in tag or "livreur" in tag or "recrut" in tag:
        return "driver"
    if "entreprise" in tag or "vendeur" in tag or "business" in tag:
        return "business"
    if "pmr" in tag or "décembre" in tag or "accessib" in tag:
        return "pmr"
    if v.get("icon") in ("box",):
        return "delivery"
    if v.get("icon") == "phone":
        return "taxi"
    return "list"

STAGE_H = {"map": 600, "taxi": 660, "driver": 660, "business": 480, "pmr": 460, "list": 420, "delivery": 420, "gift": 420}

def scene_html(p):
    s, v = choose_scene(p), p["visual"]
    inner = {"map": scene_map, "taxi": scene_taxi, "driver": scene_driver, "business": scene_business, "pmr": scene_pmr,
            "list": scene_list, "delivery": scene_delivery, "gift": lambda v: scene_delivery(v, True)}[s](v)
    return f'<div class="stage" style="height:{STAGE_H[s]}px">{inner}</div>'

# ---------------------------------------------------------------- page
NOISE = base64.b64encode(b'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .5 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>''').decode()

CSS = INTER + f"""
@font-face{{font-family:SG;font-weight:500;src:url(data:font/woff2;base64,{SG5})}}
@font-face{{font-family:SG;font-weight:700;src:url(data:font/woff2;base64,{SG7})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;position:relative;
 background:radial-gradient(120% 70% at 100% 100%,rgba(28,163,148,.55),rgba(28,163,148,0) 60%),
            radial-gradient(80% 50% at 0% 0%,rgba(22,64,106,.9),rgba(22,64,106,0) 70%),
            linear-gradient(170deg,#06102a 0%,#0B1B3C 50%,#0d3a52 100%)}}
.grain{{position:absolute;inset:0;background:url(data:image/svg+xml;base64,{NOISE});opacity:.06;mix-blend-mode:overlay}}
.beam{{position:absolute;width:1400px;height:260px;left:-200px;top:520px;transform:rotate(-24deg);
 background:linear-gradient(90deg,rgba(94,234,204,0),rgba(94,234,204,.07),rgba(94,234,204,0))}}
.rings{{position:absolute;right:-260px;top:-260px;width:760px;height:760px;border-radius:50%;
 border:2px solid rgba(94,234,204,.12);box-shadow:0 0 0 90px rgba(94,234,204,.025),0 0 0 180px rgba(94,234,204,.02)}}
.wrap{{position:absolute;inset:0;padding:72px 84px 70px;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top img{{height:66px}}
.tag{{font:600 22px Inter;letter-spacing:.16em;text-transform:uppercase;color:{NAVY};background:{MINT};
 padding:12px 22px;border-radius:40px;box-shadow:0 10px 30px rgba(94,234,204,.25)}}
h1{{font-family:SG;font-weight:700;font-size:80px;line-height:1.02;letter-spacing:-.025em;margin-top:58px;text-wrap:balance}}
h1 em{{font-style:normal;background:linear-gradient(90deg,{MINT},#b5fff0);-webkit-background-clip:text;color:transparent}}
.sub{{font-size:31px;line-height:1.38;color:rgba(255,255,255,.82);margin-top:22px;max-width:900px}}
.mid{{position:relative;flex:1;margin-top:20px;display:flex;align-items:center;justify-content:center;min-height:0}}
.stage{{position:relative;width:912px;flex:none;transform-origin:center center}}
.foot{{display:flex;justify-content:space-between;align-items:center;padding-top:26px}}
.cta{{font:700 32px SG;background:#fff;color:{NAVY};padding:20px 34px;border-radius:50px;box-shadow:0 14px 40px rgba(0,0,0,.35)}}
.pay{{font:500 24px Inter;color:rgba(255,255,255,.78);text-align:right;line-height:1.4}}
.pay b{{color:#fff;font-weight:700}}
/* badges */
.badge{{position:absolute;display:flex;align-items:center;gap:18px;padding:20px 26px 20px 20px;border-radius:26px;
 background:rgba(255,255,255,.10);border:1.5px solid rgba(255,255,255,.22);backdrop-filter:blur(14px);
 box-shadow:0 24px 50px rgba(0,0,0,.35);font:600 30px Inter;line-height:1.2}}
.bi{{flex:none;width:64px;height:64px;border-radius:18px;background:linear-gradient(135deg,{MINT},{TEAL});display:flex;align-items:center;justify-content:center}}
/* map */
.mapsvg{{position:absolute;left:0;top:0}}
.city{{font:700 30px SG;fill:#fff;paint-order:stroke;stroke:#0B1B3C;stroke-width:8px}}
.ticket{{position:absolute;width:420px;background:#fff;color:{NAVY};border-radius:26px;padding:24px 30px;box-shadow:0 30px 60px rgba(0,0,0,.45)}}
.ticket .tl{{font:600 22px Inter;color:#0F5C68;letter-spacing:.02em}}
.ticket .tp{{display:flex;align-items:baseline;gap:10px;margin-top:6px}}
.ticket .tp b{{font:700 58px SG;letter-spacing:-.02em}} .ticket .tp small{{font:600 26px Inter;color:#0F5C68}}
.tear{{position:absolute;left:-14px;top:50%;width:28px;height:28px;border-radius:50%;background:#0d2c4c}}
/* phone */
.phone{{position:absolute;border-radius:58px;background:#0a0f1d;padding:14px;border:2px solid rgba(255,255,255,.18);
 box-shadow:0 50px 90px rgba(0,0,0,.55),inset 0 0 0 6px #1b2234}}
.notch{{position:absolute;left:50%;top:22px;width:110px;height:30px;margin-left:-55px;background:#0a0f1d;border-radius:20px;z-index:3}}
.screen{{position:relative;width:100%;height:100%;border-radius:46px;overflow:hidden;background:#0B1B3C}}
.sb{{display:flex;justify-content:space-between;padding:24px 30px 12px;font:700 20px SG;color:#fff;position:absolute;top:0;left:0;right:0;z-index:2}}
.online{{color:{MINT};font:600 18px Inter}}
.mm{{display:block}}
.sheet{{position:absolute;left:0;right:0;bottom:0;background:#fff;color:{NAVY};border-radius:34px 34px 0 0;padding:16px 22px 24px}}
.grab{{width:60px;height:6px;border-radius:4px;background:#d5dce6;margin:0 auto 14px}}
.sh{{font:700 24px SG;margin-bottom:12px}}
.vrow{{display:flex;align-items:center;gap:14px;padding:8px 14px;border-radius:18px;margin-bottom:6px;font:600 21px Inter}}
.vrow .vic{{width:48px;height:40px;border-radius:12px;background:#eef3f7;display:flex;align-items:center;justify-content:center}}
.vrow.sel{{background:{NAVY};color:#fff}} .vrow.sel .vic{{background:{MINT}}}
.vn{{flex:1}} .vp{{font:600 16px Inter;color:{MINT}}}
.btn{{margin-top:10px;background:linear-gradient(90deg,#0F5C68,{TEAL});color:#fff;text-align:center;font:700 24px SG;padding:18px;border-radius:18px}}
.trip{{background:#f2f6f9;border-radius:18px;padding:16px 18px;font:600 20px Inter;color:#33415c}}
.trip i{{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:12px}}
.trip .d1{{background:{TEAL}}} .trip .d2{{background:{NAVY}}} .trip .vl{{height:22px;border-left:3px dotted #b4c0cf;margin:4px 0 4px 6px}}
.fare{{display:flex;justify-content:space-between;align-items:center;margin:14px 2px;font:600 20px Inter;color:#33415c}}
.fare b{{font:700 24px SG;color:#0F5C68}}
.btns{{display:flex;gap:12px}} .btns span{{flex:1;text-align:center;padding:16px;border-radius:16px;font:700 22px SG}}
.btns .no{{background:#eef3f7;color:#33415c}} .btns .yes{{background:linear-gradient(90deg,#0F5C68,{TEAL});color:#fff}}
/* delivery */
.halo{{position:absolute;width:480px;height:480px;border-radius:50%;background:radial-gradient(circle,rgba(94,234,204,.35),rgba(94,234,204,0) 65%)}}
.track{{position:absolute;background:#fff;color:{NAVY};border-radius:30px;padding:26px 28px;box-shadow:0 40px 80px rgba(0,0,0,.45)}}
.th{{display:flex;justify-content:space-between;font:700 26px SG;margin-bottom:16px}} .dotlive{{color:{TEAL}}}
.st{{position:relative;display:flex;align-items:center;gap:16px;padding:14px 0;font:600 23px Inter;line-height:1.25}}
.st:not(:last-child):after{{content:"";position:absolute;left:25px;top:62px;height:30px;border-left:4px solid #dbe4ec}}
.st.done:after{{border-color:{TEAL}!important}}
.sd{{flex:none;width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#eef3f7}}
.done .sd{{background:{MINT}}} .live .sd{{background:{MINT};box-shadow:0 0 0 8px rgba(94,234,204,.3)}}
.todo .stx{{color:#8a97aa}} .stx{{flex:1}}
.lv{{font:700 16px Inter;color:#fff;background:{TEAL};padding:6px 12px;border-radius:20px}}
/* business */
.dash{{position:absolute;background:#fff;color:{NAVY};border-radius:30px;padding:26px;box-shadow:0 40px 80px rgba(0,0,0,.45)}}
.dh{{display:flex;justify-content:space-between;align-items:center;font:700 28px SG;margin-bottom:12px}}
.dtag{{font:600 18px Inter;background:#eef3f7;padding:8px 14px;border-radius:14px;color:#33415c}}
.orow{{display:flex;align-items:center;gap:16px;padding:16px 4px;border-top:1.5px solid #edf1f5;font:600 22px Inter}}
.oic{{width:56px;height:56px;border-radius:16px;background:{NAVY};display:flex;align-items:center;justify-content:center}}
.on{{flex:1}} .os{{font:700 18px Inter;padding:8px 14px;border-radius:14px}}
.s1{{background:#fff1d6;color:#9a6a12}} .s2{{background:#d8f8f1;color:#0F5C68}} .s3{{background:{NAVY};color:{MINT}}}
.bigicon{{position:absolute;width:360px;height:360px;border-radius:50%;display:flex;align-items:center;justify-content:center;
 background:rgba(255,255,255,.06);border:1.5px solid rgba(255,255,255,.2);box-shadow:0 0 0 30px rgba(94,234,204,.05)}}
/* list */
.glist{{position:absolute;inset:40px 0 auto 0;display:flex;flex-direction:column;gap:22px}}
.lrow{{display:flex;align-items:center;gap:24px;padding:26px 30px;border-radius:28px;background:rgba(255,255,255,.08);
 border:1.5px solid rgba(255,255,255,.18);font:600 34px Inter;box-shadow:0 20px 40px rgba(0,0,0,.25)}}
.lic{{flex:none;width:76px;height:76px;border-radius:22px;background:linear-gradient(135deg,{MINT},{TEAL});display:flex;align-items:center;justify-content:center}}
"""


VIDEO_CSS = """
body.video{height:1920px}
body.video .wrap{padding:190px 150px 400px 84px}
body.video h1{font-size:84px}
@keyframes up{from{opacity:0;transform:translateY(50px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{0%{opacity:0;transform:scale(.6)}70%{opacity:1;transform:scale(1.06)}100%{opacity:1;transform:scale(1)}}
@keyframes slide{from{opacity:0;transform:translateX(300px) rotate(var(--r))}to{opacity:1;transform:rotate(var(--r))}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-16px)}}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}
@keyframes glow{0%,100%{opacity:.7;transform:scale(1)}50%{opacity:1;transform:scale(1.08)}}
@keyframes drift{from{transform:rotate(-24deg) translateX(-260px)}to{transform:rotate(-24deg) translateX(260px)}}
@keyframes spin{to{transform:rotate(360deg)}}
body.video .top{animation:fade .6s both}
body.video h1{animation:up .8s .3s both}
body.video .sub{animation:up .8s .7s both}
body.video .mapsvg{animation:fade .8s 1.0s both}
body.video .route-draw{stroke-dasharray:1;animation:draw 1.4s 1.7s both ease-in-out}
body.video .route-glow{animation:fade .6s 2.9s both}
body.video .car{animation:fade .4s 3.0s both}
body.video .pin{animation:fade .5s both}
body.video .phone{animation:slide 1s 1.0s both cubic-bezier(.2,.8,.2,1)}
body.video .track,body.video .dash,body.video .ticket,body.video .glist,body.video .bigicon{animation:up .9s 1.1s both}
body.video .st,body.video .orow,body.video .vrow,body.video .lrow{animation:up .5s both}
body.video .badge{animation:pop .6s both}
body.video .floaty{animation:up .8s 1.0s both,float 3s 2s ease-in-out infinite}
body.video .halo{animation:glow 3s ease-in-out infinite}
body.video .foot{animation:up .8s 3.6s both}
body.video .cta{animation:pulse 1.6s 4.6s ease-in-out infinite}
body.video .rings{animation:spin 80s linear infinite}
body.video .beam{animation:drift 9s linear both}
"""

STAGGER_JS = """
const stg=(sel,start,step)=>document.querySelectorAll(sel).forEach((e,i)=>e.style.animationDelay=(start+step*i)+'s');
stg('.pin',1.3,.25);stg('.badge',2.2,.45);stg('.st',1.9,.5);stg('.orow',1.8,.3);stg('.vrow',1.9,.15);stg('.lrow',1.4,.4);
"""

def nb(s):
    # French typography: keep ':' '?' '!' ';' attached to the previous word
    for c in ":?!;":
        s = s.replace(" " + c, "&nbsp;" + c)
    return s

def page(p, video=False):
    p = {**p, "headline": nb(p["headline"]), "sub": nb(p["sub"])}
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{VIDEO_CSS if video else ""}</style></head><body class="{"video" if video else ""}">
<div class="beam"></div><div class="rings"></div><div class="grain"></div>
<div class="wrap">
 <div class="top"><img src="data:image/png;base64,{LOGO}"><span class="tag">{p["tag"]}</span></div>
 <h1>{p["headline"]}</h1>
 <p class="sub">{p["sub"]}</p>
 <div class="mid">{scene_html(p)}</div>
 <div class="foot"><span class="cta">{p.get("cta","Téléchargez l'app COVO")}</span>
  <span class="pay">{p.get("footnote","Réservez sur<br><b>covoride.com</b>")}</span></div>
</div><script>
const m=document.querySelector('.mid'),st=document.querySelector('.stage');
const k=Math.min(1,(m.clientHeight-10)/st.offsetHeight,m.clientWidth/st.offsetWidth);st.style.transform='scale('+k+')';
{STAGGER_JS if video else ""}</script></body></html>"""

FPS, DURATION = 30, 9.0

def render_video(pg, p, out):
    """9:16 animated MP4 for TikTok: deterministic frames (animations seeked, not played) + synthesized music."""
    import subprocess, tempfile
    sys.path.insert(0, str(ROOT / "tools"))
    from music import make_track
    pg = pg.context.browser.new_page(); pg.set_viewport_size({"width": 1080, "height": 1920})
    pg.set_content(page(p, video=True)); pg.wait_for_timeout(400)
    with tempfile.TemporaryDirectory() as tmp:
        n = int(FPS * DURATION)
        for i in range(n):
            pg.evaluate("t => document.getAnimations().forEach(a => { a.pause(); a.currentTime = t; })", i * 1000 / FPS)
            pg.screenshot(path=f"{tmp}/{i:04d}.jpg", type="jpeg", quality=90)
        wav = f"{tmp}/music.wav"; make_track(wav, DURATION, seed=sum(map(ord, p["id"])))
        f = out / f'{p["id"]}.mp4'
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%04d.jpg", "-i", wav,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(f)], check=True)
    pg.close(); print(f)

def main(src, outdir, video=False):
    posts = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for p in posts:
            sq = p.get("size") == "square"
            pg.set_viewport_size({"width": 1080, "height": 1080 if sq else 1350})
            html = page(p)
            if sq:  # 1:1 variant (Instagram + Facebook accept it)
                html = html.replace("</head>", "<style>body{height:1080px}.wrap{padding:52px 84px 50px}h1{font-size:66px;margin-top:30px}.sub{font-size:27px;margin-top:14px}.mid{margin-top:8px}.foot{padding-top:14px}.cta{font-size:28px;padding:16px 30px}</style></head>", 1)
            pg.set_content(html); pg.wait_for_timeout(300)
            f = out / f'{p["id"]}.jpg'  # JPEG: TikTok photo posts reject PNG
            pg.screenshot(path=str(f), type="jpeg", quality=92); print(f)
            if video:
                render_video(pg, p, pathlib.Path(str(out).replace("images", "videos")) if "images" in str(out) else out)
        b.close()

if __name__ == "__main__":
    # python3 tools/render.py posts/<week>.json images [--video]   (videos go to videos/ when outdir is images/)
    main(sys.argv[1], sys.argv[2], video="--video" in sys.argv)
