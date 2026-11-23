#!/usr/bin/env python3
"""Re-downloads the fast-travel map icons into ../icons/ (40x40 PNG, one per wiki icon file).

The icon file per marker comes from data/pctitems.json (column 2, e.g. "Icon cave.png"), i.e. the icon the
Nukapedia "Fallout 76 world map" uses for that marker. Images are fetched via the Fandom MediaWiki API,
cropped to content, padded square and resized to 40x40. Needs Pillow (pip install pillow).
    python3 tools/fetch_icons.py"""
import json, os, re, io, urllib.request, urllib.parse
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), "icons")
UA = {"User-Agent": "fo76map/1.0 (fan map; github.com/hanks42/fo76map)"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
slug = lambda fn: re.sub(r"[^a-z0-9]+", "-", fn.replace("Icon ", "").replace(".png", "").lower()).strip("-")
names = sorted({i[2] for i in json.load(open(os.path.join(HERE, "data", "pctitems.json"), encoding="utf-8"))})
os.makedirs(OUT, exist_ok=True)
for k in range(0, len(names), 40):
    q = urllib.parse.urlencode({"action": "query", "prop": "imageinfo", "iiprop": "url", "format": "json",
                                "titles": "|".join("File:" + n for n in names[k:k + 40])})
    for p in json.loads(get("https://fallout.fandom.com/api.php?" + q))["query"]["pages"].values():
        url = p.get("imageinfo", [{}])[0].get("url")
        if not url: print("no image for", p["title"]); continue
        im = Image.open(io.BytesIO(get(url))).convert("RGBA"); im = im.crop(im.getbbox())
        w, h = im.size; s = max(w, h); c = Image.new("RGBA", (s, s), (0, 0, 0, 0)); c.paste(im, ((s - w) // 2, (s - h) // 2))
        c.resize((40, 40), Image.LANCZOS).save(os.path.join(OUT, slug(p["title"][5:]) + ".png"), optimize=True)
print(len(names), "icons ->", OUT)
