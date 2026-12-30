# corner with the printed page number of every page, to check by eye: python tools/numsheet.py OUT A B
import cv2,numpy as np,sys
out,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
rows=[];row=[]
for n in range(a,b+1):
    im=cv2.imread(f'raw/str/{n:04d}.jpg');h,w=im.shape[:2]
    s=im[:int(h*.062)]
    l=cv2.resize(s[:,:int(w*.16)],(120,60));r=cv2.resize(s[:,int(w*.84):],(120,60))
    c=np.hstack([l,r]);c=cv2.copyMakeBorder(c,16,2,0,4,cv2.BORDER_CONSTANT,value=(255,255,255))
    cv2.putText(c,str(n),(90,13),0,.45,(0,0,255),1);row.append(c)
    if len(row)==10:rows.append(np.hstack(row));row=[]
if row:
    while len(row)<10:row.append(np.full_like(row[0],255))
    rows.append(np.hstack(row))
cv2.imwrite(out,np.vstack(rows))
