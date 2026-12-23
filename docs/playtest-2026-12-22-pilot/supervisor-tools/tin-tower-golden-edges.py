import sys,subprocess,io
from PIL import Image
sys.argv=['x']
import contextlib
src=open('tools/tests/check_tin_tower.py').read()
g={}
with contextlib.redirect_stdout(io.StringIO()):
    try: exec(src,g)
    except SystemExit: pass
from reclamation import Grid,find_map
S='./'
from collections import Counter
tot=Counter()
for n in g['NAMES']:
    subprocess.run(['tools/reclamation.py','render',n,'--scale','1','-o',S+'t.png'],capture_output=True)
    im=Image.open(S+'t.png').convert('RGB'); G=Grid.of(find_map(n)); m=find_map(n).id
    seen=set()
    for (a) in g['came']:
        if a[0]!=m: continue
        for b,(dx,dy) in g['moves'](a):
            if abs(dx)+abs(dy)==2:
                gx,gy=a[1]+dx//2,a[2]+dy//2
                if (gx,gy) in seen: continue
                seen.add((gx,gy))
                def gold(px): return sum(1 for r,gg,bb in px if r>190 and gg>140 and bb<140)
                c=[im.getpixel((gx*16+i,gy*16+j)) for i in range(16) for j in range(16)]
                L=gold(c[i*16+j] for i in range(5) for j in range(16)); R=gold(c[i*16+j] for i in range(11,16) for j in range(16))
                U=gold(c[i*16+j] for i in range(16) for j in range(5)); D=gold(c[i*16+j] for i in range(16) for j in range(11,16))
                side=max((L,'L'),(R,'R'),(U,'U'),(D,'D'))
                take={(2,0):'L',(-2,0):'R',(0,2):'U',(0,-2):'D'}[(dx,dy)]
                tot[(n,'match' if side[1]==take else f'MISMATCH {gx,gy} gold {side} takeoff {take}')]+=1
for k,v in tot.items(): print(*k,v)
# from each arrival on 5F: can it reach 6F while staying on 5F?
m='MAP_TIN_TOWER_5F'
for a in [(2,5),(2,15),(17,16)]:
    todo=[(m,*a)];s=set(todo);ex=set()
    for x in todo:
        for b,_ in g['moves'](x):
            if b[0]!=m: ex.add(b)
            elif b not in s: s.add(b); todo.append(b)
    print('5F from',a,len(s),'cells, leads to',ex)
