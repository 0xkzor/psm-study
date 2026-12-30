"""Full read line (raw/final) around cells of an eye sheet: python tools/near.py NNN cell cell ..."""
import json,sys
k=int(sys.argv[1]);M=json.load(open(f'raw/eye/s{k:03d}.json',encoding='utf8'));P={};O={}
for i in map(int,sys.argv[2:]):
    n,id,g=M[i-1]
    if n not in P:P[n]=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines'];O[n]={o[0]:o for o in json.load(open(f'raw/open/{n:04d}.json',encoding='utf8'))}
    o=O[n].get(id)
    if not o:print(i,'closed');continue
    x0,y0,x1,y1=o[1:5];yc=(y0+y1)/2;q=[(x[1],x[2],x[0]) for l in P[n] for x in l if isinstance(x,list) and x[0] and abs(x[2]+x[4]/2-yc)<14 and x[1]<x1+330 and x[1]+x[3]>x0-330 and not(x[1]>=x0-2 and x[1]+x[3]<=x1+2 and abs(x[2]+x[4]/2-yc)<5)]
    q.sort();print(i,n,round(x0),round(yc),'[%s]'%g,'L:',' '.join(f'{t}' + (f'({round(y+9-yc):+d})' if abs(y+9-yc)>7 else '') for x,y,t in q if x<x0),' || R:',' '.join(f'{t}'+(f'({round(y+9-yc):+d})' if abs(y+9-yc)>7 else '') for x,y,t in q if x>=x0))
