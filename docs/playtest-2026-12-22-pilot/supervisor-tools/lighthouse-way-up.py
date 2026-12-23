# The way out of a building whose floors have holes: a step on a hole drops you to the same place one floor down.
import sys; from collections import deque
import reclamation as m
start=(sys.argv[1],)+eval(sys.argv[2]); GOAL=eval(sys.argv[3]); fam=start[0].rsplit('_',1)[0]; C={}
def G(n):
    if n not in C:
        r=m.find_map(n); C[n]=(m.Grid(r),{(o['x'],o['y']) for o in r.json['object_events']},{(w['x'],w['y']):w for w in r.json['warp_events']},{(c['x'],c['y']) for c in r.json['coord_events'] if '_Fall' in c['script']})
    return C[n]
p={start:None}; q=deque([start]); end=None
while q and not end:
    c=q.popleft(); n,x,y=c; g,ob,wa,fa=G(n)
    for d,(dx,dy) in {'left':(-1,0),'right':(1,0),'up':(0,-1),'down':(0,1)}.items():
        t=(x+dx,y+dy); via=None
        if not g.free.get(t) or t in ob: continue
        k=(n,)+t
        if t in fa: k=(f'{fam}_{int(n[-2])-1}F',)+t; via='HOLE'
        elif t in wa:
            dr=m.find_map(wa[t]['dest_map'])
            if not dr.name.startswith(fam): continue
            z=dr.json['warp_events'][int(wa[t]['dest_warp_id'])]; k=(dr.name,z['x'],z['y']); via='ladder'
        if k not in p: p[k]=(c,d,via); q.append(k)
        if k==GOAL: end=k; break
if not end: print('NO WAY OUT',len(p)); sys.exit()
o=[]; c=end
while p[c]: o.append((p[c][1],p[c][2],c)); c=p[c][0]
r=[]; tot=len(o); print(tot,'steps from',start)
for d,v,c in o[::-1]:
    if r and r[-1][0]==d and not r[-1][2]: r[-1][1]+=1; r[-1][2]=v; r[-1][3]=c
    else: r.append([d,1,v,c])
print(', '.join(f"{d} {n}"+(f' [{v} -> {c[0][-2:]} {c[1:]}]' if v else '') for d,n,v,c in r))

