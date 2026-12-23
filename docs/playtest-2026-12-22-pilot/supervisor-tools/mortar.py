import sys; sys.path[:0]=['tools']
import reclamation as r
from collections import deque
M={m:r.find_map(m) for m in('MtMortar_1F_Outside','MtMortar_1F_Inside')}
G={m:r.Grid.of(v) for m,v in M.items()}
T={m:r.firered_terrain(v) for m,v in M.items()}
ID={'MAP_MT_MORTAR_1F_OUTSIDE':'MtMortar_1F_Outside','MAP_MT_MORTAR_1F_INSIDE':'MtMortar_1F_Inside'}
block={m:{(o['x'],o['y']):o.get('script','').split('_')[-1] for o in v.json['object_events'] if 'Item' not in o['script']} for m,v in M.items()}
W={(m,w['x'],w['y']):w for m,v in M.items() for w in v.json['warp_events']}
def go(ignore=()):
    s=('MtMortar_1F_Outside',3,33); p={s:None}; q=deque([s])
    while q:
        c=q.popleft(); m,x,y=c; g=G[m]; nx=[]
        for n in g.steps(x,y,{k for k,v in block[m].items() if v not in ignore}):
            if T[m].get(n)=='water': continue
            if abs(g.elev[n]-g.elev[x,y]) and 0 not in (g.elev[n],g.elev[x,y]) and 15 not in (g.elev[n],g.elev[x,y]): continue
            nx.append((m,*n))
        w=W.get(c)
        if w and w['dest_map'] in ID:
            d=ID[w['dest_map']]; t=M[d].json['warp_events'][int(w['dest_warp_id'])]; nx.append((d,t['x'],t['y']))
        for n in nx:
            if n not in p: p[n]=c; q.append(n)
    return p
for ig in((),('Hank','Boulder')):
    p=go(ig); print('ignoring',ig,'cells',len(p),'east mouth',('MtMortar_1F_Outside',37,33) in p)
    for m in block:
        for (x,y),n in block[m].items(): print('  ',n,(x,y),any((m,x+a,y+b) in p for a,b in((0,1),(0,-1),(1,0),(-1,0))))
    n=('MtMortar_1F_Outside',37,33)
    if n in p:
        path=[]
        while n: path.append(n); n=p[n]
        path=path[::-1]; print(len(path),[path[0]]+[b for a,b in zip(path,path[1:]) if a[0]!=b[0] or W.get(b)])
