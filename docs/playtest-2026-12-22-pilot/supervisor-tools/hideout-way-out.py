import sys; sys.path[:0]=['tools']
import reclamation as r
from collections import deque
names=['TeamRocketBase_B3F','TeamRocketBase_B2F','TeamRocketBase_B1F']
M={n:r.find_map(n) for n in names}; G={n:r.Grid.of(M[n]) for n in names}; I={M[n].json['id']:n for n in names}
def warps(n): return {(w['x'],w['y']):w for w in M[n].json['warp_events']}
WP={n:warps(n) for n in names}
s=('TeamRocketBase_B3F',10,10); p={s:None}; q=deque([s]); out=None
while q:
    c=q.popleft(); n=c[0]; g=G[n]; nx=[]
    for t in g.steps(c[1],c[2],set()):
        a,b=g.elev[c[1:]],g.elev[t]
        if a!=b and 0 not in(a,b) and 15 not in(a,b): continue
        nx.append((n,)+t)
    w=WP[n].get(c[1:])
    if w:
        d=w['dest_map']
        if d in I: t=M[I[d]].json['warp_events'][int(w['dest_warp_id'])]; nx.append((I[d],t['x'],t['y']))
        else: out=(c,d); break
    for x in nx:
        if x not in p: p[x]=c; q.append(x)
print('reached',len(p),'out',out)
if out:
    P=[]; k=out[0]
    while k: P.append(k); k=p[k]
    P=P[::-1]; o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        if a[0]!=b[0] or b[0]!=c[0] or (b[1]-a[1],b[2]-a[2])!=(c[1]-b[1],c[2]-b[2]): o.append(b)
    print(len(P)-1,'steps'); [print(x) for x in o+[P[-1]]]
