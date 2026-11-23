"""'The Pipe Run Route' (Reddit r/fallout76casual post 1ww3p93), stops in the post's order.
Each stop is placed on the matching Nukes & Dragons Unusual Pipe spawn point (nd_map_bundle.json) chosen by the post's
directions from the fast-travel point; FALLBACK = placed on our fast-travel marker. Directions are condensed paraphrases."""
import json,os
ND=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','nd_subset.json')
RAW=[ # label, location, how placed: ('nd', x, y, N&D node name, note) or ('ft', ft name, note), directions
 ("1","Abandoned Mine Shaft 2",("nd",-93700,-134200,"Abandoned Mine Shaft 2",""),
  "From the fast-travel point turn right; the spawn point is straight ahead."),
 ("2","The Rusty Pick (exterior)",("ft","The Rusty Pick","No N&D pipe node matches the post's spot (the nearest, listed under Hornwright Air Purifier Site #01, lies east, not south-west), so this badge sits on the fast-travel marker."),
  "From the fast-travel point face SW and follow the road down; the spawn point is at the second electrical pole."),
 ("3","Summersville Docks",("nd",-65800,-49900,"Summersville Docks",""),
  "Face SE into the dried lake bed, pass the pond, then turn SW past the beached sailboat; the spawn point is in front of the shipping containers."),
 ("4","Poseidon Power Substation PX-02",("nd",-30800,1400,"Tygart Water Treatment","N&D files this node under Tygart Water Treatment; it sits between the two."),
  "From the fast-travel point run straight ahead; the spawn point is just before the red-and-white pylon."),
 ("5","Charleston Station (spawn 1)",("nd",-107400,-37900,"Charleston Station",""),
  "Face SE and run past the pond; at the brick house turn left; the spawn point is across the road."),
 ("5b","Charleston Station (spawn 2)",("nd",-104200,-15100,"New River Gorge Bridge - West","Probable match: the only N&D pipe node north of the station (listed under New River Gorge Bridge - West)."),
  "From spawn 1 go back to the station and follow the tracks north; where they curve onto the bridge, keep straight toward the red-and-white pylons; the spawn point is halfway to the second pylon."),
 ("6","The Giant Teapot",("nd",-131984,-29819,"The Giant Teapot","N&D gives this spawn only at the location marker, so the exact spot (a little past the teapot) is approximate."),
  "Run past the teapot, down the stairs and past the first power pylon; the spawn point is right under the second pylon."),
 ("7","Lewis & Sons Farming Supply",("nd",-178500,-37400,"Lewis & Sons Farming Supply",""),
  "Run past the store and stop at the North 81 sign; the spawn point is beside the road behind the sign."),
 ("8","Hunter's Ridge",("nd",-158000,48100,"Hunter's Ridge",""),
  "Turn SW and run to the main road, then turn left; the spawn point is straight ahead."),
 ("9","Relay Tower EM-B1-27",("nd",-112000,44100,"Flatwoods Lookout","N&D files this node under Flatwoods Lookout; it is the nearest pipe node east of the tower."),
  "Turn around and head east past the house with the white picket fence; the spawn point is past the house, outside the fence on the left."),
 ("10","Slocum's Joe",("nd",-67100,46000,"Slocum's Joe","The post also mentions an optional second spawn across the river (N&D: near Isolated Cabin)."),
  "Turn S and run up the road; the spawn point is in front of the yellow garage of the pink house on the left."),
 ("11","Lady Janet's Soft Serve",("nd",-103100,146900,"Lady Janet's Soft Serve",""),
  "Turn W to the road, then left (S); pass two cars and a 94 sign; the spawn point is past the sign on the right of the road."),
 ("12","Darling Sisters' Lab (spawn 1)",("nd",-144600,153000,"Tyler County Fairgrounds","N&D files this node under Tyler County Fairgrounds; it matches the post's SE-then-down-the-road direction."),
  "Turn SE to the road, turn right and follow it to the cars and picnic rest stop; the spawn point is in the middle of the rest stop."),
 ("12b","Darling Sisters' Lab (spawn 2)",("nd",-163300,162200,"Darling Sister's Lab",""),
  "From spawn 1 head west to the road, turn right (N), pass 3 electric poles; it is to the right of the 45 MPH sign."),
]
def build(ft):
    d=json.load(open(ND))['data']['maps']['appalachia']
    (x0,y0),(x1,y1)=d['nw'],d['se']
    px=lambda x:(x-x0)/(x1-x0)*d['width']; py=lambda y:(y-y0)/(y1-y0)*d['height']
    by={f['name']:f for f in ft}; out=[]
    for lab,loc,how,dirs in RAW:
        it={"name":f"Stop {lab}: {loc}","count":lab}
        if how[0]=="nd":
            _,gx,gy,node,note=how; it.update(x=round(px(gx),1),y=round(py(gy),1))
            place=f"Placed on the N&D Unusual Pipe spawn point near {node}."+(" "+note if note else "")
        else:
            f=by[how[1]]; it.update(x=f['x'],y=f['y'],posApprox=True); place="FALLBACK: "+how[2]
        it["notes"]=f"Directions (from the fast-travel point): {dirs} — {place}"
        out.append(it)
    return out
