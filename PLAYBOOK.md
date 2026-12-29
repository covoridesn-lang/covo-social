# COVO — playbook des publications automatiques

This file is the source of truth for the weekly automated posting run. Read it in full before writing posts.

## Current setup (owner's decisions, 12–13 Dec 2026 — override anything below that says otherwise)
- Scheduling goes through **Buffer** only (free plan: 3 channels, max 10 queued posts per channel). **Never create or update Metricool posts**; Metricool is read-only (analytics, best times). Images/videos are uploaded to Buffer from the raw GitHub URLs.
- **One post per day** (main slot, default 10:00 Dakar). No 18:00 evening video. Each main post is acquisition-led and ends with a follow line.
- Week files hold `text` (Instagram + TikTok, "lien dans la bio") and `text_fb` (Facebook, tagged UTM link).

## Frequency (owner, 27 Dec 2026 — overrides every older line about posts per day)
- **TikTok: 2 videos a day**, 10:00 and 18:00 Dakar. TikTok is where the owner sees the most traction; goal = followers. The 18:00 video is TikTok only, with a hook and angle different from the 10:00 one, follow end card. Specs in `posts/<monday>_tiktok-soir.json` + `stories/<date>_soir_<topic>.json`. New-design screens only, `thumbnailOffset` 1500.
- **Facebook: 4 posts a week** (Monday, Thursday, Friday, Sunday, 10:00; 4 is Claude's default, the owner asked for less without giving a number). Keep a mix of video, image and carousel.
- **Instagram: 1 post a day**, unchanged.
- Queue limit is 10 per channel, so TikTok holds 5 days at most. The scheduled task runs Thursday (full run) and Monday (top-up: only schedules already-committed posts).

## Real examples only (owner, 29 Dec 2026)

Never publish the test input typed into the app screenshots (itineraries, addresses, names, phones, plates, codes, photos, prices). Always use realistic, real-life Senegalese examples.

- App screens come ONLY from `assets/app-screens-v2/real/`, built by `tools/localize_screens.py`. Never use `original/`, `clean/` or the old `CLIPS` brand-video recordings.
- A screen missing from `real/` must first be added to `localize_screens.py` (repaint every test field), then checked by eye at full size.
- Current examples: client Awa Ndiaye, drivers Moussa Diop / Ibrahima Fall, recipient Fatou Sarr, Marché Sandaga → Sacré-Cœur 3, trips Dakar ↔ Saint-Louis / Kaolack. Vary them over time, keeping them plausible, and keep dates in the future of the post date.

## Where things go
- Pages: Facebook **CoVo**, Instagram **@covoride**, TikTok **@covoride**, all through Metricool (brand "CoVo", blogId `8405875`).
- One post per day, default **10:00 Africa/Dakar**; adjusted each week from Metricool best times (see below).
- Each day = **two Metricool posts at the same time, same caption**: (1) Facebook + Instagram; (2) **TikTok only, always the day's 9:16 story video** (never images or carousels on TikTok; render the reel format for TikTok even when FB/IG get feed/square/carousel/image).
- Facebook + Instagram get a **varied mix of formats, sizes and styles** (owner's choice, Dec 2026 — not all Reels). Each day's post has an "fbig_format":
  | fbig_format | Size | Made with | Metricool |
  |---|---|---|---|
  | reel | 9:16 video | story.py format "reel" | facebookData REEL, instagramData REEL (showReelOnFeed true) |
  | feed_video | 4:5 video | story.py format "feed" | facebookData POST (normal video post), instagramData REEL (showReelOnFeed true — Instagram publishes every video as a Reel) |
  | square_video | 1:1 video | story.py format "square" | same as feed_video |
  | carousel | 4:5, 4–6 slides | tools/carousel.py | media = all slide JPGs in order, facebookData POST, instagramData POST |
  | image | 4:5 static | tools/render.py (illustrated scenes) | facebookData POST, instagramData POST |
  Weekly mix for 7 days: 2 reel, 1–2 feed_video/square_video, 1–2 carousel, 1–2 image. **Never the same fbig_format two days in a row** (check the last day of the previous week). Good fits: reel for POV/hook stories, carousel for "comment ça marche" / recruitment / tips, image for seasonal or simple messages, feed/square video for app demos. Owner-supplied 9:16 brand videos are reels on FB/IG (or become a carousel built from their frames to keep the mix) and always go to TikTok as they are.
  **Size variety (owner's request, 17 Dec):** across any 7 days FB/IG must show at least 4 different sizes/shapes: 9:16 reel, 4:5 video, 1:1 video, 4:5 carousel/image, plus at least one **1:1 square image** or **1.91:1 landscape image** (both accepted by Instagram and Facebook) — do not make every static a 4:5. Render these via render.py with a size option when available; if a new size cannot be rendered cleanly, fall back to a 1:1 crop of the 4:5 scene and check the result visually before scheduling. Video thumbnails: Instagram and TikTok honor `thumbnailOffset` (about 1500 ms), so set it on every IG and TikTok video. Facebook ignores it and our videos start on a blank frame, so for EVERY video posted on Facebook run `tools/fbthumb.sh <video>` and upload/schedule the resulting `-fb.mp4` on Facebook only (IG and TikTok keep the original).
  Analytics can shift the mix (a format that wins reach for 2 weeks in a row can take 1 more day), but keep at least 3 different formats every week.
- Images are 1080×1350 JPEG (TikTok rejects PNG), rendered with `python3 tools/render.py posts/<file>.json images`, committed to `main`, then referenced as
  `https://raw.githubusercontent.com/covoridesn-lang/covo-social/main/images/<id>.jpg`.
- Week files live in `posts/YYYY-MM-DD_week.json` (date = first day of the week covered). Check existing week files so topics, headlines and captions are not repeated from the previous 2 weeks.
- Posts publish automatically (`autoPublish: true`); there is no review step.

## Growth goal — December 2026 (owner's target)
- By 31 Dec 2026: **Instagram 1,000 followers, TikTok 1,000 followers, Facebook 200 followers** (on 9 Dec: IG 17, TikTok 44, FB 78).
- **Two goals at the same time: followers AND app users** (owner, 9 Dec). Split by slot:
  - **Main slot (10:00, all networks) = acquisition.** Clients: download CoVo (www.covoride.com), MYFIRST on delivery; partners: sign up on CoVo Pro (https://partners.covoride.com); online sellers: https://business.covoride.com. End card = download / sign-up CTA. Caption: acquisition CTA first, then the short follow line at the very end.
  - **Evening slot (18:00, TikTok + Instagram Reel) = followers.** Entertaining / relatable / series content; end card = "Abonne-toi à @covoride" + "Nouvelles vidéos chaque jour"; caption: comment question + follow line, and "Lien dans la bio pour télécharger CoVo".
  - Carousels and images on the main slot always end on a download or sign-up slide/CTA.
  - Rough weekly balance: ~60 % of posts push the app (downloads / partner sign-ups), ~40 % push follows — every post still carries both, one as the main CTA and one as the secondary.
- **Tracked links (GA4 is live on covoride.com, measurement ID G-QJHJNQG6YK)**: in Facebook captions (links are clickable there) use tagged links:
  - clients: https://www.covoride.com/?utm_source=facebook&utm_medium=organic&utm_campaign=<YYYY-MM-DD_topic>
  - partners: https://partners.covoride.com/?utm_source=facebook&utm_medium=organic&utm_campaign=<YYYY-MM-DD_topic>
  - business: https://business.covoride.com/?utm_source=facebook&utm_medium=organic&utm_campaign=<YYYY-MM-DD_topic>
  On Instagram and TikTok captions links are not clickable: write "Lien dans la bio" and keep the plain domain for readability. Recommended bio links (owner sets them once): https://www.covoride.com/?utm_source=instagram&utm_medium=bio and https://www.covoride.com/?utm_source=tiktok&utm_medium=bio.
- **Acquisition tracking** in every weekly report: Facebook link clicks per post (FBPO09 / FBPO23) and, when the owner shares them, website visits by source from GA4 and new app sign-ups — alongside follower growth.
- **Follow CTAs**: every caption ends with a follow line, e.g. "🔔 Abonne-toi à @covoride pour ne rien rater" (TikTok/IG) or "👍 Abonne-toi à la page CoVo" (FB), plus one simple question that invites comments (city, habit, choice: "Tu rentres où pour les fêtes ? 👇"). Story end cards alternate the download CTA with a follow CTA: set the end scene "cta" to "Abonne-toi à @covoride" and "sub" to "Nouvelles vidéos chaque jour" on about half of the videos.
- **Volume**: TikTok gets **2 videos a day** — 10:00 (main story) and 18:00 Dakar (second story: different hook/angle, series episode, POV, "Dis-moi où tu vas…" style, or a short 7–10 s single-message video). The 18:00 video also goes to Instagram as a Reel (IG second post of the day). Facebook stays 1 post a day. Never post the same video twice on the same network.
- **Formats that grow followers**: series ("Épisode 2 : …" — people follow to see the next one), POV / relatable everyday Dakar situations (garage, embouteillages, livreur introuvable, taxi qui négocie), "Dis-moi où tu vas…" quizzes, before/after, behind-the-scenes of the field teams (when the owner sends footage). Hook readable in the first second; 8–20 s.
- **Giveaways / contests** only when the owner has confirmed the prize and dates in this file (never invent a prize). Mechanic when approved: follow @covoride on Instagram + TikTok + the CoVo Facebook page, like, tag 2 friends, comment their city; winners announced on the date given.
- **Collaborations**: when the owner gives a creator's handle, add them as Instagram collaborator (instagramData.collaborators) on videos they appear in.
- **Tracking**: every weekly report shows followers per network vs the goal, the daily pace needed for the remaining days, and which posts brought the most new followers (compare follower jumps with publication days).

## Content focus
- Main themes, rotated through the week: **Livraison, Taxi, Covoiturage**. Roughly 2 posts each per week, plus 1 slot for driver/livreur recruitment or online sellers (business.covoride.com).
- **PMR** (service for people with reduced mobility): do NOT feature it, except for a specific event the owner names (done: 3 Dec 2026, International Day of Persons with Disabilities).
- Seasonal angle Dec 2026–early Jan 2027: fêtes de fin d'année, "Rentrez chez vous en toute confiance" for intercity covoiturage.

## Facts (only use these; never invent prices, numbers, offers or claims)
- Prices: **never mention any price or amount** (FCFA, per seat, per ride, "à partir de"…) in captions or on images. Prices are set by COVO's partners (drivers, livreurs). Talking about the price being *shown before booking/accepting* is fine; giving a figure is not. The -10 % MYFIRST discount is allowed (caption only).
- Corridors: Dakar, Thiès, Saint-Louis, Kaolack (also Mbour for recruitment).
- Taxi vehicle types: Luxe, ComfortX, 4x4, Berline, Van. Price is shown before booking.
- Livraison: a COVO livreur picks up and delivers, live tracking in the app. COVO does **not** collect cash on delivery for merchants — never offer or imply it.
- Promo: code **MYFIRST** = -10 % on the first order. Mention the 10 % and the code in the caption only, never on the image.
- Payment methods: do **not** mention Wave, Orange Money or any payment method in captions or on images (owner's instruction, Dec 2026).
- Do **not** mention the 90-day commission-free offer (retired).
- Driver/livreur partners: no balance required to receive rides; ride price shown before accepting; earn more on every ride. Driver app is called **CoVo Pro** (never use "pro" in client-facing posts). Sign-up: https://partners.covoride.com
- Business clients (online sellers): https://business.covoride.com — they leave their number and COVO calls them back.
- Client download link: www.covoride.com

## Videos: the "story" house style (owner's choice, Dec 2026)
- All videos (TikTok every day, Facebook/Instagram Reels on video days) use the **story style** of the owner's brand videos in `videos/brand/`:
  hook text on dark navy (kicker pill + question) → tension / "avant" beat → **real app recording** with a short header ("Sur CoVo, en quelques clics") → benefit line on the blue-teal gradient → end card (original logo, tagline white + mint, white CTA pill, "Disponible sur Android et iOS" / "Application CoVo Pro · Android et iOS").
  Voice: direct "tu", short punchy lines, ≤ 3 lines per scene. 14–25 s. Watch 2–3 of the brand videos' frame sheets before writing new ones.
- Write one spec per day in `stories/<id>.json` and render with `python3 tools/story.py stories/<id>.json videos/<id>.mp4` (spec format and icon list in the docstring at the top of `tools/story.py`).
- App scenes use `"shot"` screens from `assets/app-screens-v2/real/` only. The old brand-video recordings (`CLIPS`) are banned: they show test data. Don't repeat the same screen sequence two days in a row. Never show payment screens.
- Client videos (audience "client"): covoiturage, taxi, livraison; end card "Télécharge CoVo". Partner videos (audience "partner"): chauffeurs, livreurs, voyageurs; end card "Télécharge l'app et inscris-toi".
- Check 4 frames of every video (hook, app scene, benefit, end card) with ffmpeg + Read: text fits, nothing clipped, no prices, no payment methods.
- When the owner sends new brand videos, add them to `videos/brand/`, schedule them first (they take priority over generated content), and add any new app recordings to `CLIPS`.
- Owner-supplied videos (e.g. event recaps) go to Facebook + Instagram as REEL and to TikTok as video, after checking them for prices / payment-method mentions.
- Fallback only: `python3 tools/render.py posts/<file>.json images --video` (older 9 s animated template).

## Creative template (v2, Dec 2026)
- Every image has an illustrated scene, picked automatically from the post's tag/visual (or forced with `"scene"`):
  `map` (covoiturage: Senegal map + route; visual kind "route" with from/to, or "cities" with items),
  `taxi` (phone mockup of the vehicle choice screen), `delivery` / `gift` (3D parcel + live tracking card),
  `driver` (CoVo Pro phone with a "Nouvelle course" card), `business` (order dashboard for online sellers),
  `pmr`, `list` (fallback). See the docstring at the top of `tools/render.py`.
- `visual.items`: 2–3 short lines (≤ 40 characters each) used as floating badges or tracking steps. Keep them factual.
- Vary scenes across the week: no more than 2 posts with the same scene.
- If you change an already-scheduled image, render it under a new id (e.g. suffix `-v2`) so Metricool fetches the new file.

## Writing rules
- French, written natively and idiomatically (never translated from English). Warm, clear, confident; short paragraphs; 1–3 emojis; 3–5 hashtags always including #COVO and #Sénégal.
- Caption ≤ 600 characters. Image headline ≤ ~40 characters on 2 lines with the second line wrapped in `<em>` (accent colour); sub ≤ 140 characters.
- Always the original COVO logo (assets/logo_white.png, applied by the template). Keep the brand palette from the template; don't restyle.
- Images: no prices, no discount percentages, no URL except the small covoride.com / partners / business footer the template provides.

## Best times and analytics (every weekly run)
- Before scheduling, call getBestTimeToPostByNetwork (Africa/Dakar) for the target week for facebook, instagram and tiktok. For each day, pick the hour with the highest combined score: Facebook counts double (biggest audience); ignore a network whose values are all 0. If no hour beats 10:00 by more than 10 %, keep 10:00. Never schedule between 22:00 and 07:00 Dakar.
- Pull last week's results with getAnalyticsDataByMetrics:
  - Facebook posts: FBPO02, FBPO03, FBPO12, FBPO13, FBPO08, FBPO14, FBPO23, FBPO10
  - Facebook account: FBEV17, FBEV47, FBEV48
  - Instagram: IGEV01, IGEV05, IGEV06 (look up post-level IG fields with getAnalyticsAvailableMetrics network=instagram connector=posts)
  - TikTok: TKPO02, TKPO05, TKPO07, TKPO08, TKPO09, TKPO10, TKPO11, and TKEV07 for followers
- Save a short report in `reports/YYYY-MM-DD_week.md`: followers per network and their change, each post's reach and interactions, best and worst post, and the times used.
- Use the results: lean the next week toward the themes and formats that got the most reach and clicks; drop angles that underperform twice in a row. Baseline: `reports/2026-11-27_baseline.md`. Earning opportunities for drivers and real community stories did 4–5× better than generic app presentations.

## After scheduling
- Call Metricool getScheduledPosts for the week and check 7 posts × 3 networks are there at the chosen times.
- If Metricool rejects a network (e.g. TikTok), still schedule the others and report the error.

## New client-app design (screenshots from 19 Dec 2026)
- The owner sent 17 screenshots of the client app in its new design (gradient navy→teal headers, rounded white cards, tabs Voyages / Taxi / Livraison / Compte). Originals: `assets/app-screens-v2/original/` (do NOT post these: they show prices, payment methods, phone numbers, OTP, test photo). Safe copies: `assets/app-screens-v2/real/` (made by `tools/localize_screens.py`, realistic example data).
- In `tools/story.py` use an app scene with `"shot": "<name>"` (optional `"pan": [0, 0.3]`, `"dur"`) to show a new-design screen. Prefer these over the old brand-video clips (`CLIPS`) from now on, because the old recordings show the previous design.
- Clean shots: taxi_ou_allons_nous, taxi_prix_vehicules_1/2, livraison_moto_formulaire, livraison_details, livraison_suivi_chauffeur, voyage_trouver_trajet (use voyage_recherche_vehicules), voyage_resultat, voyage_details_trajet, voyage_details_chauffeur, voyage_choix_sieges, voyages_mes_reservations. NEVER use `taxi_paiement_promo` or `livraison_paiement_promo` (payment + promo screens, no clean copy).
- Before using a screen check the rendered frame: no amount, no Wave/Cash/Orange Money, no phone number, no PMR unless it is the 3 Dec event.
- When the owner sends more screenshots, add them to `original/`, add masks in `tools/mask_screens.py`, re-run it, and check the clean copy visually.

### CoVo Pro, delivery-driver app, new design (screenshots from 19 Dec 2026)
- Screens (only those present in `real/`; add others via localize_screens.py first) in `assets/app-screens-v2/real/` (prefix `livreur_`): livreur_nouvelle_course (demande + bouton Accepter), livreur_itineraire (trajet, colis), livreur_details_paiement (expéditeur/destinataire; paiement flouté), livreur_colis_recupere, livreur_code_otp (confirmer la livraison), livreur_livraisons_liste, livreur_zones_demande (carte des zones de demande), livreur_accueil (solde flouté).
- Use them for partner (CoVo Pro) delivery videos with `"shot"` scenes instead of the old `livreur_app` clip. Taxi-driver screens: still waiting for the owner's screenshots; taxi partner videos use only screens present in `real/`.
- A personal money-transfer screenshot was sent by mistake in the same batch: it was NOT saved or used.

### CoVo Pro, taxi-driver app, new design (screenshots from 19 Dec 2026)
- Screens (only those present in `real/`; add others via localize_screens.py first) (prefix `chauffeur_`) in `assets/app-screens-v2/real/`. TAXI flow: chauffeur_nouvelle_course (demande + Accepter), chauffeur_notif_course_acceptee, chauffeur_embarquer_carte / chauffeur_embarquer_appel (embarquer le client), chauffeur_code_client, chauffeur_navigation (guidage vers la destination), chauffeur_courses_liste, chauffeur_zones_demande. VOYAGES / COLIS flow: chauffeur_creer_voyage_itineraire (Dakar → Kaolack), chauffeur_creer_voyage_plan_sieges, chauffeur_creer_voyage_bagages, chauffeur_creer_voyage_prix, chauffeur_voyage_details, chauffeur_annoncer_voyage_colis, chauffeur_colis_tarification, chauffeur_voyages_colis_vide.
- Use with `"shot"` scenes for partner (CoVo Pro) taxi and voyage videos instead of the old `chauffeur_course`, `voyage_creer`, `voyage_bagages` clips.
- Four driver screens were NOT saved because they are mostly prices/payment: the cash confirmation dialog, the "Tarif de la course" sheet, the bookings list (Wave, phones) and the payment split.
- Still to come from the owner: client-app taxi ride screenshots (tracking, driver on the way).

### Client app, taxi ride flow, new design (screenshots from 19 Dec 2026)
- Screens (only those present in `real/`; add others via localize_screens.py first) in `assets/app-screens-v2/real/`: taxi_demande_depart_destination (où allons-nous + types de véhicule), taxi_course_recherche (recherche d'un chauffeur), taxi_course_chauffeur_en_route (chauffeur trouvé, Appeler / Message), taxi_course_en_cours (course en cours + SOS), taxi_course_arrivee, taxi_course_terminee, taxi_course_evaluation (notation du chauffeur), taxi_course_chargement (animation voiture, aucun texte).
- Story order for a taxi video: demande → recherche → chauffeur en route → évaluation. Tarif, statut de paiement, téléphone et code client sont floutés par `tools/mask_screens.py`.
- NOT saved (prices / payment / PMR): the two "Paiement" pages and the three vehicle-price screens (they list prices and the PMR service). Never use `taxi_paiement_promo`.
- These test screens show Surrey (Canada) addresses and the owner's test photo. For Senegal-facing posts prefer `taxi_ou_allons_nous` (Dakar addresses) for the first scene, or crop the address area.

### Client app, voyage (covoiturage) booking flow, new design (screenshots from 19 Dec 2026)
- Screens (only those present in `real/`; add others via localize_screens.py first) in `assets/app-screens-v2/real/`: voyage_trouver_trajet_2 (Trouver un trajet, Bakel → Dakar), voyage_choix_vehicule (types de véhicule, ligne PMR floutée), voyage_liste_resultats (trajet trouvé, 4 places), voyage_details_trajet_2 (détails du trajet), voyage_sieges_libre and voyage_sieges_selectionne (plan des sièges, siège A1), voyage_reservation_details and voyage_reservation_details_haut (réservation confirmée, chauffeur, véhicule).
- Story order for a covoiturage video: trouver un trajet → liste de résultats → choix du siège → réservation confirmée. Tarif, statut de paiement, bouton payer, mode de paiement et promo sont floutés par `tools/mask_screens.py`.
- NOT saved (prices / payment methods / promo): "Mes Réservations" list with Payer / Payer le solde, and the two "Combien payer maintenant ?" pages with the payment method. Never use them.
- Test data in these screens: Bamba Sylla test photo, vehicle 827227. Dates are in 2027, so avoid zooming on the date.

## Identity rule + daily strategy update (owner, 19 Dec 2026)
- **The test name "Bamba Sylla" (and "Bamba Client") and the test profile photo must NEVER appear in any post, image, video frame, caption or alt text.** `tools/mask_screens.py` now blurs them automatically on every clean copy (OCR for the name, face detection and "photo left of the name" for avatars; Haar files in `tools/haar/`). Run `python3 tools/mask_screens.py <name>` to redo only one screen (a full run takes about 4 minutes). Check every rendered frame for a face or the name before scheduling. Old brand clips (`videos/brand/*`) must be checked the same way before reuse; if a frame shows the name or photo, do not use that clip.
- **Screens by service** (new design, clean copies only, rotate so two consecutive videos never open on the same screen):
  - Taxi (client): taxi_ou_allons_nous (Dakar addresses, first scene) → taxi_course_recherche → taxi_course_chauffeur_en_route → taxi_course_en_cours → taxi_course_evaluation.
  - Livraison (client): livraison_moto_formulaire → livraison_details → livraison_carte_attente → livraison_suivi_chauffeur → livraison_code_acceptee.
  - Covoiturage (client): voyage_trouver_trajet_2 → voyage_liste_resultats → voyage_sieges_selectionne → voyage_reservation_details.
  - Partners: taxi drivers chauffeur_nouvelle_course, chauffeur_courses_liste, chauffeur_creer_voyage_*; delivery drivers livreur_nouvelle_course, livreur_itineraire, livreur_livraisons_liste (all clean copies). Partner video hook: "recevez les courses autour de vous" without any amount.
- **Weekly mix to aim for** (7 days): 2 client Livraison, 2 client Taxi, 1 client Covoiturage, 1 partner recruitment (taxi or delivery driver, alternate), 1 light brand/community post. Each client video uses 2–3 real app screens (not 1) in the order above, then the end card with the MYFIRST code.
- Keep Surrey (Canada) addresses out of Senegal-facing videos: start on a Dakar screen or crop the address area.

## Facebook cover (owner approved, 29 Dec 2026)
The live cover is the illustrated one: `python3 tools/fb_cover_illustrated.py`. The owner chose this drawn style, matching the feed posts, over photo covers. After any cover change, hide the automatic "updated their cover photo" post (Page activity log > ... > Hide from Page).
