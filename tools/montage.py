"""Cinematic short-video montage in the "real footage + bold captions" style (9:16, 1080x1920).

Usage:  python3 tools/montage.py montages/<name>.json out.mp4

JSON:
{
  "shots": [ {"src": "videos/x.mp4", "start": 5.5, "dur": 2.2, "line1": "TU AS UNE VOITURE ?", "line2": "FAIS-LA ROULER AVEC COVO", "pos": "top"} ],
  "end": {"title": "REJOINS COVO", "cta": "Téléchargez CoVo Pro", "url": "partners.covoride.com", "dur": 3.0},
  "music_seed": 7
}
Each shot: real footage cut, slow push-in, warm cinematic grade + vignette, captions (line1 white, line2 mint) at the top,
centre or bottom ("pos"). Shots are joined with short crossfades, then an end card with the original COVO logo.
Captions must follow PLAYBOOK.md (no prices, no payment methods). Keep each line ≤ 24 characters.
"""
import json, subprocess, sys, tempfile, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_MED = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
W, H, FPS, XF = 1080, 1920, 30, 0.35
MINT = "0x5EEACC"

def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")

def fs(t, big=84):
    # auto-fit: Inter ExtraBold caps ≈ 0.68 em per character, keep within 960 px
    return int(min(big, 960 / (0.68 * max(len(t), 1))))

def shot_filter(s):
    d = s["dur"]
    f1, f2 = fs(s["line1"]), fs(s.get("line2") or "x")
    y1 = {"top": 330, "center": 820, "bottom": 1250}[s.get("pos", "top")]
    fade = f"alpha='min(1,max(0,(t-0.25)/0.35))'"
    txt = (f"drawtext=fontfile={FONT}:text='{esc(s['line1'])}':fontsize={f1}:fontcolor=white:x=(w-text_w)/2:y={y1}:"
           f"borderw=3:bordercolor=black@0.35:shadowcolor=black@0.6:shadowx=0:shadowy=5:{fade}")
    if s.get("line2"):
        txt += (f",drawtext=fontfile={FONT}:text='{esc(s['line2'])}':fontsize={f2}:fontcolor={MINT}:x=(w-text_w)/2:y={y1+int(f1*1.22)}:"
                f"borderw=3:bordercolor=black@0.35:shadowcolor=black@0.6:shadowx=0:shadowy=5:alpha='min(1,max(0,(t-0.45)/0.35))'")
    n = int(d * FPS)
    return (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
            f"eq=contrast=1.08:saturation=1.12:gamma=0.97,colorbalance=rs=0.06:gs=0.01:bs=-0.06:rm=0.03:bm=-0.03,"
            f"vignette=PI/4.5,"
                        f"{txt},setsar=1,format=yuv420p")

def end_card(e, path):
    """Render the end card (navy/teal brand background, original logo, title, CTA) as a still with Playwright."""
    import base64
    from playwright.sync_api import sync_playwright
    logo = base64.b64encode((ROOT / "assets/logo_white.png").read_bytes()).decode()
    html = f"""<html><body style="margin:0;width:{W}px;height:{H}px;display:flex;flex-direction:column;align-items:center;justify-content:center;
      font-family:Inter,sans-serif;color:#fff;background:radial-gradient(90% 50% at 50% 100%,rgba(28,163,148,.6),rgba(28,163,148,0) 70%),
      linear-gradient(170deg,#06102a,#0B1B3C 55%,#0d3a52)">
      <img src="data:image/png;base64,{logo}" style="height:150px;margin-bottom:90px">
      <div style="font:800 96px Inter;letter-spacing:-.02em;text-align:center;line-height:1.05">{e['title']}</div>
      <div style="margin-top:70px;font:700 46px Inter;background:#fff;color:#081530;padding:30px 56px;border-radius:70px">{e['cta']}</div>
      <div style="margin-top:44px;font:600 40px Inter;color:#5EEACC">{e['url']}</div>
      <div style="height:300px"></div></body></html>"""
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(html); pg.wait_for_timeout(300); pg.screenshot(path=path); b.close()

def main(spec_path, out):
    spec = json.loads(pathlib.Path(spec_path).read_text())
    shots, e = spec["shots"], spec["end"]
    sys.path.insert(0, str(ROOT / "tools"))
    from music import make_track
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for i, s in enumerate(shots):
            p = f"{tmp}/s{i}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["start"]), "-t", str(s["dur"]), "-i", str(ROOT / s["src"]),
                            "-vf", shot_filter(s), "-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", p], check=True)
            parts.append((p, s["dur"]))
        png = f"{tmp}/end.png"; end_card(e, png)
        ed = e.get("dur", 3.0); p = f"{tmp}/end.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(ed), "-i", png,
                        "-vf", f"zoompan=z='1.04-0.04*on/{int(ed*FPS)}':d=1:s={W}x{H}:fps={FPS},format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", p], check=True)
        parts.append((p, ed))
        # crossfade chain
        inputs, flt, last, offset = [], [], "0:v", 0.0
        for i, (p, d) in enumerate(parts):
            inputs += ["-i", p]
        for i in range(1, len(parts)):
            offset += parts[i - 1][1] - XF
            flt.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={offset:.3f}[x{i}]")
            last = f"x{i}"
        total = sum(d for _, d in parts) - XF * (len(parts) - 1)
        wav = f"{tmp}/m.wav"; make_track(wav, total, seed=spec.get("music_seed", 1))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", wav, "-filter_complex", ";".join(flt),
                        "-map", f"[{last}]", "-map", f"{len(parts)}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out, f"{total:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
