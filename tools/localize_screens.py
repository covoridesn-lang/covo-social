"""Owner rule (29 Dec 2026): posts never show the test input typed into the app screenshots.
Builds assets/app-screens-v2/real from original/: every test field is repainted with a realistic Senegalese
example (names, itineraries, addresses), prices/payment rows are removed, Canadian maps are replaced.
story.py and carousel.py read ONLY from real/. To use a new screen, add it here first and check it by eye."""
import pathlib, random
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "app-screens-v2"
OUT = ROOT / "real"; OUT.mkdir(exist_ok=True)
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
def font(s, w="Regular"): return ImageFont.truetype(F % w, s)
NAVY, DARK, GREY, TEAL = (8, 25, 100), (45, 48, 62), (130, 135, 148), (52, 150, 140)
CLIENT, DRIVER, COURIER, RECIPIENT = "Awa Ndiaye", "Moussa Diop", "Ibrahima Fall", "Fatou Sarr"
PICKUP, DROP = "Marché Sandaga, Plateau, Dakar", "Sacré-Cœur 3, Dakar"

class S:
    def __init__(s, name):
        s.im = Image.open(ROOT / "original" / f"{name}.png").convert("RGB"); s.d = ImageDraw.Draw(s.im)
    def flat(s, box, at=None):   # fill with the colour found at `at` (default: just left of the box)
        s.d.rectangle(box, fill=s.im.getpixel(at or (box[0] - 4, box[1] + 2)))
    def grad(s, box, ref_y=None):   # gradient panels: blend the clean rows just above and below the box
        x0, y0, x1, y1 = box
        top = s.im.crop((x0, y0 - 1, x1, y0)); bot = s.im.crop((x0, y1, x1, y1 + 1))
        for y in range(y1 - y0):
            s.im.paste(Image.blend(top, bot, y / (y1 - y0)), (x0, y0 + y))
    def text(s, xy, t, size, fill=DARK, w="Regular", anchor="lm"):
        s.d.text(xy, t, font=font(size, w), fill=fill, anchor=anchor)
    def avatar(s, cx, cy, r, name):
        g = Image.new("RGB", (2 * r, 2 * r))
        gd = ImageDraw.Draw(g)
        for x in range(2 * r):
            k = x / (2 * r); gd.line((x, 0, x, 2 * r), fill=tuple(int(a + (b - a) * k) for a, b in zip(NAVY, TEAL)))
        m = Image.new("L", (8 * r, 8 * r)); ImageDraw.Draw(m).ellipse((0, 0, 8 * r - 1, 8 * r - 1), fill=255)
        s.im.paste(g, (cx - r, cy - r), m.resize((2 * r, 2 * r), Image.LANCZOS))
        s.text((cx, cy), "".join(p[0] for p in name.split()[:2]), int(r * .8), "white", "SemiBold", "mm")
    def save(s, name): s.im.save(OUT / f"{name}.png")

def dakar_map(w, h, seed=3):
    """Simple stylised street map with Dakar district names (replaces the Surrey test map)."""
    k = 2; rnd = random.Random(seed)
    m = Image.new("RGB", (w * k, h * k), (238, 239, 241)); d = ImageDraw.Draw(m)
    for _ in range(14):
        x, y = rnd.randrange(w * k), rnd.randrange(h * k)
        d.rounded_rectangle((x, y, x + rnd.randrange(120, 340), y + rnd.randrange(90, 260)), 30,
                            fill=rnd.choice([(206, 234, 212), (232, 233, 236), (232, 233, 236)]))
    for step, width, col in ((96, 7, (255, 255, 255)), (330, 18, (255, 255, 255))):
        for x in range(-h, w * k + h, step):
            d.line((x + rnd.randrange(-25, 25), 0, x + h // 2 + rnd.randrange(-25, 25), h * k), fill=col, width=width)
        for y in range(-200, h * k + 200, step):
            d.line((0, y + rnd.randrange(-25, 25), w * k, y - 180 + rnd.randrange(-25, 25)), fill=col, width=width)
    pts = [(.16, .30), (.40, .36), (.47, .55), (.66, .60), (.74, .82)]
    pts = [(int(a * w * k), int(b * h * k)) for a, b in pts]
    d.line(pts, fill=NAVY, width=16, joint="curve")
    for (x, y), c in ((pts[0], (46, 160, 90)), (pts[-1], (225, 60, 55))):
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=c, outline="white", width=8)
    for t, a, b in (("Ouakam", .10, .50), ("Mermoz", .30, .22), ("Sacré-Cœur", .62, .42), ("Point E", .28, .70),
                    ("Liberté 6", .68, .20), ("Fann", .52, .86), ("Grand Dakar", .72, .68), ("VDN", .42, .10)):
        d.text((a * w * k, b * h * k), t, font=font(58, "Medium"), fill=(105, 110, 120), stroke_width=6, stroke_fill="white")
    return m.resize((w, h), Image.LANCZOS)

def put_map(s, sheet_top, extra, seed, dim=False):
    """Map above a bottom sheet whose rounded top starts at y=sheet_top."""
    m = dakar_map(1170, sheet_top + extra, seed)
    if dim: m = Image.blend(m, Image.new("RGB", m.size, "black"), .42)
    mask = Image.new("L", m.size, 255); ImageDraw.Draw(mask).rounded_rectangle((0, sheet_top, 1169, sheet_top + 400), 70, fill=0)
    s.im.paste(m, (0, 0), mask)

def chrome(s, time, back_y, dim_text="white"):
    s.text((150, 76), time, 50, DARK if dim_text == "dark" else "white", "SemiBold", "mm")
    s.d.ellipse((40, back_y - 60, 160, back_y + 60), fill=NAVY)
    s.d.line([(110, back_y - 22), (88, back_y), (110, back_y + 22)], fill="white", width=7, joint="curve")

def header_name(s): s.grad((40, 195, 420, 270), 182); s.text((48, 230), CLIENT, 46, "white", "SemiBold")

def voyage(suffix, a, b, date, hour):
    s = S("voyage_trouver_trajet_2"); header_name(s)
    s.grad((222, 585, 700, 640), 675); s.text((228, 612), a, 40, "white", "Medium")
    s.grad((222, 822, 700, 876), 895); s.text((228, 849), b, 40, "white", "Medium")
    s.save("voyage_trouver_trajet_2" + suffix)
    s = S("voyage_liste_resultats"); header_name(s)
    s.flat((165, 412, 760, 476), (900, 500)); s.text((174, 441), f"{a}  →  {b}", 40, DARK, "Medium")
    s.flat((78, 562, 480, 690), (600, 640)); s.avatar(138, 626, 55, DRIVER); s.text((216, 626), DRIVER, 40, DARK, "Medium")
    s.flat((820, 576, 1100, 678), (600, 640))
    s.flat((190, 712, 620, 772), (800, 740)); s.text((197, 741), a, 40)
    s.flat((190, 844, 620, 904), (800, 870)); s.text((197, 873), b, 40)
    s.flat((160, 1008, 268, 1062), (150, 1005)); s.text((165, 1035), hour, 36)
    s.flat((396, 1008, 640, 1062), (700, 1030)); s.text((402, 1035), date, 36)
    s.save("voyage_liste_resultats" + suffix)

voyage("", "Dakar", "Saint-Louis", "9 Jan 2027", "07:30")
voyage("_kaolack", "Dakar", "Kaolack", "16 Jan 2027", "08:00")
voyage("_retour", "Kaolack", "Dakar", "10 Jan 2027", "17:30")

s = S("voyage_sieges_selectionne")
s.flat((96, 340, 1085, 512), (80, 520)); s.avatar(178, 426, 76, DRIVER); s.text((290, 396), DRIVER, 46, DARK, "Bold")
for i in range(5):
    s.text((290 + i * 44, 462), "☆", 40, (240, 190, 30))
s.text((520, 462), "Nouveau", 34, GREY)
s.flat((200, 676, 366, 730), (372, 706)); s.text((207, 709), "DK-4821", 32, DARK, "Medium")
s.flat((70, 2040, 1100, 2532), (60, 1990)); s.save("voyage_sieges_selectionne")

s = S("livraison_moto_formulaire")
for box, t, y in (((214, 645, 1030, 700), PICKUP, 674), ((214, 1335, 1030, 1390), DROP, 1371),
                  ((200, 1740, 620, 1795), RECIPIENT, 1767), ((200, 1912, 620, 1968), "77 ••• •• ••", 1940),
                  ((88, 2228, 520, 2284), "Documents", 2255)):
    s.flat(box, (box[2] + 4, y)); s.text((box[0] + 10, y), t, 37)
s.save("livraison_moto_formulaire")

s = S("livraison_details")
put_map(s, 300, 80, 5, dim=True); chrome(s, "9:32", 226)
s.d.rounded_rectangle((188, 178, 886, 276), 49, fill=(245, 246, 248)); s.text((537, 227), "Livraison #7K3M9QD2TA", 37, NAVY, "Bold", "mm")
s.d.rounded_rectangle((912, 186, 1130, 268), 41, fill=(214, 165, 20)); s.text((1021, 227), "En attente", 33, "white", "SemiBold", "mm")
for box, t, y in (((162, 584, 1090, 634), PICKUP, 608), ((162, 736, 1090, 786), DROP, 760)):
    s.flat(box, (1100, y)); s.text((168, y), t, 36)
for box, t, y in (((880, 832, 1080, 884), "7,8 km", 857), ((820, 1112, 1080, 1166), "Documents", 1139),
                  ((820, 1490, 1080, 1544), RECIPIENT, 1516)):
    s.flat(box, (700, y)); s.text((1074, y), t, 37, DARK, "SemiBold", "rm")
s.flat((500, 1602, 800, 1660), (470, 1630)); s.text((782, 1631), "77 ••• •• ••", 37, DARK, "SemiBold", "rm")
s.flat((30, 1748, 1140, 2215), (20, 2225)); s.save("livraison_details")

s = S("livraison_suivi_chauffeur")
put_map(s, 1520, 90, 8); chrome(s, "9:33", 226, "dark")
s.d.rounded_rectangle((738, 184, 1132, 266), 41, fill=(35, 150, 240)); s.text((935, 225), "Chauffeur en route", 34, "white", "SemiBold", "mm")
s.flat((260, 1665, 700, 1722), (900, 1690)); s.text((266, 1693), COURIER, 40, DARK, "SemiBold")
s.flat((860, 1900, 1100, 1980), (820, 1940)); s.text((1076, 1941), "4 8 2 7", 58, (232, 115, 20), "Bold", "rm")
for box, t, y in (((162, 2092, 1090, 2146), PICKUP, 2119), ((162, 2164, 1090, 2218), DROP, 2191)):
    s.flat(box, (1100, y)); s.text((168, y), t, 36)
s.flat((30, 2290, 1140, 2370), (20, 2380)); s.save("livraison_suivi_chauffeur")

s = S("taxi_ou_allons_nous"); header_name(s)
s.grad((236, 592, 810, 704), 718)
for i, t in enumerate(("Marché Sandaga,", "Plateau, Dakar, Sénégal")): s.text((242, 620 + i * 57), t, 39, "white", "Medium")
s.grad((236, 872, 965, 986), 996)
for i, t in enumerate(("Cité Keur Gorgui,", "Sacré-Cœur 3, Dakar, Sénégal")): s.text((242, 904 + i * 57), t, 39, "white", "Medium")
s.save("taxi_ou_allons_nous")

s = S("taxi_course_chauffeur_en_route")
put_map(s, 760, 90, 11); chrome(s, "10:06", 201, "dark")
s.flat((62, 890, 260, 1085), (800, 1000)); s.avatar(155, 984, 82, DRIVER)
s.flat((290, 895, 800, 960), (800, 1000)); s.text((302, 928), DRIVER, 41, DARK, "SemiBold")
s.grad((888, 940, 1096, 996), 936); s.text((992, 966), "DK-4821", 40, "white", "Bold", "mm")
s.flat((420, 1176, 590, 1236), (700, 1205)); s.text((432, 1205), "6 2 1 9", 44, NAVY, "Bold")
for x0, x1, t, cx in ((110, 400, "7,8 km", 238), (500, 690, "18 mins", 585)):
    s.grad((x0, 1674, x1, 1726)); s.text((cx, 1700), t, 37, NAVY, "Bold", "mm")
s.flat((806, 1595, 1098, 1795), (780, 1700)); s.save("taxi_course_chauffeur_en_route")

s = S("taxi_course_evaluation")
put_map(s, 654, 90, 14, dim=True); chrome(s, "10:07", 201)
s.grad((420, 870, 748, 1185)); s.avatar(584, 1026, 135, DRIVER)
s.grad((300, 1186, 870, 1256)); s.text((584, 1222), DRIVER, 46, DARK, "SemiBold", "mm")
s.grad((270, 1266, 900, 1356)); s.save("taxi_course_evaluation")

s = S("chauffeur_creer_voyage_itineraire")
s.flat((196, 832, 1070, 892), (1076, 861)); s.text((206, 861), "Gare des Baux Maraîchers", 40)
s.save("chauffeur_creer_voyage_itineraire")
for n in ("chauffeur_creer_voyage_plan_sieges", "chauffeur_creer_voyage_bagages"):
    S(n).save(n)   # no test input on these two
print(len(list(OUT.glob('*.png'))), "screens in real/")
