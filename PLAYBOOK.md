# COVO — playbook des publications automatiques

This file is the source of truth for the weekly automated posting run. Read it in full before writing posts.

## Where things go
- Pages: Facebook **CoVo**, Instagram **@covoride**, TikTok **@covoride**, all through Metricool (brand "CoVo", blogId `8405875`).
- One post per day at **10:00 Africa/Dakar** (best slot measured by Metricool). Same image + caption on all three networks.
- Images are 1080×1350 PNG, rendered with `python3 tools/render.py posts/<file>.json images`, committed to `main`, then referenced as
  `https://raw.githubusercontent.com/covoridesn-lang/covo-social/main/images/<id>.png`.
- Week files live in `posts/YYYY-MM-DD_week.json` (date = first day of the week covered). Check existing week files so topics, headlines and captions are not repeated from the previous 2 weeks.
- Posts publish automatically (`autoPublish: true`); there is no review step.

## Content focus
- Main themes, rotated through the week: **Livraison, Taxi, Covoiturage**. Roughly 2 posts each per week, plus 1 slot for driver/livreur recruitment or online sellers (business.covoride.com).
- **PMR** (service for people with reduced mobility): do NOT feature it, except for a specific event the owner names (done: 3 Dec 2026, International Day of Persons with Disabilities).
- Seasonal angle Dec 2026–early Jan 2027: fêtes de fin d'année, "Rentrez chez vous en toute confiance" for intercity covoiturage.

## Facts (only use these; never invent prices, numbers, offers or claims)
- Covoiturage Dakar ⇄ Saint-Louis: **10 000 FCFA la place**. No other route prices are confirmed — don't quote prices for other routes.
- Corridors: Dakar, Thiès, Saint-Louis, Kaolack (also Mbour for recruitment).
- Taxi vehicle types: Luxe, ComfortX, 4x4, Berline, Van. Price is shown before booking.
- Livraison: a COVO livreur picks up and delivers, live tracking in the app. COVO does **not** collect cash on delivery for merchants — never offer or imply it.
- Promo: code **MYFIRST** = -10 % on the first order. Mention the 10 % and the code in the caption only, never on the image.
- Payments: Wave and Orange Money.
- Do **not** mention the 90-day commission-free offer (retired).
- Driver/livreur partners: no balance required to receive rides; ride price shown before accepting; earn more on every ride. Driver app is called **CoVo Pro** (never use "pro" in client-facing posts). Sign-up: https://partners.covoride.com
- Business clients (online sellers): https://business.covoride.com — they leave their number and COVO calls them back.
- Client download link: www.covoride.com

## Writing rules
- French, written natively and idiomatically (never translated from English). Warm, clear, confident; short paragraphs; 1–3 emojis; 3–5 hashtags always including #COVO and #Sénégal.
- Caption ≤ 600 characters. Image headline ≤ ~40 characters on 2 lines with the second line wrapped in `<em>` (accent colour); sub ≤ 140 characters.
- Always the original COVO logo (assets/logo_white.png, applied by the template). Keep the brand palette from the template; don't restyle.
- Images: no prices other than the confirmed one, no discount percentages, no URL except the small covoride.com / partners / business footer the template provides.

## After scheduling
- Call Metricool getScheduledPosts for the week and check 7 posts × 3 networks are there at 10:00 Dakar.
- If Metricool rejects a network (e.g. TikTok), still schedule the others and report the error.
