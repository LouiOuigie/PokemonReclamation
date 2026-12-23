# Ice Path B1F: how to push the four boulders. b1f.txt is what `play.py SESSION map` prints on that floor.
import re,json
from collections import deque
from itertools import permutations
g={}
for l in open('b1f.txt'):
    m=re.match(r'\s+(\d+) \+(.+)\+\s*$',l)
    if m and int(m[1])<=17:
        for x,c in enumerate(m[2]): g[x,int(m[1])]=c
B={'A':(12,8),'B':(8,9),'C':(9,10),'D':(18,8)}
H=[(12,3),(5,8),(6,13),(13,14)]; LAD=(18,4); UP=(4,16)
for c in B.values(): g[c]='.'
for k in list(g):
    if g[k]=='N': g[k]='.'
fl=lambda p,blk:g.get(p,'#') in '.@,' and p not in blk
D={'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}
FL={p for p,c in g.items() if c in '.@,'}|{(4,16)}
from collections import deque
near=lambda p,c:p[0]-9<=c[0]<=p[0]+10 and p[1]-7<=c[1]<=p[1]+9
def plan(p,left,n,hole,A0=None,b0=None):
    """steps for the player: boulder n into hole. The middle boulder A may be moved too. Others stand still.
    A boulder out of view (its first place too) goes back to its first place."""
    fixed={B[x] for x in left if x not in ('A',n)}; two=n!='A' and 'A' in left
    s=(p,b0 or B[n],(A0 or B['A']) if two else None); par={s:None}; q=deque([s])
    while q:
        c=q.popleft(); p,b,a=c
        for d,(dx,dy) in D.items():
            t=(p[0]+dx,p[1]+dy); nb,na,np=b,a,t; push=''
            if t==b or (a and t==a):
                k=(t[0]+dx,t[1]+dy); push='P'
                if k in fixed or k==(a if t==b else b): continue
                if t==b:
                    if k==hole:
                        o=[(d,'P',t,c)]
                        while par[c]: o.append(par[c][1]); c=par[c][0]
                        return o[::-1]
                    if k not in FL: continue
                    nb=k
                else:
                    if k not in FL: continue
                    na=k
                np=p
            elif t not in FL or t in fixed: continue
            if nb!=B[n] and not near(np,nb) and not near(np,B[n]): nb=B[n]
            if na and na!=B['A'] and not near(np,na) and not near(np,B['A']): na=B['A']
            z=(np,nb,na)
            if z not in par: par[z]=(c,(d,push,t,c)); q.append(z)
def pushes(o):
    k=[]
    for d,P,t,c in o:
        if P:
            dx,dy=D[d]; e=(t[0]+dx,t[1]+dy)
            if k and k[-1][1]==d and k[-1][3]==t: k[-1][2]+=1; k[-1][3]=e
            else: k.append([t,d,1,e])
    return '; '.join(f'{b} {d} {n}' for b,d,n,_ in k)
if __name__=='__main__':
    pair=dict(zip('ABCD',H))
    for left in ('ABCD','ACD','ABD','AD','A','D','ABC','AC','AB'):
        for n in left:
            o=plan((4,16),left,n,pair[n]); print(left,n,len(o) if o else None,pushes(o) if o else '',flush=True)
