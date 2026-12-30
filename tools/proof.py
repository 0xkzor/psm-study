"""Proof-read one page: python tools/proof.py PDFPAGE  -> pictures raw/t/f_NNNNL.jpg / R.jpg (left / right column, whole height) and the read lines of both columns; words still open stand in {braces}.
Then give the wrong places back:  putw.py (single words) or block.py (whole lines typed again)."""
import json,sys,cv2,os
n=int(sys.argv[1]);P=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'));op=json.load(open(f'raw/open/{n:04d}.json',encoding='utf8'));g=(P.get('gutter') or [P.get('w',1200)/2])[0]
im=cv2.imread(f'raw/str/{n:04d}.jpg');h,w=im.shape[:2]
for k,(a,b) in dict(L=(0,g+14),R=(g-14,w)).items():
    c=im[:,int(a):int(b)];f=min(1540/h,1.6);cv2.imwrite(f'raw/t/f_{n:04d}{k}.jpg',cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC),[1,84])
O=lambda x:any(q[1]-2<=x[1]+x[3]/2<=q[3]+2 and q[2]-2<=x[2]+x[4]/2<=q[4]+2 for q in op);L=[]
for l in P['lines']:
    q=[x for x in l if isinstance(x,list) and x[0]]
    if q:L.append((q[0][1]+q[-1][1]+q[-1][3]>2*g and q[0][1]>g-60,round(sum(x[2]+x[4]/2 for x in q)/len(q)),q[0][1],' '.join('{'+x[0]+'}' if O(x) else x[0] for x in q)))
for q in op:
    if not q[5]:L.append(((q[1]+q[3])/2>g,round((q[2]+q[4])/2),q[1],'{?}'))
c0=None
for c,y,x,t in sorted(L):
    if c!=c0:print('--- right' if c else '--- left',f'gutter {round(g)}');c0=c
    print(y,round(x),t)
