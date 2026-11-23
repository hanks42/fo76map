"""Unusual Pipe spawn points, ONLY from Nukes & Dragons
https://nukesdragons.com/fallout-76/db/world-objects/unusual-pipe (data: map.bundle.json; the subset we use is data/nd_subset.json).
N&D's map image is pixel-identical to ours (4096x4096 in-game paper map, verified by phase correlation, shift 0,0),
so game units convert exactly with the bundle's own bounds: nw=(-290816,290816), se=(290816,-290816)."""
import json,os,collections,re
ND=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','nd_subset.json')
def build(ft):
    d=json.load(open(ND))['data']
    mp=d['maps']['appalachia']; (x0,y0),(x1,y1)=mp['nw'],mp['se']
    px=lambda x:(x-x0)/(x1-x0)*mp['width']; py=lambda y:(y-y0)/(y1-y0)*mp['height']
    norm=lambda s: re.sub(r'[^a-z0-9]','',s.lower())
    fb={norm(f['name']):f for f in ft}
    regions={k:v['name'] for k,v in d['mapRegions'].items()}
    byn={p['n']:p for p in d['mapPlaces'].values()}
    e=d['mapPlacements']['worldObjects/unusual-pipe']
    pts=[(byn[s[0]],byn[s[0]]['x'],byn[s[0]]['y'],s[3]) for s in e['spots']]
    pts+=[(byn[a[6]],a[0],a[1],a[5]) for a in e['areas']]
    cnt=collections.Counter(p['name'] for p,*_ in pts); seen=collections.Counter(); out=[]
    for p,gx,gy,ch in sorted(pts,key=lambda t:(t[0]['name'],t[1])):
        n=p['name']; seen[n]+=1
        f=fb.get(norm(n))
        it={"name":f"Unusual Pipe near {n}"+(f" (spot {seen[n]} of {cnt[n]})" if cnt[n]>1 else ""),
            "x":round(px(gx),1),"y":round(py(gy),1),
            "notes":f"Nearest location: {n}. Spawn chance: {ch*100:g}% per encounter roll at this node "
                    f"(its share of the region's object encounters). Random encounter; sniff the Unusual Pipe for a chance at The Pipe.",
            "region":regions.get(p.get('region'),f['region'] if f else None)}
        if f and f.get('wiki'): it["wiki"]=f['wiki']
        out.append({k:v for k,v in it.items() if v is not None})
    return out
