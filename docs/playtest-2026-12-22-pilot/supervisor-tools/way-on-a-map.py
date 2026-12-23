import re,sys
from collections import deque
g={}
for l in open(sys.argv[1]):
    m=re.match(r'\s+(\d+) \+(.+)\+\s*$',l)
    if m:
        for x,c in enumerate(m[2]): g[x,int(m[1])]=c
s,e=eval(sys.argv[2]),eval(sys.argv[3]); p={s:None}; q=deque([(s,None)]); p={(s,None):None}; f=None
import heapq
h=[(0,0,s,None)]; seen={}; n=0; par={}
while h:
    c,_,a,d=heapq.heappop(h)
    if (a,d) in seen: continue
    seen[a,d]=c
    if a==e: f=(a,d); break
    for k,(dx,dy) in {'left':(-1,0),'right':(1,0),'up':(0,-1),'down':(0,1)}.items():
        b=(a[0]+dx,a[1]+dy)
        if g.get(b,'#') in '#~N' : continue
        n+=1; w=c+1+(4 if k!=d else 0)
        if (b,k) not in seen and w<par.get((b,k),(1e9,))[0]: par[b,k]=(w,(a,d)); heapq.heappush(h,(w,n,b,k))
o=[]
while f in par: o.append((f[1],f[0])); f=par[f][1]
r=[]
for d,c in o[::-1]:
    if r and r[-1][0]==d: r[-1][1]+=1; r[-1][2]=c
    else: r.append([d,1,c])
print(', '.join(f'{d} {n} {c}' for d,n,c in r))
