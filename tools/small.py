"""The little word "a" (and other single letters) that no reader gave: one letter of ink standing alone in a word space.
python tools/small.py A B -> raw/small/NNNN.json [[x,y,w,h,"a" or ":",likeness]]   (likeness to the page's own read "a")"""
import cv2,re,json,os,sys,numpy as np
sys.path.insert(0,'tools');import marks
def shape(g,x,y,w,h):
    c=g[y:y+h,x:x+w].astype(np.float32)
    if c.size<20:return None
    c=cv2.resize(c,(16,18),interpolation=cv2.INTER_AREA);c-=c.mean();n=np.linalg.norm(c);return c/n if n>1 else None
def page(n):
    P=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'));g=cv2.imread(f'raw/str/{n:04d}.jpg',0).astype(np.int16);T=[];C=[];M=[]
    for l in P['lines']:
        ws=sorted([x for x in l if isinstance(x,list) and x[0]],key=lambda x:x[1])
        for i,a in enumerate(ws):
            if a[0]=='a' and a[5]>=2 and len(T)<60:
                x0,y0,w,h=[int(v) for v in a[1:5]];c=g[max(0,y0-3):y0+h+3,max(0,x0-2):x0+w+2]
                if c.size<40:continue
                q=[z for z in marks.comps(c) if z[4]>=14]
                if len(q)==1:
                    z=q[0];s=shape(g,z[0]+max(0,x0-2),z[1]+max(0,y0-3),z[2],z[3])
                    if s is not None:T.append((s,z[2],z[3]))
            if i+1>=len(ws):break
            b=ws[i+1];x0,x1=a[1]+a[3],b[1];gap=x1-x0
            if not 11<=gap<=75 or min(a[2]+a[4],b[2]+b[4])-max(a[2],b[2])<.5*min(a[4],b[4]):continue
            Y=max(0,min(a[2],b[2])-2);Y1=max(a[2]+a[4],b[2]+b[4])+10;c=g[Y:Y1,x0-1:x1+1]
            if c.size<60 or a[4]>40:continue
            q=[z for z in marks.comps(c) if z[4]>=8 and z[1]>0 and z[1]+z[3]<c.shape[0]]
            q=[z for z in q if not((z[0]==0 or z[0]+z[2]>=c.shape[1]))]
            ya=sorted((a[2]+a[4],b[2]+b[4]))
            for z in q[:4]:
                yb=z[1]+Y+z[3]
                if ya[0]-6<=yb<=ya[1]+8 and z[0]+z[2]/2>.15*gap and z[0]+z[2]/2<.85*gap+1:
                    s=shape(g,z[0]+x0-1,z[1]+Y,z[2],z[3])
                    if s is not None:C.append((s,z[0]+x0-1,z[1]+Y,z[2],z[3],a,b,gap))
    out=[]
    if len(T)>=3:
        m=np.median([t[0] for t in T],0);m/=np.linalg.norm(m);r=float(np.median([(m*t[0]).sum() for t in T]));W=np.median([t[1] for t in T]);H=np.median([t[2] for t in T])
        for s,x,y,w,h,a,b,gap in C:
            if abs(w-W)<=.35*W+1 and abs(h-H)<=.3*H+1:out.append([x,y,w,h,'a',round(float((m*s).sum()),2),round(r,2),a[0],b[0]])
    for l in P['lines']:
        r=marks.marks(l,g)
        for i,_,z,gap,h in (r[1] if r else []):out.append([z[0],z[1],z[2],z[3],':',1,1,r[0][i][0],r[0][i+1][0]])
    return out
if __name__=='__main__':
    os.makedirs('raw/small',exist_ok=True);k=0;c=0
    for n in range(int(sys.argv[1]),int(sys.argv[2])+1):
        if not os.path.exists(f'raw/final/{n:04d}.json'):continue
        o=page(n);json.dump(o,open(f'raw/small/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False,default=int);k+=sum(q[4]=='a' for q in o);c+=sum(q[4]==':' for q in o)
    print(sys.argv[1:],'a',k,'colon',c)
