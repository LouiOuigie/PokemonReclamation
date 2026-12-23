# The way through a floor with spin arrows: play.py cannot plan it (supervisor's helper)
import sys; from collections import deque
import reclamation as m
name=sys.argv[1]; s=eval(sys.argv[2]); goals=eval(sys.argv[3])
rec=m.find_map(name) if hasattr(m,'find_map') else None
G=m.Grid(rec); ppl={(o['x'],o['y']) for o in rec.json['object_events']}
if len(sys.argv)>4: ppl-=set(eval(sys.argv[4]))
D={'right':(1,0),'left':(-1,0),'up':(0,-1),'down':(0,1)}; SP={0x54:'right',0x55:'left',0x56:'up',0x57:'down'}
ok=lambda c:G.free.get(c) and c not in ppl
def step(c,d):
    n=(c[0]+D[d][0],c[1]+D[d][1])
    if not ok(n): return None
    c=n; k=0
    if G.mb[c] in SP:
        d=SP[G.mb[c]]
        while k<200:
            k+=1; n=(c[0]+D[d][0],c[1]+D[d][1])
            if not ok(n): break
            c=n
            if G.mb[c]==0x58: break
            if G.mb[c] in SP: d=SP[G.mb[c]]
    return c
ch={0x54:'>',0x55:'<',0x56:'^',0x57:'v',0x58:'o'}
print('    '+''.join(str(x%10) for x in range(G.w)))
for y in range(G.h): print(f'{y:3} '+''.join('N' if (x,y) in ppl else ch.get(G.mb[x,y],'.') if G.free[x,y] else '#' for x in range(G.w)))
p={s:None}; q=deque([s])
while q:
    c=q.popleft()
    if c in goals: break
    for d in D:
        n=step(c,d)
        if n and n not in p: p[n]=(c,d); q.append(n)
else: c=None
print(len(p),'cells reached')
if c in goals:
    o=[]
    while p[c]: o.append((p[c][1],c)); c=p[c][0]
    k=[]
    for d,c in o[::-1]:
        if k and k[-1][0]==d: k[-1][1]+=1; k[-1][2]=c
        else: k.append([d,1,c])
    print(', '.join(f'{a} {b} {c}' for a,b,c in k))
else: print('no way')
