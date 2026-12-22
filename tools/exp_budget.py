"""exp_budget: how much trainer experience Johto offers before each Gym (a rough, static estimate).

    tools/reclamation.py py tools/exp_budget.py

For each stretch of the story it sums the experience of every trainer battle in that stretch's maps
(base yield x level / 7 x 1.5; rematches and Executive Max left out; one of each rival trio), and
prints the level a party would reach if that experience were split over six, three or one POKeMON
(medium-fast growth, level cubed). Wild battles, the EXP. SHARE and held items are not counted, and
the stretches are map-name prefixes chosen by hand below: read it as an order of magnitude.
Written for issue #69 (2026-12-13): it shows in seconds, without a playthrough, whether a full party
can meet the bosses' levels on trainer battles alone."""
import re, os, glob, json
G='game/'
tp=open(G+'src/data/trainer_parties.h').read()
parties={}
for m in re.finditer(r'sParty_(\w+)\[\] = \{(.*?)\n\};', tp, re.S):
    parties[m.group(1)]=[(int(l),s) for l,s in re.findall(r'\.lvl = (\d+),\s*\.species = SPECIES_(\w+)', m.group(2))]
tr=open(G+'src/data/trainers.h').read()
trainer_party={m.group(1):m.group(2) for m in re.finditer(r'\[TRAINER_(\w+)\] = \{.*?\(sParty_(\w+)\)', tr, re.S)}
bs=open(glob.glob(G+'src/data/pokemon/species_info.h')[0] if glob.glob(G+'src/data/pokemon/species_info.h') else G+'src/data/pokemon/base_stats.h').read()
yld={m.group(1):int(m.group(2)) for m in re.finditer(r'\[SPECIES_(\w+)\]\s*=\s*\{.*?\.expYield = (\d+)', bs, re.S)}
def texp(t):
    return sum(yld.get(s,100)*l*3//14 for l,s in parties.get(trainer_party.get(t,''),[]))   # base*lvl/7 * 1.5
SEG=[('1 Falkner',['Route29','Route30','Route31','SproutTower','VioletCity']),
     ('2 Bugsy',['Route32','UnionCave','Route33','SlowpokeWell','AzaleaTown','RuinsOfAlph']),
     ('3 Whitney',['IlexForest','Route34','GoldenrodCity_Gym','GoldenrodCity']),
     ('4 Morty',['Route35','NationalPark','Route36','Route37','BurnedTower','EcruteakCity']),
     ('5-6 Chuck, Jasmine',['Route38','Route39','OlivineLighthouse','OlivineCity','Route40','Route41','CianwoodCity','WhirlIslands','MtMortar']),
     ('7 Pryce + hideout',['Route42','Route43','LakeOfRage','TeamRocketBase','MahoganyTown','MahoganyGym']),
     ('Radio Tower',['RadioTower','GoldenrodUnderground','GoldenrodCity_Underground','GoldenrodDeptStore','GoldenrodCity_Warehouse','GoldenrodCity_Basement']),
     ('8 Clair',['Route44','IcePath','BlackthornCity','BlackthornGym','DragonsDen','Route45','Route46']),
     ('League road',['Route27','TohjoFalls','Route26','VictoryRoad_Johto'])]
rows=[]; seen=set(); cum=0
maps=sorted(os.listdir(G+'data/maps'))
for seg,prefs in SEG:
    tot=0; n=0; top=0
    for mp in maps:
        if not any(mp==p or mp.startswith(p+'_') or (mp.startswith(p) and p in ('SproutTower','UnionCave','SlowpokeWell','OlivineLighthouse','TeamRocketBase','RadioTower','IcePath','BlackthornGym','BurnedTower','WhirlIslands','MtMortar','GoldenrodUnderground','DragonsDen','TohjoFalls')) for p in prefs): continue
        f=G+'data/maps/%s/scripts.inc'%mp
        if not os.path.exists(f): continue
        for t in set(re.findall(r'trainerbattle\w*\s+TRAINER_(\w+)', open(f).read())):
            if t in seen or 'REMATCH' in t or 'EXECUTIVE_MAX' in t: continue
            # one of each starter-dependent rival trio
            base=re.sub(r'_(CHIKORITA|CYNDAQUIL|TOTODILE|SWAMPERT|SCEPTILE|BLAZIKEN)$','',t)
            if base!=t and base in seen: continue
            seen.add(t); seen.add(base)
            e=texp(t); tot+=e; n+=1
            top=max([top]+[l for l,_ in parties.get(trainer_party.get(t,''),[])])
    cum+=tot
    rows.append((seg,n,tot,cum,top,round((cum/6)**(1/3)),round((cum/3)**(1/3)),round(cum**(1/3))))
print('%-20s %4s %8s %9s %4s | level if EXP split over 6 / 3 / 1 (medium-fast, L^3)'%('up to','trnr','exp','cum','top'))
for r in rows: print('%-20s %4d %8d %9d %4d | %3d %3d %3d'%r)
