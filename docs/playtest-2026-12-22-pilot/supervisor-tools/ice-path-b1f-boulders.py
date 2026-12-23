# Which boulder can go into which hole on Ice Path B1F, from the boulders' starting places
# b1f.txt is the output of 'play.py SESSION map' on that floor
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
def solve(start,b,h,others,filled):
    s=(start,b); p={s:None}; q=deque([s])
    while q:
        c=q.popleft(); (px,py),bx=c
        if bx==h:
            o=[]
            while p[c]: o.append((p[c][1],c)); c=p[c][0]
            return o[::-1]
        for d,(dx,dy) in D.items():
            n=(px+dx,py+dy)
            if n==bx:
                k=(n[0]+dx,n[1]+dy)
                if not(fl(k,others) or k==h): continue
                t=((px,py),k); lab='push '+d
            else:
                if not fl(n,others): continue
                t=(n,bx); lab=d
            if t not in p: p[t]=(c,lab); q.append(t)
if __name__=='__main__':
    for n,b in B.items():
        for h in H:
            r=solve((5,16),b,h,set(B.values())-{b},()); print(n,b,'->',h,'pushes',sum(x[0].startswith('push') for x in r) if r else None,'steps',len(r) if r else None, ' '.join(x[0][5:] for x in r if x[0].startswith('push')) if r else '')
