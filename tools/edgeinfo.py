import sys,json,os
# edge sheet cells whose word stands alone (own piece): which other pieces sit beside it (to avoid doubled words)
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n=int(sys.argv[1]);only=set(map(int,sys.argv[2:]))
S=json.load(open(f'{R}/raw/edge/s{n:02d}.json',encoding='utf8'));C={}
for k,(pg,li,sd,wi,t) in enumerate(S,1):
    if pg not in C:
        L=json.load(open(f'{R}/raw/voted/{pg:04d}.json',encoding='utf8'));C[pg]=L['lines'] if isinstance(L,dict) else L
    L=C[pg];l=L[li]
    if only and k not in only: continue
    if not only and len(l)>2: continue
    l=[x for x in l if isinstance(x,list)];w=l[-1] if sd=='R' else l[0];o=[]
    for lj,m in enumerate(L):
        m=[x for x in m if isinstance(x,list)]
        if lj==li or not m: continue
        q=m[-1] if sd=='R' else m[0]
        if abs(q[2]+q[4]/2-w[2]-w[4]/2)<26 and abs(q[1]-w[1])<330: o.append((lj,' '.join(x[0] for x in (m[-4:] if sd=='R' else m[:4])),q[1:5]))
    print(k,pg,li,sd,[x[0] for x in l][-5:],w[1:5],'|',o)
