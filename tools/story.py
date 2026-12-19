"""COVO "story" videos (9:16, 1080x1920): the house style of the owner's animated brand videos (Dec 2026).

Structure: hook text scene (dark navy) → tension / problem → real app recording with a short header →
benefit line → end card (logo, tagline white + mint, white CTA pill). 15–25 s, Space Grotesk, line-art icons.

Usage:  python3 tools/story.py stories/<id>.json videos/<id>.mp4

Spec:
{
  "audience": "client" | "partner",          # sets the default end-card CTA
  "format": "reel" | "feed" | "square",      # 9:16 (default), 4:5 or 1:1
  "music_seed": 3,
  "scenes": [
    {"type": "text", "bg": "dark", "kicker": "POV", "title": "Ta cliente attend sa commande <em>depuis ce matin…</em>",
     "icon": "clock", "note": "Et toi, tu cherches encore un livreur.", "dur": 3.2},
    {"type": "app", "clip": "livraison_commander", "kicker": "MAINTENANT", "title": "Tu commandes en <em>quelques clics</em>"},
    {"type": "text", "bg": "brand", "title": "Toi, tu vends.<br><em>CoVo livre.</em>", "icon": "box", "dur": 2.6},
    {"type": "end", "line1": "Ta 1re livraison ?", "line2": "Code MYFIRST"}
  ]
}
text scene: bg "dark" (hooks) or "brand" (gradient); optional kicker (pill), title (<em> = mint), icon, note, dur.
  icons: clock, car, moto, van, 4x4, box, phone, toggle, route (route needs "route": ["Dakar","Thiès","Saint-Louis"]),
         check (with "checks": ["…","…"] shows a checklist instead of an icon), none
app scene with a NEW-DESIGN screenshot: "shot": name in assets/app-screens-v2/clean (see tools/mask_screens.py), optional "pan": [0..1, 0..1]
  (start/end vertical position, default [0, 0.25]), "dur" (default 3.2). Use "shot" instead of "clip".
app scene: clip = key of CLIPS below (real app screen recordings cut from the brand videos), title, optional kicker, optional dur (≤ clip length).
end scene: line1 (white), line2 (mint), optional cta / sub (defaults depend on audience).
Rules from PLAYBOOK.md apply: no prices, no payment methods, French "tu" voice like the brand videos.
"""
import base64, json, pathlib, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H, FPS, XF = 1080, 1920, 30, 0.3
B = "videos/brand/"
# Real app recordings inside the owner's brand videos: (file, start, end). Header area (top ~360 px) is covered by our own header.
CLIPS = {
    "covoiturage_reserver": (B + "CoVo_Reel1_Covoiturage_Fetes.mp4", 7.0, 13.6),     # trajet → date → départs → place réservée
    "livraison_commander": (B + "CoVo_Reel2_Livraison_POV.mp4", 8.2, 11.8),          # services moto/voiture → formulaire collecte/destinataire
    "taxi_reserver": (B + "CoVo_Reel3_Taxi_Vehicules.mp4", 15.2, 19.6),              # où allons-nous → type de véhicule → demande envoyée
    "livreur_app": (B + "CoVo_Partenaires_Livraison_Moto_Voiture.mp4", 7.6, 13.0),   # CoVo Pro livreur: en ligne, mes livraisons
    "chauffeur_course": (B + "CoVo_Partenaires_Taxi.mp4", 7.4, 12.2),                # nouvelle course → tarif (flouté) → course acceptée
    "voyage_creer": (B + "CoVo_Partenaires_Voyage.mp4", 9.3, 16.4),                  # créer un voyage, plan de sièges
    "voyage_bagages": (B + "CoVo_Partenaires_Voyage.mp4", 16.4, 21.0),               # bagages autorisés → voyage publié
}
HEADER_H = 360
# Output formats. "reel" = 9:16 (TikTok, Reels); "feed" = 4:5 and "square" = 1:1 for Facebook/Instagram feed video posts.
# hb = header band height on app scenes; the app recording is cropped from y=360 of the source and placed under it.
FORMATS = {"reel": {"h": 1920, "hb": 360}, "feed": {"h": 1350, "hb": 250}, "square": {"h": 1080, "hb": 210}}
FMT_CSS = {
 "reel": "",
 "feed": """body{height:1350px}.wrap{padding-top:150px}h1{font-size:72px}.kicker{margin-bottom:30px}.icon{margin-top:60px;zoom:.85}
  .note{margin-top:50px;font-size:36px}.checks{margin-top:60px}.end img{height:150px;margin-bottom:70px}.end .cta{margin-top:70px}
  .end .spacer{height:60px}.hdr{height:290px;padding-top:56px;background:linear-gradient(180deg,#071c6b 0%,#0a2470 86%,rgba(10,36,112,0) 100%)}
  .hdr h1{font-size:56px}.hdr .kicker{margin-bottom:16px}""",
 "square": """body{height:1080px}.wrap{padding-top:90px}h1{font-size:62px}.kicker{margin-bottom:24px;font-size:26px}.icon{margin-top:36px;zoom:.68}
  .note{margin-top:30px;font-size:32px}.checks{margin-top:40px}.checks div{font-size:38px}.end img{height:120px;margin-bottom:50px}
  .end .l1,.end .l2{font-size:54px}.end .cta{margin-top:50px;font-size:40px;padding:24px 50px}.end .sub{margin-top:24px}.end .spacer{height:20px}
  .hdr{height:250px;padding-top:44px;background:linear-gradient(180deg,#071c6b 0%,#0a2470 84%,rgba(10,36,112,0) 100%)}
  .hdr h1{font-size:50px}.hdr .kicker{margin-bottom:12px;font-size:22px}""",
}
END_DEFAULTS = {"client": ("Télécharge CoVo", "Disponible sur Android et iOS"),
                "partner": ("Télécharge l'app et inscris-toi", "Application CoVo Pro · Android et iOS")}

b64 = lambda p: base64.b64encode((ROOT / p).read_bytes()).decode()
LOGO = b64("assets/logo_white.png")
FONTS = (f"@font-face{{font-family:SG;font-weight:700;src:url(data:font/woff2;base64,{b64('assets/fonts/space-grotesk-latin-700-normal.woff2')})}}"
         f"@font-face{{font-family:SG;font-weight:500;src:url(data:font/woff2;base64,{b64('assets/fonts/space-grotesk-latin-500-normal.woff2')})}}"
         + "".join(f"@font-face{{font-family:Inter;font-weight:{w};src:url(data:font/woff2;base64,{b64(f'assets/fonts/inter-latin-{w}-normal.woff2')})}}" for w in (500, 600, 700)))

BG = {"dark": "radial-gradient(70% 40% at 50% 28%,#1d3e6c 0%,rgba(29,62,108,0) 70%),linear-gradient(180deg,#09163f 0%,#060f36 60%,#040a2a 100%)",
      "brand": "linear-gradient(180deg,#071c6b 0%,#0b2c73 25%,#10447a 50%,#236f81 78%,#328d88 100%)"}

S = 'fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
 "clock": f'<svg viewBox="0 0 200 200" width="260"><circle cx="100" cy="100" r="80" {S}/><path class="hand" d="M100 100 L100 52" {S}/><path d="M100 100 L62 82" fill="none" stroke="#5EEACC" stroke-width="7" stroke-linecap="round"/><circle cx="100" cy="100" r="7" fill="#fff"/></svg>',
 "car": '<svg viewBox="0 0 300 120" width="380"><path d="M30 80 Q30 62 50 58 L95 52 Q120 26 160 24 L205 26 Q232 30 250 52 L272 58 Q285 62 285 80 L285 92 L30 92Z" fill="#fff"/><path d="M110 52 Q130 34 158 33 L196 34 Q214 38 228 52Z" fill="#0b2c73"/><circle cx="85" cy="94" r="20" fill="#0b1b3c" stroke="#fff" stroke-width="8"/><circle cx="230" cy="94" r="20" fill="#0b1b3c" stroke="#fff" stroke-width="8"/></svg>',
 "van": '<svg viewBox="0 0 300 130" width="400"><path d="M20 30 Q20 18 34 18 L230 18 Q258 20 272 50 L284 72 L284 100 L20 100Z" fill="#fff"/><g fill="#0b2c73"><rect x="40" y="30" width="48" height="30" rx="4"/><rect x="98" y="30" width="48" height="30" rx="4"/><rect x="156" y="30" width="48" height="30" rx="4"/><path d="M214 30 L240 30 Q256 34 264 58 L214 58Z"/></g><circle cx="78" cy="102" r="20" fill="#0b1b3c" stroke="#fff" stroke-width="8"/><circle cx="232" cy="102" r="20" fill="#0b1b3c" stroke="#fff" stroke-width="8"/></svg>',
 "4x4": '<svg viewBox="0 0 300 140" width="380"><rect x="70" y="14" width="150" height="8" rx="4" fill="#fff"/><path d="M28 70 L52 34 Q58 28 70 28 L210 28 Q222 28 230 38 L256 68 L282 74 L282 108 L28 108Z" fill="#fff"/><g fill="#0b2c73"><path d="M70 40 L120 40 L120 66 L54 66Z"/><rect x="130" y="40" width="54" height="26"/><path d="M194 40 L218 40 L238 66 L194 66Z"/></g><circle cx="80" cy="110" r="24" fill="#0b1b3c" stroke="#fff" stroke-width="9"/><circle cx="230" cy="110" r="24" fill="#0b1b3c" stroke="#fff" stroke-width="9"/></svg>',
 "moto": '<svg viewBox="0 0 280 170" width="340"><circle cx="62" cy="128" r="30" fill="#0b1b3c" stroke="#fff" stroke-width="9"/><circle cx="222" cy="128" r="30" fill="#0b1b3c" stroke="#fff" stroke-width="9"/><path d="M34 112 Q40 84 78 82 L146 82 L160 106 L196 106 L176 52 L160 52 L160 38 L196 38 L222 118 L206 124 Q196 110 176 112 L104 118 Q90 100 62 102 Z" fill="#fff"/><rect x="74" y="64" width="62" height="16" rx="8" fill="#5EEACC"/></svg>',
 "box": '<svg viewBox="0 0 200 200" width="230"><polygon points="100,30 175,65 100,100 25,65" fill="#e9c48f"/><polygon points="25,65 100,100 100,180 25,145" fill="#c8955a"/><polygon points="100,100 175,65 175,145 100,180" fill="#a87640"/><polygon points="62,48 136,83 136,108 122,114 122,90 48,55" fill="rgba(255,255,255,.45)"/></svg>',
 "phone": f'<svg viewBox="0 0 200 200" width="230"><rect x="58" y="20" width="84" height="160" rx="16" {S}/><path d="M88 160 L112 160" {S}/></svg>',
 "toggle": '<div class="toggle"><span></span></div><div class="tlabel">En ligne</div>',
}

def route_svg(cities):
    pts = [(120, 760), (330, 520), (430, 120)][-len(cities):] if len(cities) <= 3 else [(120, 760), (300, 560), (400, 300), (440, 120)]
    d = f"M{pts[0][0]} {pts[0][1]} " + " ".join(f"Q{(a[0]+b[0])/2 + 60} {(a[1]+b[1])/2 + 40} {b[0]} {b[1]}" for a, b in zip(pts, pts[1:]))
    labels = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="#fff"/><text x="{x + (-24 if i == 0 else 26)}" y="{y + 10}" text-anchor="{"end" if i == 0 else "start"}" class="rl">{c}</text>'
                     for i, ((x, y), c) in enumerate(zip(pts, cities)))
    return (f'<svg viewBox="0 0 560 860" width="560" class="route"><path d="{d}" fill="none" stroke="#5EEACC" stroke-width="7" stroke-linecap="round" pathLength="1" class="rpath"/>'
            f'{labels}<circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="20" fill="#fff" class="rdot"/></svg>')

CSS = FONTS + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;color:#fff;font-family:Inter,sans-serif;position:relative}
.wrap{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;padding:300px 90px 0;text-align:center}
.kicker{font:700 30px Inter;letter-spacing:.16em;text-transform:uppercase;color:#5EEACC;border:2.5px solid rgba(94,234,204,.6);
 background:rgba(94,234,204,.12);padding:12px 26px;border-radius:40px;margin-bottom:44px}
h1{font:700 84px/1.12 SG;letter-spacing:-.01em;text-wrap:balance}
h1 em{font-style:normal;color:#5EEACC}
.icon{margin-top:110px;display:flex;flex-direction:column;align-items:center}
.note{margin-top:90px;font:600 40px/1.35 Inter;color:rgba(255,255,255,.92);max-width:860px}
.checks{margin-top:110px;display:flex;flex-direction:column;gap:34px;text-align:left}
.checks div{display:flex;align-items:center;gap:26px;font:600 44px Inter}
.checks i{flex:none;width:58px;height:58px;border-radius:50%;background:#5EEACC;display:flex;align-items:center;justify-content:center}
.toggle{width:250px;height:130px;border-radius:70px;background:#2fb8a0;position:relative}
.toggle span{position:absolute;top:14px;left:134px;width:102px;height:102px;border-radius:50%;background:#fff}
.tlabel{margin-top:34px;font:700 50px SG;color:#5EEACC}
.rl{font:700 34px SG;fill:#fff}
.route{overflow:visible}
/* end card */
.end .wrap{padding-top:0;justify-content:center}
.end img{height:190px;margin-bottom:110px}
.end .l1{font:700 64px/1.2 SG} .end .l2{font:700 64px/1.2 SG;color:#5EEACC}
.end .cta{margin-top:110px;background:#fff;color:#0a1d5c;font:700 46px SG;padding:30px 60px;border-radius:70px}
.end .sub{margin-top:40px;font:500 30px Inter;color:rgba(255,255,255,.85)}
.end .spacer{height:180px}
/* header for app scenes */
.hdr{position:absolute;left:0;top:0;width:1080px;height:420px;padding-top:120px;display:flex;flex-direction:column;align-items:center;
 background:linear-gradient(180deg,#071c6b 0%,#0a2470 78%,rgba(10,36,112,0) 100%)}
.hdr .kicker{font-size:24px;padding:8px 20px;margin-bottom:20px}
.hdr h1{font-size:62px}
@keyframes up{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(.6)}70%{opacity:1;transform:scale(1.06)}100%{opacity:1;transform:scale(1)}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes slideknob{from{left:14px}to{left:134px}}
@keyframes tint{from{background:#4a5a7a}to{background:#2fb8a0}}
.anim .kicker{animation:up .5s .1s both}
.anim h1{animation:up .6s .25s both}
.anim .icon{animation:pop .6s .7s both}
.anim .note{animation:up .6s 1.3s both}
.anim .checks div{animation:up .5s both}
.anim .hand{transform-origin:100px 100px;animation:spin 2.4s .8s linear infinite}
.anim .rpath{stroke-dasharray:1;animation:draw 1.6s .8s both ease-in-out}
.anim .rdot{animation:pop .4s 2.3s both;transform-box:fill-box;transform-origin:center}
.anim .toggle{animation:tint .5s 1.1s both}
.anim .toggle span{animation:slideknob .5s 1.1s both}
.anim .tlabel{animation:up .4s 1.5s both}
.end.anim img{animation:pop .7s .1s both}
.end.anim .l1{animation:up .5s .6s both} .end.anim .l2{animation:up .5s .85s both}
.end.anim .cta{animation:pop .5s 1.3s both} .end.anim .sub{animation:up .4s 1.6s both}
"""

def text_scene(sc):
    icon = ""
    if sc.get("checks"):
        icon = '<div class="checks">' + "".join(
            f'<div style="animation-delay:{0.8 + 0.45 * i}s"><i><svg width="34" viewBox="0 0 40 40"><path d="M9 21l8 8 15-16" fill="none" stroke="#0a1d5c" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg></i>{c}</div>'
            for i, c in enumerate(sc["checks"])) + "</div>"
    elif sc.get("icon") == "route":
        icon = f'<div class="icon" style="margin-top:40px">{route_svg(sc["route"])}</div>'
    elif sc.get("icon") and sc["icon"] != "none":
        icon = f'<div class="icon">{ICONS[sc["icon"]]}</div>'
    kicker = f'<div class="kicker">{sc["kicker"]}</div>' if sc.get("kicker") else ""
    note = f'<div class="note">{sc["note"]}</div>' if sc.get("note") else ""
    return f'<body class="anim" style="background:{BG[sc.get("bg", "dark")]}"><div class="wrap">{kicker}<h1>{sc["title"]}</h1>{icon}{note}</div></body>'

def end_scene(sc, audience):
    cta, sub = END_DEFAULTS[audience]
    return (f'<body class="end anim" style="background:{BG["brand"]}"><div class="wrap"><img src="data:image/png;base64,{LOGO}">'
            f'<div class="l1">{sc["line1"]}</div><div class="l2">{sc.get("line2", "")}</div>'
            f'<div class="cta">{sc.get("cta", cta)}</div><div class="sub">{sc.get("sub", sub)}</div><div class="spacer"></div></div></body>')

def header_png(sc, path, pg, fmt="reel"):
    kicker = f'<div class="kicker">{sc["kicker"]}</div>' if sc.get("kicker") else ""
    hh = 420 if fmt == "reel" else FORMATS[fmt]["hb"] + 40
    pg.set_viewport_size({"width": W, "height": hh})
    pg.set_content(f'<html><head><style>{CSS}{FMT_CSS[fmt]}body{{height:{hh}px;background:transparent}}</style></head><body><div class="hdr">{kicker}<h1>{sc["title"]}</h1></div></body></html>')
    pg.wait_for_timeout(200); pg.screenshot(path=path, omit_background=True)

def capture(pg, body, dur, outdir, fmt="reel"):
    pg.set_viewport_size({"width": W, "height": FORMATS[fmt]["h"]})
    pg.set_content(f"<html><head><style>{CSS}{FMT_CSS[fmt]}</style></head>{body}</html>"); pg.wait_for_timeout(300)
    for i in range(int(dur * FPS)):
        pg.evaluate("t => document.getAnimations().forEach(a => { a.pause(); a.currentTime = t; })", i * 1000 / FPS)
        pg.screenshot(path=f"{outdir}/{i:04d}.jpg", type="jpeg", quality=92)

def enc(args, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)

def main(spec_path, out):
    spec = json.loads(pathlib.Path(spec_path).read_text())
    aud = spec.get("audience", "client")
    fmt = spec.get("format", "reel"); h, hb = FORMATS[fmt]["h"], FORMATS[fmt]["hb"]
    sys.path.insert(0, str(ROOT / "tools")); from music import make_track
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        br = pw.chromium.launch()
        parts = []
        for k, sc in enumerate(spec["scenes"]):
            p = f"{tmp}/p{k}.mp4"
            if sc["type"] == "app" and "shot" in sc:
                d = sc.get("dur", 3.2); a, b = sc.get("pan", [0, 0.25]); hh = h - hb
                img = ROOT / "assets/app-screens-v2/clean" / f"{sc['shot']}.png"
                pg = br.new_page(); hp = f"{tmp}/h{k}.png"; header_png(sc, hp, pg, fmt); pg.close()
                ih = round(W * 2532 / 1170); mv = max(ih - hh, 0)
                flt = (f"[0:v]scale={W}:{ih},crop={W}:{hh}:0:'({a}+({b}-{a})*t/{d})*{mv}',pad={W}:{h}:0:{hb}:color=0x071c6b[v];"
                       f"[1:v]format=rgba,fade=in:st=0:d=0.4:alpha=1[h];[v][h]overlay=0:0:shortest=1")
                enc(["-loop", "1", "-framerate", str(FPS), "-t", str(d), "-i", str(img), "-loop", "1", "-i", hp, "-filter_complex", flt, "-t", str(d)], p)
            elif sc["type"] == "app":
                src, s0, s1 = CLIPS[sc["clip"]]
                d = min(sc.get("dur", s1 - s0), s1 - s0)
                pg = br.new_page(); hp = f"{tmp}/h{k}.png"; header_png(sc, hp, pg, fmt); pg.close()
                base = (f"[0:v]scale={W}:{H}[v]" if fmt == "reel" else
                        f"[0:v]scale={W}:{H},crop={W}:{h - hb}:0:360,pad={W}:{h}:0:{hb}:color=0x071c6b[v]")
                enc(["-ss", str(s0), "-t", str(d), "-i", str(ROOT / src), "-loop", "1", "-i", hp,
                     "-filter_complex", f"{base};[1:v]format=rgba,fade=in:st=0:d=0.4:alpha=1[h];[v][h]overlay=0:0:shortest=1"], p)
            else:
                d = sc.get("dur", 3.0 if sc["type"] == "end" else 2.8)
                body = end_scene(sc, aud) if sc["type"] == "end" else text_scene(sc)
                fr = f"{tmp}/f{k}"; pathlib.Path(fr).mkdir()
                pg = br.new_page(); capture(pg, body, d, fr, fmt); pg.close()
                enc(["-framerate", str(FPS), "-i", f"{fr}/%04d.jpg"], p)
            parts.append((p, d))
        br.close()
        ins = sum((["-i", p] for p, _ in parts), [])
        flt, last, off = [], "0:v", 0.0
        for i in range(1, len(parts)):
            off += parts[i - 1][1] - XF
            flt.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]"); last = f"x{i}"
        total = sum(d for _, d in parts) - XF * (len(parts) - 1)
        wav = f"{tmp}/m.wav"; make_track(wav, total, seed=spec.get("music_seed", 1))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", wav, "-filter_complex", ";".join(flt) or "null",
                        "-map", f"[{last}]" if flt else "0:v", "-map", f"{len(parts)}:a", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out, f"{total:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
