import sys; sys.path[:0]=['tools']
import reclamation as r
from collections import deque
v=r.find_map('VictoryRoad_Johto'); g=r.Grid.of(v); W=v.json['warp_events']
for i,w in enumerate(W): print(i,(w['x'],w['y']),w['dest_map'],w['dest_warp_id'])
own=v.json['id']; wp={(w['x'],w['y']):w for w in W}
tr={(o['x'],o['y']) for o in v.json['object_events'] if o.get('trainer_type','')!='TRAINER_TYPE_NONE' or 'ITEM_BALL' in o['graphics_id']}
s=(10,66); p={s:None}; q=deque([s])
while q:
    c=q.popleft(); nx=[]
    for n in g.steps(*c,tr):
        a,b=g.elev[c],g.elev[n]
        if a!=b and 0 not in(a,b) and 15 not in(a,b): continue
        nx.append(n)
    w=wp.get(c)
    if w and w['dest_map']==own: t=W[int(w['dest_warp_id'])]; nx.append((t['x'],t['y']))
    for n in nx:
        if n not in p: p[n]=c; q.append(n)
print('cells',len(p),'cells free',sum(g.free.values()))
for i,w in enumerate(W):
    k=(w['x'],w['y'])
    if k in p and w['dest_map']!=own:
        P=[]; 
        while k: P.append(k); k=p[k]
        P=P[::-1]; o=[P[0]]
        for a,b,c in zip(P,P[1:],P[2:]):
            if (b[0]-a[0],b[1]-a[1])!=(c[0]-b[0],c[1]-b[1]): o.append(b)
        print('exit',i,w['dest_map'],len(P)-1,'steps',o+[P[-1]])
