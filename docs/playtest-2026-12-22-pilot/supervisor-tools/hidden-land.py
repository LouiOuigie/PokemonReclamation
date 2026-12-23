# Land cells a surfer can step onto that lead nowhere: small patches with no door, no person, no item and no map edge.
import sys,re,glob,json; sys.path[:0]=['tools']
import reclamation as r
from collections import deque
WATER={0x10,0x11,0x12,0x13,0x15,0x1A,0x1B}
names=sys.argv[1:] or sorted(f.split('/')[-2] for f in glob.glob('game/data/maps/*/map.json'))
for n in names:
    try: v=r.find_map(n); g=r.Grid.of(v)
    except Exception as e: continue
    free={c for c,f in g.free.items() if f}
    beh=g.mb
    if beh is None: print([a for a in dir(g) if a[0]!='_']); break
    water={c for c in free if (beh.get(c) or 0)&0xff in WATER}
    if not water: continue
    land=free-water; seen=set(); W=max(c[0] for c in g.free); H=max(c[1] for c in g.free)
    pts={(o['x'],o['y']) for k in ('object_events','warp_events','bg_events','coord_events') for o in (v.json.get(k) or [])}
    for s in sorted(land):
        if s in seen: continue
        comp=[s]; seen.add(s)
        for c in comp:
            for d in ((0,1),(1,0),(0,-1),(-1,0)):
                x=(c[0]+d[0],c[1]+d[1])
                if x in land and x not in seen: seen.add(x); comp.append(x)
        near={(c[0]+a,c[1]+b) for c in comp for a,b in((0,1),(1,0),(0,-1),(-1,0))}
        if near&water and not (set(comp)|near)&pts and not any(c[0] in(0,W) or c[1] in(0,H) for c in comp) and len(comp)<40:
            print(n,len(comp),comp[:8])
