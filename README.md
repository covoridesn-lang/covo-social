# covo-social

Images and templates for COVO's daily posts on Facebook (CoVo), Instagram and TikTok (@covoride), scheduled through Metricool.

- `PLAYBOOK.md`: rules, facts and schedule for the posts
- `posts/`: one JSON file per week (captions + image content)
- `images/`: rendered 1080×1350 JPEG post images (public links used by Metricool)
- `tools/render.py`: image template (`python3 tools/render.py posts/<week>.json images`)
- `assets/`: original COVO logo and brand fonts

To change a fact (price, promo code, offer), edit `PLAYBOOK.md`; the next weekly run will use it.
