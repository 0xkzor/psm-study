"""Draft of a table from the word boxes: columns = white strips, rows = ruled lines or printed lines. python tools/tdraft.py PAGE(pdf) [k]  -> prints; used by tprep.py"""
import json,re,os,sys,cv2,numpy as np
sys.path.insert(0,'tools');import layout
def rules(im,b):
    """y of the horizontal ruled lines inside box b"""
    x0,y0,x1,y1=b;c=cv2.cvtColor(im[max(0,y0):y1,max(0,x0):x1],cv2.COLOR_BGR2GRAY);
    if c.size==0:return []
    bg=cv2.medianBlur(c,21);d=(bg.astype(int)-c>18).astype(np.uint8);k=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((1,35),np.uint8));k=cv2.dilate(k,np.ones((5,1),np.uint8));p=k.mean(1);Y=[];i=0
    while i<len(p):
        if p[i]>.55:
            j=i
            while j<len(p) and p[j]>.55:j+=1
            Y.append(y0+(i+j)//2);i=j
        else:i+=1
    return Y
def draft(W,b,im):
    """W: words [text,x,y,w,h,conf,..]. returns list of rows (list of cell strings)"""
    if not W:return []
    hh=float(np.median([w[4] for w in W]));x0,y0,x1,y1=b
    # printed lines
    W=sorted(W,key=lambda w:w[2]+w[4]/2);Ls=[]
    for w in W:
        yc=w[2]+w[4]/2
        for l in Ls[-3:]:
            if abs(yc-l['y'])<.48*hh:l['w'].append(w);l['y']=float(np.mean([q[2]+q[4]/2 for q in l['w']]));break
        else:Ls.append(dict(y=yc,w=[w]))
    # columns: strips that hardly any line crosses
    n=len(Ls);cov=np.zeros(int(x1-x0)+2)
    for l in Ls:
        ws=sorted(l['w'],key=lambda q:q[1]);seg=[]
        for q in ws:
            if seg and q[1]-seg[-1][1]<.62*hh:seg[-1][1]=q[1]+q[3]
            else:seg.append([q[1],q[1]+q[3]])
        for a,c in seg:cov[max(0,int(a-x0)):max(0,int(c-x0))]+=1
    th=max(1.01,.12*n) if n>8 else 1.01 if n>4 else .5
    cut=[];i=0;xs=[q[1]-x0 for q in W];lo,hi=int(max(0,min(xs))),int(max(q[1]+q[3] for q in W)-x0)
    i=lo
    while i<hi and i<len(cov):
        if cov[i]<th:
            j=i
            while j<hi and j<len(cov) and cov[j]<th:j+=1
            if j-i>=.55*hh and i>lo+3 and j<hi-3:cut.append(x0+(i+j)/2)
            i=j
        else:i+=1
    C=lambda q:sum(q[1]+q[3]/2>c for c in cut)
    R=[]
    for l in Ls:
        cells=[[] for _ in range(len(cut)+1)]
        for q in sorted(l['w'],key=lambda q:q[1]):cells[C(q)].append(q[0])
        R.append((l['y'],[' '.join(c) for c in cells]))
    ry=[y for y in rules(im,b) if y0+6<y<y1-6];G=[]
    if len(ry)>=3:
        bd=[-1e9]+ry+[1e9]
        for a,c in zip(bd,bd[1:]):
            rs=[r for y,r in R if a<y<c]
            if rs:G.append([[x for x in col if x] for col in zip(*rs)])
        return [['<br>'.join(c) for c in g] for g in G]
    out=[];py=None
    for y,r in R:
        filled=[i for i,c in enumerate(r) if c]
        if out and len(r)>1 and py is not None and y-py<1.75*hh+6 and (not r[0] or (len(filled)==1 and (r[0][:1].islower() or r[0][:1]=='('))) and len(filled)<=max(1,len(r)//2):
            for i in filled:out[-1][i]=(out[-1][i]+' '+r[i]).strip()
        else:out.append(list(r))
        py=y
    return out
def md(R):
    if not R:return ''
    n=max(len(r) for r in R);R=[[c.replace('|','\\|') for c in r]+['']*(n-len(r)) for r in R]
    return '\n'.join(['| '+' | '.join(R[0])+' |','|'+'---|'*n]+['| '+' | '.join(r)+' |' for r in R[1:]])
def page_tables(n):
    B,A=layout.blocks(n);P=json.load(open(f'raw/voted/{n:04d}.json',encoding='utf8'));W=[x for l in P['lines'] for x in l if isinstance(x,list)];out=[]
    for b in B:
        if b['kind'] in('table','table?','box'):
            x=b['inner'];w=[q for q in W if x[0]-6<=q[1]+q[3]/2<=x[2]+6 and x[1]-5<=q[2]+q[4]/2<=x[3]+5];out.append((b,draft(w,x,A['im'])))
    return out,A
if __name__=='__main__':
    for b,R in page_tables(int(sys.argv[1]))[0]:print(b['kind'],b['num'],b['cap'],b['box']);print(md(R));print()
