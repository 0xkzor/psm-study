"""python tools/grid.py OUT.jpg pages... : pages with found areas and a px grid, to write tools/reg.py lines from (K pages per row, env K, default 3)"""
import sys,cv2,numpy as np,os;sys.path.insert(0,'tools');import layout
K=int(os.environ.get('K',3));W=int(1650/K);C=[]
for n in map(int,sys.argv[2:]):
    B,A=layout.blocks(n);im=A['im'].copy();f=W/im.shape[1]
    for b in B:
        if b['kind'] in('table','table?','box','fig'):x=b['box'];cv2.rectangle(im,(x[0],x[1]),(x[2],x[3]),{'table':(0,160,0),'box':(0,0,255),'fig':(255,0,0),'table?':(0,140,255)}[b['kind']],5)
    h,w=im.shape[:2];im=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
    for y in range(100,h,100):cv2.line(im,(0,int(y*f)),(14,int(y*f)),(0,0,255),1);cv2.putText(im,str(y),(0,int(y*f)-2),0,.36,(0,0,255),1)
    for x in range(100,w,100):cv2.line(im,(int(x*f),0),(int(x*f),10),(255,0,0),1);cv2.putText(im,str(x),(int(x*f)-10,20),0,.34,(255,0,0),1)
    cv2.putText(im,str(n),(30,40),0,.9,(200,0,200),2);C.append(im)
H=max(c.shape[0] for c in C);C=[np.vstack([c,np.full((H-c.shape[0],c.shape[1],3),255,np.uint8)]) if c.shape[0]<H else c for c in C]
while len(C)%K:C.append(np.full((H,W,3),255,np.uint8))
C=[c[:,:W] if c.shape[1]>=W else np.hstack([c,np.full((H,W-c.shape[1],3),255,np.uint8)]) for c in C]
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(C[i:i+K]) for i in range(0,len(C),K)]))
