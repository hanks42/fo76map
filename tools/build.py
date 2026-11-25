#!/usr/bin/env python3
"""Builds ../index.html (the whole site, one file) from template.html + the data modules in this folder.

    python3 tools/build.py            # writes index.html at the repo root
    python3 tools/build.py --check    # exits 1 if the committed index.html differs from a fresh build

Placeholders in template.html (__FT__, __SPICES__, __DUCTTAPE__, __PIPE__, __ROUTE__) are replaced with JSON
arrays. To add a layer: add a data module, a placeholder + LAYERS entry in template.html, and a line below.
Standard library only (no pip installs needed to build)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from spices_data import SPICES
from ducttape_data import DUCT_TAPE
import pipe_data, route_data, prickeye_data, critter_data

data = lambda f: os.path.join(HERE, "data", f)
ft = json.load(open(data("fasttravel.json"), encoding="utf-8"))
# icon slug per fast-travel point: pctitems.json is in the same order; [2] = the wiki world-map icon file
_items = json.load(open(data("pctitems.json"), encoding="utf-8"))
assert all(i[3] == f["wiki"] for i, f in zip(_items, ft)), "pctitems.json / fasttravel.json out of sync"
for i, f in zip(_items, ft):
    f["icon"] = re.sub(r"[^a-z0-9]+", "-", i[2].replace("Icon ", "").replace(".png", "").lower()).strip("-")
by = {f["name"].lower(): f for f in ft}

def jsarr(rows):
    return "[\n" + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows) + "\n]"

def place(rows):
    """rows of (name, count, notes, fast-travel location to reuse coordinates from, dx, dy)."""
    out = []
    for name, count, notes, pos, dx, dy in rows:
        f = by[pos.lower()]
        out.append({"name": name, "x": round(f["x"] + dx, 1), "y": round(f["y"] + dy, 1),
                    "count": count, "notes": notes, "region": f["region"]})
    return out

sp = place(SPICES); dt = place(DUCT_TAPE); pp = pipe_data.build(ft); rt = route_data.build(ft); pk = prickeye_data.build(ft)
sq = critter_data.build(ft, "npcs/squirrels", "squirrel", "squirrels")
op = critter_data.build(ft, "npcs/opossums", "opossum", "opossums")
html = (open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
        .replace("__FT__", jsarr(ft)).replace("__SPICES__", jsarr(sp)).replace("__DUCTTAPE__", jsarr(dt))
        .replace("__PIPE__", jsarr(pp)).replace("__ROUTE__", jsarr(rt))
        .replace("__PRICKEYE__", jsarr(pk))
        .replace("__SQUIRRELS__", jsarr(sq)).replace("__OPOSSUMS__", jsarr(op)))
assert not re.search(r"__[A-Z]+__", html), "unreplaced placeholder"
out = os.path.join(ROOT, "index.html")
summary = (f"{len(ft)} fast travel; {len(sp)} spice locs / {sum(s['count'] for s in sp)} spices; "
           f"{len(dt)} duct tape locs / {sum(s['count'] for s in dt)} rolls; {len(pp)} pipe spawn points; {len(rt)} route markers; "
           f"{len(pk)} prickeye clusters / {sum(i['count'] for i in pk)} plants; "
           "squirrels %d groups / %d spawn pts / %d loc; " % critter_data.summary(sq) +
           "opossums %d groups / %d spawn pts / %d loc" % critter_data.summary(op))
if "--check" in sys.argv:
    same = os.path.exists(out) and open(out, encoding="utf-8").read() == html
    print(("OK: index.html is up to date. " if same else "DIFFERS: run python3 tools/build.py. ") + summary)
    sys.exit(0 if same else 1)
open(out, "w", encoding="utf-8").write(html)
print("wrote", out, "-", summary)
