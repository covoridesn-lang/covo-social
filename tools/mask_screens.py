"""Make price-free / payment-free copies of the app screenshots in assets/app-screens-v2/original -> clean.
Regions are (x, y, w, h) in the 1170x2532 screenshot; each is blurred so nothing readable remains.
PLAYBOOK rules: no prices, no payment methods, no phone numbers, PMR only for the 3 Dec event.
Screens listed in UNSAFE have no clean copy (payment / promo screens): never use them in posts."""
import sys, pathlib, subprocess, csv, io, re
import cv2, numpy as np
from PIL import Image, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "app-screens-v2"
MASKS = {
 "livraison_suivi_chauffeur": [(850, 2280, 290, 100)],                                  # Montant
 "livraison_details": [(540, 1600, 260, 70), (50, 1770, 1070, 430)],                   # téléphone destinataire, bloc Paiement
 "voyages_mes_reservations": [(890, 385, 210, 100), (820, 1105, 280, 100), (90, 1610, 1000, 100)],  # prix, bannière solde
 "voyage_choix_sieges": [(90, 1600, 990, 90), (90, 1960, 990, 170)],                   # prix total, mode de paiement
 "voyage_details_chauffeur": [(820, 540, 270, 100)],                                    # prix
 "voyage_details_trajet": [(820, 2190, 270, 90)],                                       # prix
 "voyage_resultat": [(880, 580, 220, 95)],                                              # prix
 "voyage_recherche_vehicules": [(50, 1560, 1070, 195)],                                 # ligne Mobilité réduite (PMR)
 "taxi_prix_vehicules_1": [(90, 1330, 990, 210), (90, 1700, 990, 220), (390, 1950, 600, 250)],   # PMR, prix, vignettes prix
 "taxi_prix_vehicules_2": [(90, 1290, 990, 215), (90, 1660, 990, 225), (390, 1915, 600, 290)],
 "taxi_ou_allons_nous": [(0, 2185, 1170, 20)],
 "livraison_moto_formulaire": [(195, 1915, 480, 70), (190, 1735, 520, 60)],   # téléphone, nom destinataire "Test"
 # --- CoVo Pro, delivery-driver app (19 Dec 2026) ---
 "livreur_livraisons_liste": [(840, 780, 280, 90), (840, 1250, 280, 90)],               # prix
 "livreur_zones_demande": [],
 "livreur_accueil": [(48, 668, 1075, 285)],                                            # carte solde
 "livreur_code_otp": [(0, 385, 1170, 215), (90, 930, 500, 110)],                       # montant/mode, code OTP
 "livreur_colis_recupere": [(80, 830, 600, 60), (40, 1070, 1090, 420), (90, 1860, 900, 140)],  # téléphone, paiement, champ code
 "livreur_details_paiement": [(80, 865, 600, 60), (80, 1295, 600, 60), (40, 1520, 1090, 460)],  # téléphones, paiement
 "livreur_itineraire": [],
 "livreur_nouvelle_course": [(800, 510, 300, 90), (225, 905, 500, 60), (55, 1295, 700, 160)],  # prix, téléphone, tarif                                   # téléphone destinataire
}
MASKS.update({
 # --- CoVo Pro, taxi-driver app (19 Dec 2026) ---
 "chauffeur_courses_liste": [(790, 660, 320, 100)],                                    # prix
 "chauffeur_navigation": [],
 "chauffeur_code_client": [(130, 1940, 910, 140), (760, 1170, 380, 130), (30, 1375, 1110, 120)],   # code, tarif, paiement
 "chauffeur_embarquer_appel": [(760, 1150, 380, 150), (30, 1375, 1110, 120), (170, 1130, 220, 0)], # tarif, paiement
 "chauffeur_embarquer_carte": [(760, 1665, 380, 140), (30, 1870, 1110, 120)],
 "chauffeur_notif_course_acceptee": [(760, 1665, 380, 140), (30, 1870, 1110, 120)],
 "chauffeur_nouvelle_course": [(55, 1360, 720, 150)],                                  # tarif
 "chauffeur_zones_demande": [],
 "chauffeur_colis_tarification": [(90, 670, 990, 160)],                                # champ tarif
 "chauffeur_annoncer_voyage_colis": [(90, 2080, 990, 160)],
 "chauffeur_voyages_colis_vide": [],
 "chauffeur_voyage_details": [(108, 1975, 955, 230)],                                  # prix de base
 "chauffeur_creer_voyage_prix": [(600, 755, 490, 160)],                                # prix
 "chauffeur_creer_voyage_itineraire": [],
 "chauffeur_creer_voyage_bagages": [],
 "chauffeur_creer_voyage_plan_sieges": [(600, 2150, 490, 90)],
})
MASKS.update({
 # --- Client app, taxi ride flow (19 Dec 2026) ---
 "taxi_course_chargement": [],
 "taxi_course_evaluation": [(465, 1265, 410, 90)],                                     # téléphone chauffeur
 "taxi_course_terminee": [(760, 1690, 380, 250), (600, 2000, 540, 140)],               # tarif, statut paiement
 "taxi_course_en_cours": [(760, 1330, 380, 250), (600, 1140, 540, 140)],               # tarif, statut paiement
 "taxi_course_arrivee": [(760, 1880, 380, 220), (600, 1640, 540, 150)],                # tarif, bouton payer
 "taxi_course_chauffeur_en_route": [(60, 1135, 700, 150), (760, 1610, 380, 220)],      # code client, tarif
 "taxi_course_recherche": [(760, 1560, 380, 220)],                                     # tarif
 "taxi_demande_depart_destination": [(0, 2190, 1170, 12)],
})
MASKS.update({
 # --- Client app, voyage booking flow (19 Dec 2026) ---
 "voyage_reservation_details": [(95, 1340, 700, 120), (48, 2035, 1075, 145)],          # statut paiement, bouton payer
 "voyage_reservation_details_haut": [(845, 555, 280, 105), (95, 2005, 700, 120)],      # tarif, statut paiement
 "voyage_sieges_selectionne": [(730, 350, 350, 150), (730, 2060, 350, 120), (130, 2210, 910, 322)],  # tarifs, promo
 "voyage_sieges_libre": [(730, 350, 350, 150), (50, 2260, 1070, 272)],                 # tarif, mode de paiement
 "voyage_details_trajet_2": [(730, 2125, 350, 150)],                                   # tarif
 "voyage_liste_resultats": [(840, 590, 250, 75)],                                      # tarif
 "voyage_choix_vehicule": [(50, 1560, 1070, 195)],                                     # ligne PMR
 "voyage_trouver_trajet_2": [],
})
for k, v in {
 # identity leftovers found by visual check (19 Dec 2026): name / test photo
 "chauffeur_code_client": [(60, 700, 700, 140)],
 "livreur_details_paiement": [(60, 2440, 600, 92)],
 "taxi_course_evaluation": [(430, 860, 330, 330), (250, 1190, 670, 80)],
}.items():
    MASKS[k] = MASKS.get(k, []) + v
UNSAFE = ["taxi_paiement_promo", "livraison_paiement_promo", "(client voyages: bookings list, pay-now/promo pages x2 never saved; client taxi: payment page x2 and vehicle-price screens x3 never saved; driver: cash dialog, tarif modal, bookings list, payment split, never saved)"]
(ROOT / "clean").mkdir(exist_ok=True)

# --- IDENTITY PASS (owner rule, 19 Dec 2026): the test name "Bamba" / "Sylla" and the test profile photo
# must NEVER appear in any post. Names are found by OCR, photos by face detection (+ avatar square left of a name).
NAME_RE = re.compile(r"bamba|sylla|bamb", re.I)
_CASC = [cv2.CascadeClassifier(str(pathlib.Path(__file__).resolve().parent / "haar" / f)) for f in ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml")]

def identity_boxes(path):
    out = []
    base = Image.open(path).convert("RGB")
    variants = [("o", base, "11"), ("i", Image.fromarray(255 - np.asarray(base)), "11"), ("o", base, "6")]
    for tag, im2, psm in variants:
        im2.resize((im2.width * 2, im2.height * 2)).save("/tmp/_ocr2x.png")
        tsv = subprocess.run(["tesseract", "/tmp/_ocr2x.png", "-", "--psm", psm, "tsv"], capture_output=True, text=True).stdout
        for r in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
            t = (r.get("text") or "").strip()
            if t and NAME_RE.search(t):
                x, y, w, h = (int(r[k]) // 2 for k in ("left", "top", "width", "height"))
                out.append((x - 12, y - 14, w + 24, h + 28))
                out.append((x - 12, y - 14, w + 330, h + 28))
                if re.match(r"bamb", t, re.I):   # profile photo sits just left of / above the name
                    out.append((max(x - 260, 0), y - 95, 250, 210))
    g = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2GRAY)
    g = cv2.equalizeHist(g)
    for c in _CASC:
        for sf, mn in ((1.1, 4), (1.05, 3)):
            for (x, y, w, h) in c.detectMultiScale(g, scaleFactor=sf, minNeighbors=mn, minSize=(40, 40)):
                pad = int(w * 0.45)
                out.append((x - pad, y - pad, w + 2 * pad, h + 2 * pad))
    return out

for name, boxes in MASKS.items():
    if sys.argv[1:] and name not in sys.argv[1:]:
        continue
    im = Image.open(ROOT / "original" / f"{name}.png").convert("RGB")
    boxes = list(boxes) + [(max(x, 0), max(y, 0), w, h) for x, y, w, h in identity_boxes(ROOT / "original" / f"{name}.png")]
    for x, y, w, h in boxes:
        box = (x, y, min(x + w, im.width), min(y + h, im.height))
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(26)), box)
    im.save(ROOT / "clean" / f"{name}.png")
print(len(MASKS), "clean copies;", "unsafe:", UNSAFE)
