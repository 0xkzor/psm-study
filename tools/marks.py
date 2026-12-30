"""Small marks no reader gave, found in the picture: a colon standing alone between two words (stops and commas were tried: the readers do not lose them).
marks(ws,gray) -> [(index of the word in ws (sorted by x) after which it stands, mark, box)]"""
import cv2,re,numpy as np
def comps(c,bg=None):
    bg=np.percentile(c,80);m=(c<bg-48).astype(np.uint8);k,_,st,ce=cv2.connectedComponentsWithStats(m,8);return [(int(z[0]),int(z[1]),int(z[2]),int(z[3]),int(z[4])) for z in st[1:] if z[4]>=3]
def base(g,w):
    """baseline and x-height of a word from its ink"""
    x,y,W,H=[max(0,int(v)) for v in w[1:5]];c=g[max(0,y-3):y+H+4,x:x+W]
    if c.size<60:return None
    r=(c<np.percentile(c,80)-48).sum(1).astype(float)
    if r.max()<2:return None
    on=np.where(r>.35*np.percentile(r,90))[0];return max(0,y-3)+on[0],max(0,y-3)+on[-1]+1
def marks(ws,g):
    ws=sorted([x for x in ws if isinstance(x,list) and x[0]],key=lambda x:x[1]);out=[]
    for i,(a,b) in enumerate(zip(ws,ws[1:])):
        x0,x1=a[1]+a[3],b[1];gap=x1-x0
        if gap<7 or gap>60 or not re.search(r"[A-Za-z0-9)%\]\"”’']$",a[0]) or not re.match(r"[A-Za-z0-9(\[\"“‘'+<>]",b[0]):continue
        if min(a[2]+a[4],b[2]+b[4])-max(a[2],b[2])<.5*min(a[4],b[4]):continue
        t=base(g,a) or base(g,b)
        if not t:continue
        y0,y1=t;h=y1-y0
        if not 8<=h<=30:continue
        X0=x0-1;c=g[max(0,y0-2):y1+5,X0:x1]
        if c.size<60:continue
        q=[z for z in comps(c) if z[0]>0 and z[0]+z[2]<c.shape[1]]          # whole marks only, nothing touching the words
        s=[(z[0]+X0,z[1]+max(0,y0-2),z[2],z[3],z[4]) for z in q if z[2]<=.42*h and z[3]<=.6*h]
        if len(q)!=len(s):continue
        lo=[z for z in s if abs(z[1]+z[3]-y1)<=.2*h+1];up=[z for z in s if .28*h<y1-(z[1]+z[3]/2)<.72*h]
        if len(s)!=2 or len(lo)!=1 or len(up)!=1:continue
        a_,b_=lo[0],up[0];mx=(a_[0]+a_[2]/2+b_[0]+b_[2]/2)/2
        if abs(a_[0]+a_[2]/2-b_[0]-b_[2]/2)<=1.6 and max(a_[3],b_[3])<=.36*h and max(a_[2],b_[2])<=.36*h and min(a_[4],b_[4])>=4 and min(a_[4],b_[4])>=.45*max(a_[4],b_[4]) and gap>=.55*h and x0+.18*gap<mx<x0+.82*gap:
            z=[min(a_[0],b_[0]),b_[1],max(a_[2],b_[2]),a_[1]+a_[3]-b_[1]];q=g[max(0,z[1]):z[1]+z[3],z[0]:z[0]+z[2]]
            if q.size and np.percentile(c,80)-q.min()>75:out.append((i,':',z,gap,h))
    return ws,out
if __name__=='__main__':
    import json,sys,random,collections,os
    A=[int(v) for v in sys.argv[1:3]];step=int(sys.argv[3]) if len(sys.argv)>3 else 1;C=collections.Counter();E=[]
    for n in range(A[0],A[1]+1,step):
        f=f'raw/final/{n:04d}.json'
        if not os.path.exists(f):continue
        g=cv2.imread(f'raw/str/{n:04d}.jpg',0).astype(np.int16)
        for l in json.load(open(f,encoding='utf8'))['lines']:
            r=marks(l,g)
            for i,m,z,gap,h in (r[1] if r else []):C[m]+=1;E.append((n,m,r[0][i],r[0][i+1],z,gap,h))
    print(C);json.dump(E,open('raw/t/marks.json','w',encoding='utf8'),default=int)
    random.seed(3)
    for m in ':':
        S=[e for e in E if e[1]==m];S=random.sample(S,min(72,len(S)));T=[]
        for n,_,a,b,z,gap,h in S:
            im=cv2.imread(f'raw/str/{n:04d}.jpg');x0=max(0,a[1]-40);c=im[max(0,a[2]-6):a[2]+a[4]+8,x0:b[1]+b[3]+20];f=30/c.shape[0]*1.3;c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)[:,:360];c=cv2.copyMakeBorder(c,2,2,0,365-c.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255));T.append(c)
        if T:
            while len(T)%4:T.append(np.full_like(T[0],255))
            hh=max(t.shape[0] for t in T);T=[cv2.copyMakeBorder(t,0,hh-t.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in T]
            cv2.imwrite(f'raw/t/marks_{dict(zip(":.,","cdk"))[m]}.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]))
