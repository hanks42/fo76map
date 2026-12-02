#!/usr/bin/env python3
"""Build mods.html (legendary-mod tracker) from tools/mods_template.html + tools/data/legendary_mods.json.

    python3 tools/build_mods.py              # write mods.html at the repo root
    python3 tools/build_mods.py --check      # exit 1 if committed mods.html is stale
    python3 tools/build_mods.py --refresh    # re-download the Nukes & Dragons mods bundle and regenerate
                                             # tools/data/legendary_mods.json, then rebuild the page

Standard library only (refresh needs network)."""
import json, os, re, sys, collections, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data", "legendary_mods.json")
TEMPLATE = os.path.join(HERE, "mods_template.html")
OUT = os.path.join(ROOT, "mods.html")
BUNDLE = "https://data.nukesdragons.com/db/fallout-76/mods.bundle.json"

FALLBACK = {
    "mod-legendary-weapon-2-dmg-crits": "Critical damage +50%",
    "mod-legendary-weapon-3-vats-cost-ap": "V.A.T.S. action point cost −35%",
    "mod-legendary-weapon-3-weight": "Weapon weight −90%",
    "mod-legendary-weapon-3-crit-speed": "V.A.T.S. critical meter fills 15% faster",
    "mod-legendary-weapon-2-melee-swing-speed": "Melee attack speed +40%",
    "mod-legendary-weapon-1-guns-ammo-capacity-4-x": "Ammo capacity +300%",
    "mod-legendary-weapon-1-guns-two-shot": "Fires an extra projectile; +75% damage, +50% spread",
    "mod-legendary-weapon-3-guns-reload-speed": "Reload speed +15%",
    "mod-legendary-weapon-2-guns-ro-f": "Fire rate +25%",
    "mod-legendary-armor-2-poison-resistance": "Poison resistance +50",
    "mod-legendary-armor-2-rad-resistance": "Radiation resistance +50",
    "mod-legendary-armor-2-fireproof": "Fire resistance +50 (formerly Fireproof)",
    "mod-legendary-armor-2-cryo-resistance": "Cryo resistance +50 (formerly Warming)",
    "mod-legendary-power-armor-2-poison-resistance": "Poison resistance +50",
    "mod-legendary-power-armor-2-rad-resistance": "Radiation resistance +50",
    "mod-legendary-power-armor-2-fireproof": "Fire resistance +50 (formerly Fireproof)",
    "mod-legendary-power-armor-2-cryo-resistance": "Cryo resistance +50 (formerly Warming)",
}

def cat_of(k):
    if "power-armor" in k: return "power-armor"
    if re.search(r"legendary-armor", k): return "armor"
    if re.search(r"legendary-weapon", k): return "weapon"
    return "other"

def applies_text(cat, n, mid):
    if cat == "weapon":
        if "melee" in mid: kind = "melee weapons"
        elif "guns" in mid: kind = "ranged weapons"
        elif n >= 200: kind = "weapons"
        elif n <= 110: kind = "melee weapons"
        else: kind = "ranged weapons"
        return f"{n} {kind}"
    if cat == "armor": return f"{n} armor pieces"
    if cat == "power-armor": return f"{n} power-armor pieces"
    return f"{n} items"

def extract(bundle):
    data = bundle["data"] if "data" in bundle else bundle
    mods = data["mods"]
    w_has, a_has, p_has = collections.defaultdict(int), collections.defaultdict(int), collections.defaultdict(int)
    for w in data["weapons"].values():
        for mid in w.get("mods") or []: w_has[mid] += 1
    for a in data["armors"].values():
        bucket = p_has if "power" in a["id"] else a_has
        for mid in a.get("mods") or []: bucket[mid] += 1
    rows = []
    for k, m in mods.items():
        if m.get("type") not in ("legendary-1", "legendary-2", "legendary-3", "legendary-4"): continue
        if not m.get("name") or not m.get("recipe"): continue
        cat = cat_of(k)
        if cat == "other": continue
        star = int(m["type"][-1])
        desc = (m.get("desc") or "").strip() or FALLBACK.get(k, "")
        if k == "mod-legendary-weapon-2-guns-ro-f" and "rate" not in desc.lower():
            desc = "Fire rate +25%"
        if k == "mod-legendary-weapon-2-melee-swing-speed" and "melee" not in desc.lower():
            desc = "Melee attack speed +40%"
        n = {"weapon": w_has[k], "armor": a_has[k], "power-armor": p_has[k]}[cat]
        rows.append({"id": k, "code": m.get("code") or k, "name": m["name"], "desc": desc,
                     "star": star, "cat": cat, "applies": applies_text(cat, n, k),
                     "editorId": m.get("editorId") or ""})
    rows.sort(key=lambda r: (r["star"], {"weapon": 0, "armor": 1, "power-armor": 2}[r["cat"]], r["name"].lower(), r["id"]))
    missing = [r["id"] for r in rows if not r["desc"]]
    if missing: raise SystemExit("missing descriptions for: " + ", ".join(missing))
    if len({r["code"] for r in rows}) != len(rows):
        raise SystemExit("duplicate short codes")
    return {
        "source": {
            "nukesDragons": "https://nukesdragons.com/fallout-76/db/mods",
            "bundle": BUNDLE,
            "reddit": "https://www.reddit.com/r/fo76/comments/1sp4t5i/just_incase_anyone_is_looking_for_a_mod_check/",
            "note": "Learnable legendary mods (recipe:true, type legendary-1..4) from the Nukes & Dragons mods bundle. Descriptions use the bundle's desc when present, otherwise a short summary of the game-data effects. The Reddit post is an image checklist; JSON/old.reddit returned HTTP 403, so the list was read from the public post image.",
        },
        "redditDiff": {
            "star1": "Exact match: 39 unique names.",
            "star2": "Fireproof was renamed Pyro-Technician's (armor/PA: fire resistance +50; weapons: fire damage). Warming was renamed Cryologist's (armor/PA: cryo resistance +50; weapons: cryo damage).",
            "star3": "Reddit listed 'Lucky' (we have Luck as a SPECIAL bonus, plus Lucky Hit as a separate weapon mod: V.A.T.S. crit meter fills faster). New: Doctor's (armor and power armor).",
            "star4": "New since the post: Severing, Satiated, Tarnished (weapons); Hauler's, Raging, Vector (armor and power armor).",
            "redditTypos": ["Elemntalist → Elementalist"],
            "scope": "The Reddit list mixed weapon, armor and power-armor effects in one column per star and listed each name once. This tracker treats armor and power armor as separate learnable lists, because they are separate game records.",
        },
        "counts": {
            "total": len(rows),
            "byCat": dict(collections.Counter(r["cat"] for r in rows)),
            "byStar": dict(collections.Counter(str(r["star"]) for r in rows)),
        },
        "mods": rows,
    }

def refresh():
    req = urllib.request.Request(BUNDLE, headers={"User-Agent": "fo76map/1.0 (fan map; github.com/hanks42/fo76map)"})
    bundle = json.loads(urllib.request.urlopen(req, timeout=90).read().decode("utf-8"))
    payload = extract(bundle)
    json.dump(payload, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", DATA, "mods", payload["counts"]["total"])
    return payload

def build_html(payload=None):
    payload = payload or json.load(open(DATA, encoding="utf-8"))
    tmpl = open(TEMPLATE, encoding="utf-8").read()
    html = tmpl.replace("__DATA__", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    if "__DATA__" in html: raise SystemExit("unreplaced placeholder")
    return html

def main(argv):
    if "--refresh" in argv:
        payload = refresh()
        html = build_html(payload)
    else:
        html = build_html()
    summary = f"{html.count(chr(10))+1} lines, {len(json.load(open(DATA))['mods'])} mods"
    if "--check" in argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == html
        print(("OK: mods.html is up to date. " if same else "DIFFERS: run python3 tools/build_mods.py. ") + summary)
        sys.exit(0 if same else 1)
    open(OUT, "w", encoding="utf-8").write(html)
    print("wrote", OUT, "-", summary)

if __name__ == "__main__":
    main(sys.argv[1:])
