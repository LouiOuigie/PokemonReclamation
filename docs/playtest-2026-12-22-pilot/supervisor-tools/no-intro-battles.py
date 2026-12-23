# every script that starts a no-intro battle: is VAR_LAST_TALKED set on the way, and can the script start without talking (step trigger or map script)?
import re,glob,json,os
from collections import defaultdict
B='game/data/maps/'
labels={}; order=[]
for f in sorted(glob.glob(B+'*/scripts.inc')+glob.glob('game/data/scripts/*.inc')):
    cur=None
    for ln in open(f):
        m=re.match(r'(\w+)::?',ln)
        if m: cur=m[1]; labels[cur]=(f,[]); order.append(cur); continue
        if cur: labels[cur][1].append(ln.split('@')[0].strip())
nxt={a:b for a,b in zip(order,order[1:]) if labels[a][0]==labels[b][0]}
def walk(l,setlt,seen,out,path):
    if (l,setlt) in seen or l not in labels: return
    seen.add((l,setlt))
    for c in labels[l][1]:
        if re.match(r'setvar VAR_LAST_TALKED',c): setlt=True
        if c.startswith('trainerbattle_no_intro') and not setlt: out.append((l,c.split()[1].rstrip(',')))
        for t in re.findall(r'\b(\w+)\b',c):
            if t in labels and re.match(r'(goto|call|case|map_script)',c) : walk(t,setlt,seen,out,path)
        if re.match(r'(end|return|goto \w+|gotopost)',c) and not c.startswith('goto_if'): return
    if l in nxt: walk(nxt[l],setlt,seen,out,path)
for d in sorted(glob.glob(B+'*/map.json')):
    j=json.load(open(d)); n=j['name']
    mv=[(i,o['graphics_id'][14:],o.get('movement_type')) for i,o in enumerate(j.get('object_events') or [],1) if 'WANDER' in o.get('movement_type','') or 'BACK_AND_FORTH' in o.get('movement_type','')or 'UP_AND_DOWN' in o.get('movement_type','')]
    starts=[('step',c['script']) for c in j.get('coord_events') or [] if c.get('script')]
    ms=n+'_MapScripts'
    if ms in labels:
        for c in labels[ms][1]:
            m=re.match(r'map_script \w+, (\w+)',c)
            if m: starts.append(('map',m[1]))
    res=set()
    for k,s in starts:
        out=[]
        if k=='map':
            for c in labels.get(s,(0,[]))[1]:
                m=re.match(r'map_script_2 .*, (\w+)$',c)
                if m: walk(m[1],False,set(),out,[])
        else: walk(s,False,set(),out,[])
        for l,t in out: res.add((k,s,t))
    seen=set()
    for r in sorted(res):
        if (r[1],n) in seen: continue
        seen.add((r[1],n)); print(('RISK ' if mv else 'ok   ')+n,r[0],r[1],r[2],'| walkers:',mv)
