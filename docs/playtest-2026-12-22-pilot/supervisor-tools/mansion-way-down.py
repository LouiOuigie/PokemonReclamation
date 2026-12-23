"""The shortest way to the Mansion basement over floors, tiles and switch settings, from the map data. Run in the checkout: python3 mansion-way-down.py (#77)"""
import json,re,struct
from collections import deque
G='game/'; FL=['1F','2F','3F','B1F']
lay={l['id']:l for l in json.load(open(G+'data/layouts/layouts.json'))['layouts'] if l}
inc=open(G+'data/scripts/pokemon_mansion.inc').read()
M={}
for f in FL:
    d=json.load(open(G+f'data/maps/PokemonMansion_{f}/map.json')); l=lay[d['layout']]; w,h=l['width'],l['height']
    raw=struct.unpack(f'<{w*h}H',open(G+l['blockdata_filepath'],'rb').read()[:2*w*h])
    base={(i%w,i//w):(v>>10)&3 for i,v in enumerate(raw)}
    on={}
    for st,nm in ((1,'Press'),(0,'Reset')):
        g=dict(base)
        if st:   # on load only the pressed state is applied; the reset state is the map as stored
            for x,y,c in re.findall(r'setmetatile\s+(\d+),\s*(\d+),\s*\w+,\s*(\d)',inc.split(f'PokemonMansion_EventScript_PressSwitch_{f}::')[1].split('return')[0]): g[int(x),int(y)]=int(c)
        on[st]=g
    # after a press on this floor the Reset script also runs live; assume it equals the stored map
    res=dict(on[1])
    for x,y,c in re.findall(r'setmetatile\s+(\d+),\s*(\d+),\s*\w+,\s*(\d)',inc.split(f'PokemonMansion_EventScript_ResetSwitch_{f}::')[1].split('return')[0]): res[int(x),int(y)]=int(c)
    diff={k for k in res if bool(res[k])!=bool(on[0][k])}
    print(f,w,h,'reset==stored' if not diff else ('DIFF',sorted(diff)))
    M[f]=(on,d['warp_events'],[(b['x'],b['y']) for b in d['bg_events'] if 'Statue' in str(b.get('script'))],{(o['x'],o['y']) for o in d['object_events'] if 'Mew' not in str(o.get('script'))} )
name={f'MAP_POKEMON_MANSION_{f}':f for f in FL}
def bfs(start,goal):
    q=deque([start]); par={start:None}
    while q:
        s=q.popleft(); f,x,y,st=s
        if f==goal[0] and (x,y)==goal[1]:
            p=[]
            while s: p.append(s); s=par[s]
            return p[::-1],par
        nx=[]
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            a,b=x+dx,y+dy
            on,wp,stt,_=M[f]
            if (dx,dy)==(0,-1) and (a,b) in stt: nx.append((f,x,y,1-st))
            if on[st].get((a,b),1): continue
            t=(f,a,b,st)
            for e in wp:
                if (e['x'],e['y'])==(a,b) and e['dest_map'] in name:
                    df=name[e['dest_map']]; dw=M[df][1][int(e['dest_warp_id'])]; t=(df,dw['x'],dw['y'],st)
            nx.append(t)
        for t in nx:
            if t not in par: par[t]=s; q.append(t)
    return None,par
for st in (0,1):
    p,par=bfs(('1F',15,33,st),('B1F',(6,20)))
    print('switch',st,'->', 'found' if p else 'NO WAY', len(p or []))
    if p:
        last=None
        for i,s in enumerate(p):
            if last is None or s[0]!=last[0] or s[3]!=last[3] or i==len(p)-1 or abs(s[1]-last[1])+abs(s[2]-last[2])>1: print('  ',last,'->',s)
            last=s
