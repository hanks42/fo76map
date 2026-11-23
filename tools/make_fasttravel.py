# Regenerates data/fasttravel.json (the 428 fast-travel / map-marker points) from data/pctitems.json,
# which holds the markers scraped from Nukapedia's "Fallout 76 world map" page
# (https://fallout.fandom.com/wiki/Fallout_76_world_map): [left_%, top_%, icon file, wiki link, label].
# data/regions.json / regions2.json map location -> region. Run:  python3 tools/make_fasttravel.py
# NOTE: data/fasttravel.json is committed; you only need this if you re-scrape or change the offsets below.
import json,re,math,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
P=lambda f: os.path.join(D,f)
items=json.load(open(P('pctitems.json')));reg=json.load(open(P('regions.json')));reg2=json.load(open(P('regions2.json')))
rl={k.lower():v for k,v in reg.items()}; rl.update({k.lower():v for k,v in reg2.items() if v})
OV={"the whitespring":"Savage Divide","the whitespring golf club":"Savage Divide","the whitespring resort":"Savage Divide",
"the whitespring bunker":"Savage Divide","the whitespring station":"Savage Divide","charleston herald":"The Forest",
"charleston station":"The Forest","charleston trainyard":"The Forest","grafton station":"Toxic Valley",
"morgantown station":"The Forest","sutton station":"The Forest","watoga station":"Cranberry Bog",
"watoga underground":"Cranberry Bog","vault 63":"Ash Heap"}
rl.update(OV)
TYPE={"settlement large":"City","town":"Town","train":"Train station","Railroad":"Trainyard","train track":"Rail / tunnel",
"public workshop":"Public workshop","pond lake":"Lake / pond","quarry":"Mine / quarry","factory":"Industrial","cabin":"Cabin",
"bunker":"Bunker","cave":"Cave","farm":"Farm","shack":"Shack","lookout tower":"Lookout tower","military":"Military",
"Fo4 raiders":"Raider location","radio tower":"Transmission station","electrical substation":"Power substation",
"low rise":"Low-rise building","fissure site":"Fissure site","high tech building":"High-tech facility","Browstone":"Large building",
"forested":"Wooded area","settlement small":"Small encampment","Blood Eagles":"Blood Eagle camp","trailer":"Trailers",
"Fo76 binoculars":"Lookout","mansion":"Mansion","Cultist":"Cult location","building":"Office building","dome":"Dome",
"filling station":"Red Rocket station","rad area":"Toxic waste dump","country club":"Golf club","carousel":"Amusement",
"airfield":"Airfield","The Crater":"The Crater (Raider HQ)","ski resort":"Winter sports","sewer":"Sewer / underground",
"landmark mountains":"Landmark","Goodneighbor":"Resort","power plant":"Power plant","sat array":"Satellite station",
"car":"Vehicle wreck","observatory":"Observatory","cafe":"Café","dam":"Dam","church":"Church","Nuka-Cola plant":"Nuka-Cola plant",
"Fo76 monorail":"Monorail","highway":"Bridge / highway","Graveyard":"Cemetery","monument":"Monument","agricultural center":"Agricultural center",
"camper":"Camper","ruins":"Ruins","Vault 76":"Vault","Capitol":"Capitol building","Foundation":"Settler town","Whitespring":"Resort"}
def typ(icon):
    k=icon.replace("Icon ","").replace(".png","")
    if k.startswith("Vault") : return "Vault"
    return TYPE.get(k,k[0].upper()+k[1:])
ft=[];seen=set()
for px,py,icon,link,label in items:
    name=(label or link).split('#')[0] if '#' not in link else ("Fissure site (unnamed)" if 'Unnamed' in link else "Fissure site (inactive)")
    if not label and '#' not in link: name=link[0].upper()+link[1:]
    # Wiki stores the TOP-LEFT of a 12px icon on a 55em (~800px) wide map; +30 image px moves it to the icon centre.
    OFF=30
    x=round(float(px)*40.96+OFF,1); y=round(float(py)*40.96+OFF,1)
    key=(name,round(x),round(y))
    if key in seen: continue
    seen.add(key)
    r=rl.get(link.lower()) or rl.get((label or '').lower())
    ft.append({"name":name,"x":x,"y":y,"region":r,"type":typ(icon),"wiki":link})
known=[f for f in ft if f["region"]]
for f in ft:
    if not f["region"]:
        nn=sorted(known,key=lambda k:(k["x"]-f["x"])**2+(k["y"]-f["y"])**2)[:5]
        from collections import Counter
        f["region"]=Counter(k["region"] for k in nn).most_common(1)[0][0]; f["regionGuess"]=True
print(len(ft)); from collections import Counter; print(Counter(f["region"] for f in ft))
json.dump(ft,open(P('fasttravel.json'),'w'),ensure_ascii=False)

# ---- Burning Springs recalibration (new map FO76_Map_Burning_Springs_Update.webp) ----
# The wiki's Burning Springs points sit ~(15,28) px up-left of their art on this map. Markers whose
# map art is clearly identifiable were placed by hand on the art; the rest get the mean shift.
BS_MANUAL={"Athens":(312,950),"Shade Hill Church":(383,1132),"Ash Cave":(270,1192),"Dino Peaks Mini Golf":(580,1020),
 "Starlight Drive-in":(655,1280),"Highway Town":(420,1340),"Hocking Hills Station":(295,1485),"The Chop Shop":(545,1522),
 "World of Corn":(415,1665),"Jackson Junkyard":(280,1790),"Fort Steuben":(495,1815),"The Rust Kingdom":(395,2140),
 "Tycoon Lake":(675,1985)}
BS_SHIFT=(15,28)
for f in ft:
    if f["region"]!="Burning Springs": continue
    if f["name"] in BS_MANUAL: f["x"],f["y"]=map(float,BS_MANUAL[f["name"]])
    else:
        f["x"]=round(f["x"]+BS_SHIFT[0],1); f["y"]=round(f["y"]+BS_SHIFT[1],1); f["posApprox"]=True
json.dump(ft,open(P('fasttravel.json'),'w'),ensure_ascii=False)
print("BS manual:",sum(1 for f in ft if f["name"] in BS_MANUAL),"BS shifted:",sum(1 for f in ft if f.get("posApprox")))
