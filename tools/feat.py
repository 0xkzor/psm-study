"""Colour features of each straightened page: tinted boxes (tables, flow-chart cells) and rules. python tools/feat.py A B [p,p] -> raw/feat/NNNN.json ; straight colour page -> raw/str/NNNN.jpg"""
import cv2,json,os,sys,numpy as np
sys.path.insert(0,'tools');import dewarp
cv2.setNumThreads(1)
def tint(im):
    """1 where the paper is tinted (cream / orange / yellow) compared with the page's own white"""
    h,w=im.shape[:2];sm=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA)
    # paper colour under the print: local maximum of brightness, then smoothing
    bg=cv2.dilate(sm,np.ones((7,7),np.uint8));bg=cv2.GaussianBlur(bg,(0,0),3).astype(np.int16);B,R=bg[...,0],bg[...,2]
    d=R-B;c=d[int(.1*h/2):int(.95*h/2),int(.08*w/2):int(.92*w/2)];ref=np.percentile(c,30)
    m=((d-ref>13)&(d>14)&(R>140)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((11,11),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));return cv2.resize(m,(w,h),interpolation=cv2.INTER_NEAREST)
def boxes(im):
    h,w=im.shape[:2];m=tint(im);k,lab,st,_=cv2.connectedComponentsWithStats(m,8);B=[]
    for i in range(1,k):
        x,y,ww,hh,a=[int(v) for v in st[i]]
        if ww<.05*w or hh<14 or a<.45*ww*hh:continue
        if y<.06*h and hh<.05*h:continue
        if (x<=2 or x+ww>=w-2) and ww<.09*w:continue        # table cloth / finger at the photo's edge
        B.append([x,y,x+ww,y+hh,round(a/(ww*hh),2)])
    return B
def merge(B,g=26):
    """pieces of one tinted box -> one box"""
    B=[b[:4]+[b[4]] for b in B];ch=True
    while ch:
        ch=False
        for i in range(len(B)):
            for k in range(i+1,len(B)):
                a,b=B[i],B[k]
                if a[0]-g<b[2] and b[0]-g<a[2] and a[1]-g*1.6<b[3] and b[1]-g*1.6<a[3]:
                    B[i]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3]),1];B.pop(k);ch=True;break
            if ch:break
    return B
if __name__=='__main__':
    P=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(int(sys.argv[1]),int(sys.argv[2])+1)
    os.makedirs('raw/feat',exist_ok=True);os.makedirs('raw/str',exist_ok=True)
    for n in P:
        if not os.path.exists(f'raw/r1/{n:04d}.json') or os.path.exists(f'raw/feat/{n:04d}.json') and len(sys.argv)<4:continue
        im,c,a=dewarp.run(n,'');cv2.imwrite(f'raw/str/{n:04d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,90])
        json.dump(dict(n=n,bend=round(a,1),boxes=boxes(im)),open(f'raw/feat/{n:04d}.json','w'))
