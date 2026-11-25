"""Critter spawn points (squirrels, opossums), positions ONLY from Nukes & Dragons creature pages:
  https://nukesdragons.com/fallout-76/db/npcs/squirrels   https://nukesdragons.com/fallout-76/db/npcs/opossums
(data: map.bundle.json; subset in data/nd_subset.json). The Fallout wiki pages
(https://fallout.fandom.com/wiki/Squirrel_(Fallout_76), https://fallout.fandom.com/wiki/Opossum) only say they are found
throughout Appalachia, so there's no per-location list to cross-check against.
Converted to image pixels with the bundle's bounds, the same exact method as pipe_data.py (see AGENTS.md section 4).
NPC placements:  spots = [placeIndex, fixed, chanceSpawnPoints, chance]  (listed by location only -> posApprox)
                 areas = [gameX, gameY, radius, fixed, chanceSpawnPoints, chance, nearestPlaceIndex]  (exact group centre)
One badge per N&D spawn group; the number = fixed + chance spawn points in that group."""
import json, os, re
ND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "nd_subset.json")

def _odds(chance):
    if not chance: return ""
    if chance <= 1: return f"each with about a {round(chance * 100)}% chance"
    return f"with an odds value of {chance:g} (over 100%, so more than one can appear)"

def build(ft, key, singular, plural):
    d = json.load(open(ND, encoding="utf-8"))["data"]
    mp = d["maps"]["appalachia"]; (x0, y0), (x1, y1) = mp["nw"], mp["se"]
    px = lambda x: (x - x0) / (x1 - x0) * mp["width"]; py = lambda y: (y - y0) / (y1 - y0) * mp["height"]
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    fb = {norm(f["name"]): f for f in ft}
    regions = {k: v["name"] for k, v in d["mapRegions"].items()}
    byn = {p["n"]: p for p in d["mapPlaces"].values()}
    e = d["mapPlacements"][key]; out = []
    def item(place, gx, gy, fixed, pts, chance, approx):
        parts = []
        if fixed: parts.append(f"{fixed} always here")
        if pts: parts.append(f"{pts} spawn point{'s' if pts != 1 else ''} {_odds(chance)}".strip())
        note = f"{plural.capitalize()}: " + "; ".join(parts) + f". Nearest location: {place['name']}."
        if approx: note += " The source lists this group by location only, so the marker sits on the location itself."
        f = fb.get(norm(place["name"]))
        it = {"name": f"{plural.capitalize()} near {place['name']}", "x": round(px(gx), 1), "y": round(py(gy), 1),
              "count": fixed + pts, "notes": note, "region": regions.get(place.get("region"))}
        if approx: it["posApprox"] = True
        if f and f.get("wiki"): it["wiki"] = f["wiki"]
        return {k: v for k, v in it.items() if v is not None}
    for s in e["spots"]:
        p = byn[s[0]]; out.append(item(p, p["x"], p["y"], s[1], s[2], s[3], True))
    for a in e["areas"]:
        p = byn[a[6]]; out.append(item(p, a[0], a[1], a[3], a[4], a[5], False))
    out.sort(key=lambda i: (i["name"], i["x"]))
    tot, seen = {}, {}
    for i in out: tot[i["name"]] = tot.get(i["name"], 0) + 1
    for i in out:
        k = i["name"]
        if tot[k] > 1:
            seen[k] = seen.get(k, 0) + 1; i["name"] = f"{k} (group {seen[k]} of {tot[k]})"
    return out

def summary(items):
    return len(items), sum(i["count"] for i in items), len({re.sub(r" \(group.*", "", i["name"]) for i in items})
