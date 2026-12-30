# python tools/prep.py KIND OUTDIR A B : prepared copy of every photo for a reader. Resumable.
# r5 = straightened page, pen underlines lifted out, squeezed edge stretched, flattened x2.5
# r1 = grey x2 cubic; r2 = grey x2.5 sharpened; r3 = background flattened + strokes darkened x3
import cv2,os,sys,numpy as np
kind,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);cv2.setNumThreads(1)
import ctypes;ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
os.makedirs(out,exist_ok=True)
F={'r0':1.0,'r1':2.0,'r2':2.5,'r3':3.0,'r5':2.5}[kind]
pages=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else range(a,b+1)
for n in pages:
    o=f'{out}/{n:04d}.jpg'
    if os.path.exists(o):continue
    if kind in('r1','r0'):g=cv2.imread(f'raw/jpg/{n:04d}.jpg',0)
    elif kind=='r5':   # pen lines lifted out, squeezed edge stretched (clean.py); the column map is kept in raw/xs
        sys.path.insert(0,'tools');import clean;g,xs,_,_=clean.clean(n);os.makedirs('raw/xs',exist_ok=True);np.save(f'raw/xs/{n:04d}.npy',xs.astype(np.float32))
    else:   # r2, r3 read the straightened page
        sys.path.insert(0,'tools');import dewarp;g=cv2.cvtColor(dewarp.run(n,'')[0],cv2.COLOR_BGR2GRAY)
    if kind in('r3','r5'):
        f=g.astype(np.float32);bg=cv2.GaussianBlur(f,(0,0),18);g=np.clip(f/bg*238,0,255).astype(np.uint8)
    x=cv2.resize(g,None,fx=F,fy=F,interpolation=cv2.INTER_CUBIC if kind not in('r3','r5') else cv2.INTER_LANCZOS4)
    if kind=='r2':
        bl=cv2.GaussianBlur(x,(0,0),2.5);x=cv2.addWeighted(x,1.7,bl,-0.7,0)
    if kind in('r3','r5'):
        x=(255*((x.astype(np.float32)/255)**1.8)).astype(np.uint8)
    cv2.imwrite(o+'.tmp.jpg',x,[cv2.IMWRITE_JPEG_QUALITY,93]);os.replace(o+'.tmp.jpg',o)
