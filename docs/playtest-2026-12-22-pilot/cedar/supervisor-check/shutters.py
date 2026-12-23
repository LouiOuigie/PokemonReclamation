# Shortest list of switch presses from a position to the warehouse door, from the game's own table.
import subprocess,re,sys
from collections import deque
from itertools import permutations
out=subprocess.run(['tools/reclamation.py','emu','run','cedar-end','var VAR_UNDERGROUND_SWITCHES','var VAR_UNDERGROUND_DOORS','--no-save'],capture_output=True,text=True).stdout
nums=[int(x,0) for x in re.findall(r'(?:=|:)\s*(0x[0-9a-fA-F]+|\d+)',out)]; print('vars',out.strip()[-160:].replace('\n',' | '))
C={1:[(16,6),(17,6),(16,7),(17,7)],2:[(10,6),(11,6),(10,7),(11,7)],3:[(2,6),(3,6),(2,7),(3,7)],4:[(2,10),(3,10),(2,11),(3,11)],5:[(10,10),(11,10),(10,11),(11,11)],6:[(16,10),(17,10),(16,11),(17,11)],7:[(12,8),(12,9)],8:[(6,8),(6,9)],9:[(12,12),(12,13)],10:[(6,12),(6,13)],11:[(18,12),(18,13)]}
O=[(),(1,7,10),(2,8,9),(3,7,10),(4,8,9),(5,7,10),(6,8,9,11),(3,5,6,8,9,11)]
S=[tuple(range(1,12)),(6,8,9,11),(5,7,10,11),(4,8,9,11),(3,7,10,11),(2,8,9,11),(1,7,10),(1,2,4,7,10)]
G=set()
for x in range(0,26):                       # top corridor (rows 2-5) ; walls between bays do not matter for reaching switches
    for y in (4,5): G.add((x,y))
for x in list(range(0,6))+[8,9,10,11,12,13]+[14,15,16,17,18,19,20,21,22,23,24,25]:
    for y in (2,3): G.add((x,y))
for y in (8,9):  G|={(x,y) for x in range(0,19)}
for y in (12,13): G|={(x,y) for x in range(0,24)}
G|={(22,11),(23,11)}
allc={c for v in C.values() for c in v}; G-=allc
def reach(p,doors):
    g=G|{c for d in doors for c in C[d]}; seen={p}; q=deque([p])
    while q:
        x,y=q.popleft()
        for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if n in g and n not in seen: seen.add(n); q.append(n)
    return seen
SW={0:(16,2),1:(10,2),2:(2,2),3:(20,12)}
def flip(sw,doors,k):
    if k==3: sw=0 if sw&8 else 15; pos=7 if sw else 0
    else: sw^=1<<k; pos=(sw&1)+((sw>>1)&1)*2+((sw>>2)&1)*3
    return sw,frozenset((set(doors)|set(O[pos]))-set(S[pos]))
def solve(p,sw,doors):
    q=deque([(p,sw,frozenset(doors),())]); seen=set()
    while q:
        p,sw,d,path=q.popleft(); r=reach(p,d)
        if (22,11) in r: return path
        k0=(min(r),sw,d)
        if k0 in seen: continue
        seen.add(k0)
        for k,c in SW.items():
            if c in r: q.append((c,)+flip(sw,d,k)+(path+(k+1,),))
sw,dv=nums[-2],nums[-1]; doors=[n for n in range(1,12) if dv>>(n-1)&1]
print('switches',bin(sw),'open',doors); print('from cedar:',solve((11,9),sw,doors)); print('from the start:',solve((23,4),0,()))
for p in permutations((0,1,2)):
    s,d,at=0,frozenset(),(23,4)
    for k in p: s,d=flip(s,d,k)
    print('order',[k+1 for k in p],'open',sorted(d),'door reached:',(22,11) in reach(at,d))
