# python tools/sheet.py OUT.jpg COLS CELLW page page ... : contact sheet of whole pages (PDF page numbers)
import sys,cv2,numpy as np
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);P=[int(x) for x in sys.argv[4:]];C=[]
for n in P:
    im=cv2.imread(f'raw/jpg/{n:04d}.jpg');h=int(im.shape[0]*w/im.shape[1]);im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    im=cv2.copyMakeBorder(im,26,max(0,int(w*1.45)-h),2,2,cv2.BORDER_CONSTANT,value=(255,255,255));cv2.putText(im,str(n),(4,20),0,.7,(0,0,255),2);C.append(im)
H=max(i.shape[0] for i in C);C=[cv2.copyMakeBorder(i,0,H-i.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for i in C]
while len(C)%c:C.append(np.full_like(C[0],255))
cv2.imwrite(o,np.vstack([np.hstack(C[i:i+c]) for i in range(0,len(C),c)]),[cv2.IMWRITE_JPEG_QUALITY,85])
