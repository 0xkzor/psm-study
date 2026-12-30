"""Straighten a bent page: the slope of the text lines (word boxes of reader r1) is fitted with a smooth field f(x,y); the photo is shifted vertically by it.
python tools/dewarp.py OUTDIR A B [p,p,..] : raw/jpg/NNNN.jpg + raw/r1/NNNN.json -> OUTDIR/NNNN.jpg (grey PNG-quality jpg, same size) ; field saved in raw/warp/NNNN.json"""
import json,os,sys,cv2,numpy as np
cv2.setNumThreads(1)
PX=[1,2,3,4,5];PY=[0,1,2,3]
def basis(x,y):  # x,y in 0..1 ; returns f-basis
    return np.stack([x**i*y**j for i in PX for j in PY],-1)
def dbasis(x,y):
    return np.stack([i*x**(i-1)*y**j for i in PX for j in PY],-1)
def slopes(j):
    W,H=j['w'],j['h'];S=[]
    for l in j['lines']:
        ws=[w for w in l if len(w[0])>=2]
        # descender / ascender aware: bottom of words without descenders, top otherwise ignored
        b=[]
        for w in ws:
            t=w[0];base=w[2]+w[4]
            if any(c in t for c in 'gjpqyQ,;()[]/|{}'):continue
            if not t.strip('.-–:'):continue
            b.append((w[1]+w[3]/2,base))
        for a,c in zip(b,b[1:]):
            dx=c[0]-a[0]
            if 0<dx<0.25*W:S.append(((a[0]+c[0])/2/W,(a[1]+c[1])/2/H,(c[1]-a[1])/dx*W/H,dx/W))   # slope in unit coords
    return np.array(S)
def fit(j):
    S=slopes(j)
    if len(S)<60:return None
    A=dbasis(S[:,0],S[:,1]);b=S[:,2];w0=S[:,3]/S[:,3].mean();w=w0.copy();lam=1e-3
    for _ in range(12):
        sw=np.sqrt(w)[:,None];M=A*sw
        c=np.linalg.solve(M.T@M+lam*len(S)*np.diag([0.01*(i+j_) for i in PX for j_ in PY]),M.T@(b*sw[:,0]))
        r=np.abs(A@c-b);s=max(np.median(r)*1.5,1e-4);w=w0*np.where(r<s,1,s/np.maximum(r,1e-9))
    return c
def field(c,w,h,step=8):
    xs=np.arange(0,w+step,step);ys=np.arange(0,h+step,step);X,Y=np.meshgrid(xs/w,ys/h)
    f=(basis(X,Y)@c)*h      # px shift of the line at (x,y) from its height at x=0
    mid=(basis(np.full_like(X,.5),Y)@c)*h
    return f-mid
def maps(c,w,h):
    f=cv2.resize(field(c,w,h).astype(np.float32),(w+8,h+8),interpolation=cv2.INTER_LINEAR)[:h,:w]
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    # out(x,y) = in(x, y+f(x,y_in)) ; two fixed point steps
    Yin=Y+f
    for _ in range(6):
        fi=cv2.remap(f,X,np.clip(Yin,0,h-1),cv2.INTER_LINEAR);Yin=Y+fi
    return X,Yin
def run(n,out,pad=0):
    j=json.load(open(f'raw/r1/{n:04d}.json',encoding='utf8'));c=fit(j)
    im=cv2.imread(f'raw/jpg/{n:04d}.jpg');h,w=im.shape[:2]
    if c is None:return im,None,0
    f=field(c,w,h);amp=float(np.percentile(np.abs(f),98))
    if amp>0.12*h:return im,None,amp
    X,Yin=maps(c,w,h);return cv2.remap(im,X,Yin,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),c,amp
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);P=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(int(sys.argv[2]),int(sys.argv[3])+1)
    for n in P:
        im,c,a=run(n,out);cv2.imwrite(f'{out}/{n:04d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,95]);print(n,'bend px',round(a,1),'' if c is not None else 'NOT straightened')
