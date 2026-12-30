"""python tools/zoomedge.py OUT.jpg n[L|R][:y0-y1] ... : edge strips of raw/str, enlarged, side by side"""
import sys,re,cv2,numpy as np
S=[]
for a in sys.argv[2:]:
    m=re.match(r'(\d+)([LR])(?::(\d+)-(\d+))?(?:w(\d+))?$',a);im=cv2.imread(f'raw/str/{int(m[1]):04d}.jpg');h,w=im.shape[:2];y0,y1=(int(m[3]),int(m[4])) if m[3] else (0,h);k=int(m[5] or 330)
    c=im[y0:y1,w-k:w] if m[2]=='R' else im[y0:y1,:k];z=1.55;c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);cv2.putText(c,a,(4,20),0,.6,(0,0,255),2);S.append(c);S.append(np.full((c.shape[0],8,3),(0,0,255),np.uint8))
H=max(c.shape[0] for c in S);S=[cv2.copyMakeBorder(c,0,H-c.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for c in S];cv2.imwrite(sys.argv[1],np.hstack(S),[1,88])
