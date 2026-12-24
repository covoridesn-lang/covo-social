"""COVO carousels for Facebook / Instagram (4:5 slides, 1080x1350 JPEG), in the story house style.

Usage:  python3 tools/carousel.py carousels/<id>.json images
Writes images/<id>-1.jpg … images/<id>-N.jpg (4–6 slides is ideal; Instagram allows up to 10).

Spec:
{
  "audience": "client" | "partner",
  "slides": [
    {"type": "text", "bg": "dark", "kicker": "Chauffeurs", "title": "Chauffeur de taxi ?<br><em>Roule avec CoVo.</em>", "icon": "car"},
    {"type": "text", "bg": "brand", "title": "Comment ça marche ?", "checks": ["Passe en ligne", "Reçois une demande", "Accepte la course"]},
    {"type": "app", "clip": "chauffeur_course", "t": 3.8, "kicker": "Dans l'app", "title": "Tu vois le prix <em>avant d'accepter</em>"},
    {"type": "frame", "src": "videos/brand/CoVo_Partenaires_Taxi.mp4", "t": 15.0, "crop_y": 285},
    {"type": "end", "line1": "Chauffeurs de taxi", "line2": "Rejoignez CoVo"}
  ]
}
text / end slides: same fields as story.py text and end scenes (rendered in their final, fully animated state).
app slide: still from a CLIPS recording (seconds "t" from the clip start) under a header, like story.py feed app scenes.
frame slide: a frame from any 9:16 video, cropped to 4:5 from "crop_y" (0 keeps the top header; ~285 centres the content).
The first slide is the hook: it must make people swipe. Last slide = end card with the CTA. Rules of PLAYBOOK.md apply.
"""
import json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import story
from playwright.sync_api import sync_playwright

W, H = 1080, 1350
ROOT = story.ROOT

def still(pg, body, path):
    pg.set_viewport_size({"width": W, "height": H})
    pg.set_content(f"<html><head><style>{story.CSS}{story.FMT_CSS['feed']}</style></head>{body}</html>"); pg.wait_for_timeout(300)
    pg.evaluate("() => document.getAnimations().forEach(a => { a.pause(); a.currentTime = 60000; })")
    pg.screenshot(path=path, type="jpeg", quality=93)

def main(spec_path, outdir):
    spec = json.loads(pathlib.Path(spec_path).read_text())
    cid = pathlib.Path(spec_path).stem
    aud = spec.get("audience", "client")
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    hb = story.FORMATS["feed"]["hb"]
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page()
        for i, sl in enumerate(spec["slides"], 1):
            f = str(out / f"{cid}-{i}.jpg")
            if sl["type"] == "text":
                still(pg, story.text_scene(sl), f)
            elif sl["type"] == "end":
                still(pg, story.end_scene(sl, aud), f)
            elif sl["type"] == "app" and "shot" in sl:
                a, b = sl.get("pan", [0, 0.25]); hh = H - hb
                img = ROOT / "assets/app-screens-v2/clean" / f"{sl['shot']}.png"
                hp = f"{tmp}/h{i}.png"; story.header_png(sl, hp, pg, "feed")
                ih = round(W * 2532 / 1170); mv = max(ih - hh, 0); y0 = round(a * mv)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(img), "-i", hp, "-frames:v", "1",
                                "-filter_complex", f"[0:v]scale={W}:{ih},crop={W}:{hh}:0:{y0},pad={W}:{H}:0:{hb}:color=0x071c6b[v];[v][1:v]overlay=0:0",
                                "-q:v", "2", f], check=True)
            elif sl["type"] == "app":
                src, s0, s1 = story.CLIPS[sl["clip"]]
                t = s0 + min(sl.get("t", 1.0), s1 - s0 - 0.1)
                hp = f"{tmp}/h{i}.png"; story.header_png(sl, hp, pg, "feed")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(ROOT / src), "-i", hp, "-frames:v", "1",
                                "-filter_complex", f"[0:v]scale={W}:1920,crop={W}:{H - hb}:0:360,pad={W}:{H}:0:{hb}:color=0x071c6b[v];[v][1:v]overlay=0:0",
                                "-q:v", "2", f], check=True)
            elif sl["type"] == "frame":
                cy = sl.get("crop_y", 285)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(sl["t"]), "-i", str(ROOT / sl["src"]), "-frames:v", "1",
                                "-vf", f"scale={W}:1920,crop={W}:{H}:0:{cy}", "-q:v", "2", f], check=True)
            print(f)
        br.close()

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
