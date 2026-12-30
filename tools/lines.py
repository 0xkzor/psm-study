"""Read lines of a page (raw/final) by place: python tools/lines.py PDFPAGE [y0 y1 [x0 x1]]"""
import json,sys
a=list(map(int,sys.argv[1:]));n=a[0];y0,y1=a[1:3] if len(a)>2 else (0,9999);x0,x1=a[3:5] if len(a)>4 else (0,9999)
L=[]
for l in json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines']:
    q=[x for x in l if isinstance(x,list) and x[0]]
    if not q:continue
    y=sum(x[2]+x[4]/2 for x in q)/len(q)
    if y0<=y<=y1 and q[0][1]<x1 and q[-1][1]+q[-1][3]>x0:L.append((q[0][1]>600,round(y),q[0][1],q[-1][1]+q[-1][3],' '.join(x[0] for x in q)))
for c,y,a_,b_,t in sorted(L):print(y,f'{round(a_)}-{round(b_)}',t)
