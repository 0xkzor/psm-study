"""Second look at raw/endink: keeps only places with letter-shaped ink (no speckle of the dark spine). -> raw/endink2.json {page+col+side: [[y,text,score]]}"""
import json,glob,sys,collections
import cv2,numpy as np
R={}
for f in sorted(glob.glob('raw/endink/*.json')):
    n=int(f[-9:-5]);O=[o for o in json.load(open(f,encoding='utf8')) if o[7]>=10]
    if not O:continue
    im=cv2.imread(f'raw/str/{n:04d}.jpg',0);h,w=im.shape
    W=[x for l in json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines'] for x in l if isinstance(x,list) and x[0]];hh=float(np.median([x[4] for x in W]))
    for o in O:
        side,x0,y0,x1,y1,t,col,s=o;a,b=max(0,x0-2),min(w,x1+3);z=cv2.GaussianBlur(im[max(0,y0):y1,a:b],(3,3),0)
        if z.size<30:continue
        bg=np.percentile(im[max(0,y0-8):y1+8,max(0,a-10):b+10],80);m=(bg-z.astype(float)>60).astype(np.uint8)
        # words already read are left out
        for x in W:
            if x[1]<b and x[1]+x[3]>a and abs(x[2]+x[4]/2-(y0+y1)/2)<1.6*hh:m[max(0,int(x[2]-.18*hh)-max(0,y0)):max(0,int(x[2]+x[4]+.18*hh)-max(0,y0)),max(0,int(x[1])-a-1):max(0,int(x[1]+x[3])-a+2)]=0
        k,lab,st,_=cv2.connectedComponentsWithStats(m,8);tot=0
        for q in st[1:]:
            if .4*hh<=q[3]<=1.5*hh and 2<=q[2]<=2.6*hh and q[4]>=.16*q[2]*q[3]:tot+=q[2]
        if tot>=.5*hh:R.setdefault(f'{n}{col}{side}',[]).append([int((y0+y1)/2),t,round(tot/hh,1)])
json.dump(R,open('raw/endink2.json','w',encoding='utf8'),ensure_ascii=False)
C=collections.Counter({k:len(v) for k,v in R.items()});print(sum(C.values()),len(C));print([(t,sum(v>=t for v in C.values())) for t in (1,2,3,4,5,6,8,10,15)]);print(C.most_common(120))
