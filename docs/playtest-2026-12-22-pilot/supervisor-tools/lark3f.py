import sys,io,contextlib
sys.argv=['x']; g={}
with contextlib.redirect_stdout(io.StringIO()):
    try: exec(open('tools/tests/check_tin_tower.py').read(),g)
    except SystemExit: pass
def path(start,ok):
    c=g['search'](start); end=next((n for n in c if ok(n)),None); out=[]
    n=end
    while n and c[n]: out.append(n); n=c[n][0]
    return end,out[::-1]
s=('MAP_TIN_TOWER_3F',11,8)
for name,ok in (('4F',lambda n:n[0]=='MAP_TIN_TOWER_4F'),('door',lambda n:n==('MAP_TIN_TOWER_1F',9,14)),('6F',lambda n:n[0]=='MAP_TIN_TOWER_6F'),('roof',lambda n:n[0]=='MAP_TIN_TOWER_ROOF')):
    e,p=path(s,ok); print(name,e,len(p),[x[1:] for x in p[:24]] if name in('4F',) else '')
