"""Prickeye plant locations (Burning Springs flora), positions ONLY from Nukes & Dragons
https://nukesdragons.com/fallout-76/db/flora/prickeye-plant (data: map.bundle.json; subset in data/nd_subset.json),
cross-checked against https://fallout.fandom.com/wiki/Prickeye_plant ("Locations" section; it agrees on Tycoon Lake,
Ash Cave, the Chop Shop, Hocking Hills Station, Fort Steuben and Shade Hill Church).
Converted to image pixels with the bundle's bounds, the same exact method as pipe_data.py (see AGENTS.md section 4).
Flora placements:  spots = [placeIndex, plants, 0, 0]  (fixed plants listed only by location, no exact position)
                   areas = [gameX, gameY, radius (game units), plants, 0, 0, nearestPlaceIndex]  (exact cluster centre)"""
import json, os, re
ND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "nd_subset.json")
KEY = "flora/prickeye-plant"
UNIT_M = 0.01428   # one game unit is about 1.43 cm (Creation Engine)

def build(ft):
    d = json.load(open(ND, encoding="utf-8"))["data"]
    mp = d["maps"]["appalachia"]; (x0, y0), (x1, y1) = mp["nw"], mp["se"]
    px = lambda x: (x - x0) / (x1 - x0) * mp["width"]; py = lambda y: (y - y0) / (y1 - y0) * mp["height"]
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    fb = {norm(f["name"]): f for f in ft}
    regions = {k: v["name"] for k, v in d["mapRegions"].items()}
    byn = {p["n"]: p for p in d["mapPlaces"].values()}
    e = d["mapPlacements"][KEY]; out = []
    def item(place, gx, gy, n, note, approx=False):
        f = fb.get(norm(place["name"]))
        it = {"name": f"Prickeye plant{'s' if n != 1 else ''} near {place['name']}", "x": round(px(gx), 1), "y": round(py(gy), 1),
              "count": n, "notes": note, "region": regions.get(place.get("region"))}
        if approx: it["posApprox"] = True
        if f and f.get("wiki"): it["wiki"] = f["wiki"]
        return {k: v for k, v in it.items() if v is not None}
    for s in e["spots"]:
        p = byn[s[0]]
        out.append(item(p, p["x"], p["y"], s[1], f"{s[1]} fixed plant{'s' if s[1] != 1 else ''} at {p['name']}. "
                        "The source lists these by location only, so the marker sits on the location itself.", approx=True))
    for a in e["areas"]:
        p = byn[a[6]]; r = round(a[2] * UNIT_M)
        spread = f", spread over about {r} m" if r >= 1 else ""
        out.append(item(p, a[0], a[1], a[3], f"{a[3]} fixed plant{'s' if a[3] != 1 else ''} here{spread} (nearest location: {p['name']}). "
                        "Harvest for Prickeye; often next to radhog nests."))
    out.sort(key=lambda i: (i["name"], i["x"]))
    tot = {}; seen = {}
    for i in out: tot[i["name"]] = tot.get(i["name"], 0) + 1
    for i in out:
        if tot[i["name"]] > 1:
            seen[i["name"]] = seen.get(i["name"], 0) + 1; k = i["name"]
            i["name"] = f"{k} (spot {seen[k]} of {tot[k]})"
    return out
