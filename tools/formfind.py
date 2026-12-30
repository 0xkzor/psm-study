"""find every formula (fraction bar, or a line with x 100 / x 1000) that is not yet inside an area -> raw/t/form.json"""
import cv2,json,glob,re,sys,os,numpy as np
hand={int(f[-7:-3]) for f in glob.glob('tools/hand/p*.md')};a,b=int(sys.argv[1]),int(sys.argv[2]);out=[]
for n in range(a,b+1):
    if n in (692,1013) or not os.path.exists(f'raw/tlist/{n:04d}.json'):continue
    p=n-12 if n<=635 else (n-11 if n<=691 else (n-12 if n<=1012 else n-13))
    if p in hand:continue
    g=cv2.imread(f'raw/str/{n:04d}.jpg',0);H,Wd=g.shape
    A=[x['box'] for x in json.load(open(f'raw/tlist/{n:04d}.json',encoding='utf8'))]
    inA=lambda cx,cy:any(q[0]-8<=cx<=q[2]+8 and q[1]-8<=cy<=q[3]+8 for q in A)
    W=[x for l in json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines'] for x in l if isinstance(x,list) and x[0]]
    bg=cv2.blur(g,(41,41));d=((bg.astype(int)-g)>30).astype(np.uint8)*255
    o=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((1,30),np.uint8));o=cv2.dilate(o,np.ones((3,15),np.uint8))
    k,_,st,_=cv2.connectedComponentsWithStats(o)
    mid=Wd*.485
    for x,y,w,h,ar in st[1:]:
        if w<40 or w>480 or h>22 or y<90 or y>H-60 or inA(x+w/2,y+h/2):continue
        up=[q for q in W if y-34<=q[2]+q[4]/2<=y-6 and q[1]<x+w+60 and q[1]+q[3]>x-60]
        dn=[q for q in W if y+h+6<=q[2]+q[4]/2<=y+h+34 and q[1]<x+w+60 and q[1]+q[3]>x-60]
        ins=lambda L:sum(1 for q in L if q[1]>=x-22 and q[1]+q[3]<=x+w+22)
        if up and dn and ins(up)==len(up) and ins(dn)>=len(dn)-0:out.append([n,p,int(x),int(y),int(w),'bar',' '.join(q[0] for q in up)[:60]+' / '+' '.join(q[0] for q in dn)[:60]])
    for l in json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines']:
        w=[x for x in l if isinstance(x,list) and x[0]];s=' '.join(x[0] for x in w);m=re.search(r'[x×X]\s?1[,.]?[0O]{2,3}\b|[x×X]\s?12[0O]{2}|^=|=$',s)
        if m and w:
            cx,cy=w[0][1]+w[0][3]/2,w[0][2]+w[0][4]/2
            if not inA(cx,cy) and not any(o_[0]==n and abs(o_[3]-cy)<45 and (o_[2]<mid)==(cx<mid) for o_ in out):out.append([n,p,int(w[0][1]),int(cy),int(w[-1][1]+w[-1][3]-w[0][1]),'txt',s[:120]])
json.dump(out,open(f'raw/t/form_{a}.json','w',encoding='utf8'),ensure_ascii=False)
print(a,b,len(out))
