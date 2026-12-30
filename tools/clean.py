"""Helper for the third reader: takes the straightened page (raw/str), lifts out long thin pen underlines and stretches the squeezed words beside the spine.
clean(n) -> (grey picture, xs) ; xs = x on the page (px) for every column of the new picture (so boxes can be moved back)"""
import cv2,json,os,re,numpy as np
CW={**{c:.5 for c in "fijltI.,:;'!|()[]-"},**{c:1.5 for c in 'mwMW'},**{c:1.25 for c in 'ABCDEFGHJKLNOPQRSTUVXYZ&%'}}
def tw(t):return sum(CW.get(c,1.) for c in t)
def penless(g):
    """long nearly level thin strokes -> removed; ink that crosses the stroke (tails of g, p, y) is kept"""
    h,w=g.shape;f=g.astype(np.float32);bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((7,7),np.uint8)),(0,0),9).astype(np.float32);d=(f<bg*.74).astype(np.float32);N=51;mask=np.zeros((h,w),np.uint8)
    for a in np.arange(-.16,.161,.032):          # small tilts: the page is sheared, then a level run is looked for
        M=np.float32([[1,0,0],[a,1,-a*w/2]]);q=cv2.warpAffine(d,M,(w,h),flags=cv2.INTER_NEAREST) if abs(a)>1e-6 else d
        c=(cv2.blur(q,(N,1),borderType=cv2.BORDER_CONSTANT)>=.93).astype(np.uint8)
        if c.any():
            c=cv2.dilate(c,np.ones((1,N),np.uint8));mask|=cv2.warpAffine(c,M,(w,h),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP) if abs(a)>1e-6 else c
    mask&=(d>0).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(mask,8);ok=np.zeros(n,bool)
    for i in range(1,n):
        x,y,ww,hh,ar=st[i];ok[i]=ww>=N-2 and ar/ww<8.5
    mask=ok[lab].astype(np.uint8);tot=int(st[1:,2][ok[1:]].sum()) if n>1 else 0
    if tot<60:return g,0
    m=cv2.dilate(mask,np.ones((3,3),np.uint8));ink=((d>0)&(m==0)).astype(np.uint8)
    # a column of the stroke with ink right above and right below = a letter part passing through
    up=np.zeros_like(ink);dn=np.zeros_like(ink);t=12
    a=ink.copy();b=ink.copy()
    for _ in range(t):
        a=np.where((np.roll(a,1,0)>0)&(m==1),1,a).astype(np.uint8);b=np.where((np.roll(b,-1,0)>0)&(m==1),1,b).astype(np.uint8)
    keep=(a&b&m);kill=(m==1)&(keep==0)
    return np.where(kill,bg,g).astype(np.uint8),tot
def squeeze(n,w):
    """how narrow the words are, by place across the page (1 = normal), from the first votes / reader r1"""
    f=f'raw/voted/{n:04d}.json'
    P=json.load(open(f,encoding='utf8'));X=[]
    for l in P['lines']:
        q=[x for x in l if isinstance(x,list) and x[5]>=2 and len(x[0])>=2 and re.search('[A-Za-z]{2}',x[0]) and x[4]<34]
        if len(q)<3:continue
        r=[x[3]/tw(x[0]) for x in q];m=np.median(r)
        X+=[(x[1]+x[3]/2,a/m) for x,a in zip(q,r)]
    if len(X)<150:return None
    X=np.array(X);e=np.arange(0,w+1,25.);c=np.ones(len(e)-1)
    for i in range(len(c)):
        s=X[(X[:,0]>=e[i]-6)&(X[:,0]<e[i+1]+6),1]
        c[i]=np.median(s) if len(s)>=9 else np.nan
    ok=np.nonzero(~np.isnan(c))[0]
    if len(ok)<10:return None
    c=np.interp(np.arange(len(c)),ok,c[ok]);c=np.convolve(np.pad(c,1,mode='edge'),[.25,.5,.25],'valid');c/=np.median(c);return (e[:-1]+e[1:])/2,c
def clean(n):
    g=cv2.imread(f'raw/str/{n:04d}.jpg',0);h,w=g.shape;g,pen=penless(g);s=squeeze(n,w)
    if s is None:return g,np.arange(w,dtype=np.float32),pen,1.
    z=np.interp(np.arange(w),s[0],s[1])
    # the last words sit further out than the last measured bin: carry the trend on
    st=np.clip(1/np.clip(z,.4,1.),1,2.2);st=np.where(st<1.06,1,st)
    X=np.cumsum(st);W=int(X[-1]);xs=np.interp(np.arange(W),X,np.arange(w)).astype(np.float32)
    o=cv2.remap(g,np.tile(xs,(h,1)),np.tile(np.arange(h,dtype=np.float32)[:,None],(1,W)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);return o,xs,pen,float(st.max())
if __name__=='__main__':
    import sys
    for n in map(int,sys.argv[1:]):
        o,xs,p,m=clean(n);print(n,'pen px',p,'max stretch',round(m,2),o.shape);cv2.imwrite(f'raw/t/c{n}.png',o)
