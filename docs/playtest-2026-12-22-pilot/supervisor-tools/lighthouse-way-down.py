import sys; from collections import deque
import reclamation as m
start=(sys.argv[1],)+eval(sys.argv[2]); goal=sys.argv[3]
C={}
def G(n):
    if n not in C:
        r=m.find_map(n); g=m.Grid(r); C[n]=(r,g,{(o['x'],o['y']) for o in r.json['object_events']},{(w['x'],w['y']):w for w in r.json['warp_events']})
    return C[n]
p={start:None}; q=deque([start]); end=None
while q and not end:
    c=q.popleft(); n,x,y=c; r,g,ob,wa=G(n)
    for d,(dx,dy) in {'left':(-1,0),'right':(1,0),'up':(0,-1),'down':(0,1)}.items():
        t=(x+dx,y+dy)
        if t not in g.free or not g.free[t] or t in ob: continue
        e1,e2=g.elev[x,y],g.elev[t]
        if e1!=e2 and 0 not in (e1,e2) and 15 not in (e1,e2): continue
        k=(n,)+t; via=None
        if t in wa:
            w=wa[t]; dr=m.find_map(w['dest_map']); dn=dr.name; j=int(w['dest_warp_id']) if str(w['dest_warp_id']).isdigit() else 0
            if dn.split('_')[0]!=n.split('_')[0] or 'Lighthouse' not in dn: end=k; p[k]=(c,d,f'-> {dn}'); break
            z=G(dn)[0].json['warp_events'][j]; k=(dn,z['x'],z['y']); via=f'{t} takes you to {dn} {k[1:]}'
        if k not in p: p[k]=(c,d,via); q.append(k)
c=end; o=[]
if not end: print('none',len(p)); sys.exit()
while p[c]: o.append((p[c][1],p[c][2],c)); c=p[c][0]
o=o[::-1]; print(len(o),'steps'); run=[]
for d,v,c in o:
    if v: print(v)
