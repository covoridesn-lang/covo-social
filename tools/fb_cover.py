"""Facebook Page cover (1640x624). Desktop shows it all; phones crop the sides, so content stays in the middle 1000px."""
import pathlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parent.parent
W, H, K = 1640, 624, 2
NAVY, TEAL = (8, 25, 100), (52, 150, 140)
def font(s, w): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s * K)
g = Image.new("RGB", (W * K, 1))
for x in range(W * K):
    g.putpixel((x, 0), tuple(round(a + (b - a) * x / (W * K - 1)) for a, b in zip(NAVY, TEAL)))
im = g.resize((W * K, H * K))
logo = Image.open(R / "assets/logo_white.png").convert("RGBA"); logo = logo.crop(logo.getbbox())
lw = 500 * K; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
lines = [("Taxi  ·  Livraison  ·  Covoiturage", font(46, "SemiBold"), "white"),
         ("covoride.com", font(32, "Medium"), (150, 240, 215))]
total = logo.height + (64 + 58 + 34 + 36) * K
y = (H * K - total) // 2
im.paste(logo, ((W * K - lw) // 2, y), logo); y += logo.height + 64 * K
d = ImageDraw.Draw(im)
d.text((W * K // 2, y + 29 * K), lines[0][0], font=lines[0][1], fill=lines[0][2], anchor="mm"); y += (58 + 34) * K
d.text((W * K // 2, y + 18 * K), lines[1][0], font=lines[1][1], fill=lines[1][2], anchor="mm")
im.resize((W, H), Image.LANCZOS).save(R / "images/facebook_cover.png")
