exec(open('supervisor-tools/mortar.py').read().split('for ig in')[0])
s0=('MtMortar_1F_Inside',22,43)
p=go(('Hank','Boulder'))
def path(n):
    o=[]
    while n: o.append(n); n=p[n]
    return o[::-1]
k=min((c for c in p if c[0].endswith('Inside') and abs(c[1]-25)+abs(c[2]-25)==1),key=lambda c:len(path(c)))
P=path(k); print(len(P)-1,'steps from the west mouth')
o=[P[0]]
for a,b,c in zip(P,P[1:],P[2:]):
    if a[0]!=b[0] or b[0]!=c[0] or (b[1]-a[1],b[2]-a[2])!=(c[1]-b[1],c[2]-b[2]): o.append(b)
print([(x[0][-7:],x[1],x[2]) for x in o+[P[-1]]])
