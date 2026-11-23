#!/usr/bin/env python3
"""Refreshes data/nd_subset.json from Nukes & Dragons' public map bundle (the data behind their map pages).

    python3 tools/fetch_nd.py                                  # keeps the placements already in the subset
    python3 tools/fetch_nd.py worldObjects/unusual-pipe flora/...   # explicit list of placement keys to keep
    python3 tools/fetch_nd.py --find pipe                      # list placement keys containing "pipe"

The full bundle is ~3.8 MB, so only maps / mapPlaces / mapRegions and the placement keys we use are committed.
Placement keys look like "<collection>/<slug>", matching the page URL nukesdragons.com/fallout-76/db/<collection>/<slug>
(collection in camelCase, e.g. worldObjects). Standard library only."""
import json, os, sys, urllib.request
URL = "https://data.nukesdragons.com/db/fallout-76/map.bundle.json"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "nd_subset.json")
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (fo76map fan map; github.com/hanks42/fo76map)"})
d = json.load(urllib.request.urlopen(req, timeout=60))["data"]
args = sys.argv[1:]
if args[:1] == ["--find"]:
    q = args[1].lower() if len(args) > 1 else ""
    for k, v in sorted(d["mapPlacements"].items()):
        if q in k.lower():
            print(k, "| spots", len(v.get("spots", [])), "| areas", len(v.get("areas", [])))
    sys.exit(0)
keys = args or list(json.load(open(OUT, encoding="utf-8"))["data"]["mapPlacements"])
missing = [k for k in keys if k not in d["mapPlacements"]]
if missing: sys.exit(f"unknown placement keys: {missing} (try --find)")
sub = {"source": URL, "note": "Subset of Nukes & Dragons map bundle used by fo76map; regenerate with tools/fetch_nd.py",
       "data": {"maps": d["maps"], "mapPlaces": d["mapPlaces"], "mapRegions": d["mapRegions"],
                "mapPlacements": {k: d["mapPlacements"][k] for k in keys}}}
json.dump(sub, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("wrote", OUT, "with placements:", keys)
