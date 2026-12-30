"""Voted words + colours -> blocks of one page in reading order.
blocks(n) -> list of dict(kind= h1|h2|h3|p|li|cap|table|fig|box|ref , text, box, col, ...)"""
import json,re,os,sys,cv2,numpy as np
sys.path.insert(0,'tools');import feat
CAPT=re.compile(r'^T\s?A\s?B\s?L\s?E\s*[-–]?\s*([0-9IlOoS]{1,3}\s*(?:[-–(]?\s*[A-Da-d]\)?)?)?\s*[.:]?$')
CAPF=re.compile(r'^F\s?[Il1|]\s?[GCO6]?\s?S?\s*[.,:]?\s*([0-9IlOo]{1,3}\s*(?:\(?[A-Da-d]\)?)?)?\s*[.:]?$')
CAPF2=re.compile(r'^F\s?[Il1|]\s?G\s?S?\s*[.,:]?\s*([0-9]{1,3}\s*(?:\(?[A-Da-d]\)?)?)\s*[.:]?\s+([A-Z(].*)$')
LI=re.compile(r'^(\(?(?:\d{1,2}|[ivxl]{1,5}|[a-z]|[A-Z])[.)]|[-–—•·*]|\((?:\d{1,2}|[ivxl]{1,5}|[a-z])\))\s')
def ov(a,b):
    return max(0,min(a[2],b[2])-max(a[0],b[0]))
def dashes(ws,g):
    """a dash between two words that no reader gave: a flat short stroke at half letter height, alone in a wide word space"""
    ws=sorted(ws,key=lambda x:x[1]);out=[]
    for a,b in zip(ws,ws[1:]+[None]):
        out.append(a)
        if b is None:break
        x0,x1=a[1]+a[3]+1,b[1]-1
        if not 14<=x1-x0<=75 or re.search(r'[-–—]$',a[0]) or re.match(r'[-–—]',b[0]):continue
        yb=(a[2]+a[4]+b[2]+b[4])/2;ha=max(12.,(a[4]+b[4])/2);y0,y1=int(min(a[2],b[2])),int(max(a[2]+a[4],b[2]+b[4]));c=g[max(0,y0):y1,max(0,x0):x1]
        if c.size<100:continue
        bg=np.percentile(c,75);m=(c<bg-55).astype(np.uint8);k,_,st,_=cv2.connectedComponentsWithStats(m,8);q=[z for z in st[1:] if z[4]>=6]
        if len(q)!=1:continue
        X,Y,W,H,_a=q[0];mid=y0+Y+H/2
        if 7<=W<=26 and H<=6 and W>=2*H and X>=2 and X+W<=c.shape[1]-2 and .30*ha<yb-mid<.62*ha:out.append(['–',int(x0+X),int(y0+Y),int(W),int(H),3,[]])
    return out
def lead(ws,g):
    """a dash at the start of a line (list) that no reader gave: a flat short stroke at half letter height, alone, left of the first letter"""
    ws=sorted(ws,key=lambda x:x[1]);a=ws[0]
    if re.match(r'[-–—•·*«»]',a[0]) or not re.match(r"[A-Za-z0-9(\"“'‘<>]",a[0]):return ws
    hs=[x for x in ws if 9<=x[4]<=34][:4]
    if not hs:return ws
    ha=max(12.,float(np.median([x[4] for x in hs])));q=hs[0];y0,y1=int(q[2]-2),int(q[2]+q[4]+2);x0=max(0,int(a[1]-3.2*ha));x1=int(a[1]+2.6*ha);c=g[max(0,y0):y1,x0:x1]
    if c.size<200:return ws
    bg=np.percentile(c,75);m=(c<bg-50).astype(np.uint8);k,_,st,_=cv2.connectedComponentsWithStats(m,8);S=sorted([z for z in st[1:] if z[4]>=6],key=lambda z:z[0])
    if len(S)<2:return ws
    X,Y,W,H,_a=S[0];n=S[1];mid=max(0,y0)+Y+H/2;yb=q[2]+q[4]
    if .42*ha<=W<=1.5*ha and H<=max(4,.3*ha) and W>=2*H and X>=2 and n[0]-(X+W)>=.45*ha and n[3]>=.45*ha and .22*ha<yb-mid<.72*ha and n[0]+x0>a[1]-.6*ha:
        nx=int(n[0]+x0)
        if a[1]<nx-4:a=[a[0],nx,a[2],max(3,a[3]-(nx-a[1])),a[4]]+a[5:];ws=[a]+ws[1:]
        return [['–',int(X+x0),int(max(0,y0)+Y),int(W),int(H),3,[]]]+ws
    return ws
def lines(P,im):
    """voted lines with box, ink colour, text"""
    out=[];ref=None
    I=im.astype(np.int16);rb=I[...,2]-I[...,0];gray=I.sum(-1)//3
    for l in P['lines']:
        ws=lead(dashes([x for x in l if isinstance(x,list)],gray),gray)
        if len(ws)==1 and re.fullmatch(r'[Il1|!\[\]]',ws[0][0]) and ws[0][3]<=7 and ws[0][4]>=30:continue
        if len(ws)>1:       # a piece of a border line read as a letter
            mh=float(np.median([x[4] for x in ws]));ws=[x for x in ws if not(re.fullmatch(r'[Il1|!\[\]]',x[0]) and x[3]<=7 and x[4]>1.45*mh)] or ws
        b=[min(x[1] for x in ws),min(x[2] for x in ws),max(x[1]+x[3] for x in ws),max(x[2]+x[4] for x in ws)]
        t=' '.join(x[0] for x in ws).strip()
        if not t:continue
        y0,y1,x0,x1=max(0,b[1]),max(1,b[3]),max(0,b[0]),max(1,b[2]);g=gray[y0:y1,x0:x1];c=rb[y0:y1,x0:x1]
        ink=0.;bold=0.
        if g.size>50:
            bg=np.percentile(g,85);mk=g<bg-70
            if mk.sum()>15:
                ink=float(np.median(c[mk])-np.median(c[~mk]) if (~mk).sum() else np.median(c[mk]));bold=float(mk.mean())
        out.append(dict(t=t,ws=ws,box=b,ink=round(ink,1),bold=round(bold,3),hh=float(np.median([x[4] for x in ws])),add=l[0][-1] if isinstance(l[0][-1],str) else ''))
    return out
def heading_colour(l):return l['ink']>8
def caps(t):
    s=re.sub(r'[^A-Za-z]','',t);return len(s)>=3 and sum(c.isupper() for c in s)>=.9*len(s)
def tinted(im,two,gx,P):
    """table / box areas: rows of a column where a good part of the paper is tinted. White paper = 0"""
    h,w=im.shape[:2];sm=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA);bg=cv2.dilate(sm,np.ones((5,5),np.uint8)).astype(np.float32);D=(bg[...,2]-bg[...,0])>6
    E=P.get('margins');lm=lambda y:float(np.polyval(E[0][::-1],y/h)) if E else .06*w;rm=lambda y:float(np.polyval(E[1][::-1],y/h)) if E else .95*w
    def prof(a,b):
        p=np.zeros(h//2)
        for i in range(h//2):
            x0,x1=int(max(0,a(2*i))/2),int(min(w,b(2*i))/2);p[i]=D[i,x0:x1].mean() if x1-x0>10 else 0
        return np.convolve(p,np.ones(9)/9,'same')
    def segs(p):
        lo=float(np.percentile(p[int(.08*h/2):int(.95*h/2)],35));th=max(.075,1.6*lo+.06);on=p>th;out=[];i=0
        gap=9
        while i<len(p):
            if on[i]:
                j=i;miss=0;k=i
                while k<len(p) and miss<=gap:
                    if on[k]:j=k;miss=0
                    else:miss+=1
                    k+=1
                if (j-i)*2>=44 and p[i:j+1].max()>max(.3,2.2*lo) and 2*j>.085*h:out.append((2*i,2*j+2,float(p[i:j+1].mean())))
                i=k
            else:i+=1
        res=[]
        for a in out:
            if res:
                q=res[-1];mdl=p[q[1]//2:max(q[1]//2+1,a[0]//2)]
                if (a[0]-q[1]<34 and mdl.mean()>.02) or (a[0]-q[1]<110 and mdl.mean()>.045+lo and np.percentile(mdl,20)>.02+lo):
                    res[-1]=(q[0],a[1],max(q[2],a[2]));continue
            res.append(a)
        return res
    mid=lambda y:gx(y) if two else .5*w
    if not two:return [[int(max(0,lm((a+b)/2)-8)),a,int(min(w,rm((a+b)/2)+8)),b] for a,b,_ in segs(prof(lm,rm))]
    Ls=segs(prof(lambda y:lm(y),lambda y:mid(y)-14));Rs=segs(prof(lambda y:mid(y)+14,lambda y:rm(y)));out=[];ur=set()
    for a,b,_ in Ls:
        m=None
        for k,(c,d,_) in enumerate(Rs):
            if k in ur:continue
            it=min(b,d)-max(a,c)
            if it>.72*max(b-a,d-c):
                y0,y1=max(a,c),min(b,d);G=[D[int(y/2),int((mid(y)-9)/2):int((mid(y)+9)/2)].mean() for y in range(y0,y1,4)]
                if np.mean(np.array(G)>.25)>.45:m=k;break
        if m is not None:
            c,d,_=Rs[m];ur.add(m);y=(a+b)/2;out.append([int(max(0,lm(y)-8)),min(a,c),int(min(w,rm(y)+8)),max(b,d)])
        else:y=(a+b)/2;out.append([int(max(0,lm(y)-8)),a,int(mid(y)-3),b])
    for k,(c,d,_) in enumerate(Rs):
        if k not in ur:y=(c+d)/2;out.append([int(mid(y)+3),c,int(min(w,rm(y)+8)),d])
    return out
def rules(im,b):
    """y of the horizontal ruled lines inside box b"""
    x0,y0,x1,y1=[int(v) for v in b];c=im[max(0,y0):y1,max(0,x0):x1]
    if c.shape[0]<8 or c.shape[1]<40:return []
    c=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY);bg=cv2.medianBlur(c,21);d=(bg.astype(int)-c>18).astype(np.uint8);k=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((1,35),np.uint8));k=cv2.dilate(k,np.ones((5,1),np.uint8));p=k.mean(1);Y=[];i=0
    while i<len(p):
        if p[i]>.55:
            j=i
            while j<len(p) and p[j]>.55:j+=1
            Y.append(y0+(i+j)//2);i=j
        else:i+=1
    return Y
def vlines(im):
    """long straight upright lines (table borders): [(x,y0,y1)]"""
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);b=cv2.blur(g,(1,3));h,w=g.shape;p=np.pad(b,((0,0),(5,5)),mode='edge')
    d=np.minimum(np.minimum(p[:,1:1+w],p[:,2:2+w]),np.minimum(p[:,8:8+w],p[:,9:9+w]))-b
    m=cv2.dilate((d>9).astype(np.uint8),np.ones((1,3),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((4,1),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((42,1),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((61,5),np.uint8));k,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    return [(int(q[0]+q[2]/2),int(q[1]),int(q[1]+q[3])) for q in st[1:] if q[2]<30 and q[3]>=66]
def framed(im,R,two,gx,xl,xr):
    """tint areas + border lines -> whole tables"""
    h,w=im.shape[:2];V=[v for v in vlines(im) if xl-34<v[0]<xr+34 and v[2]>.05*h];G=[];used=set()
    for i,a in enumerate(V):
        if i in used:continue
        g=[i]
        for j,b in enumerate(V):
            if j!=i and j not in used and abs(a[1]-b[1])<32 and abs(a[2]-b[2])<32 and a[2]-a[1]>80:g.append(j)
        if len(g)<2:continue
        q=[V[k] for k in g];ym=(q[0][1]+q[0][2])/2
        parts=[q]
        if two:
            c=gx(ym);L=[v for v in q if v[0]<c];Rr=[v for v in q if v[0]>=c]
            if L and Rr:
                y0=min(v[1] for v in q);y1=max(v[2] for v in q)
                across=rules(im,[c-28,y0-14,c+28,y0+18]) or rules(im,[c-28,y1-18,c+28,y1+14])
                if not across:parts=[L,Rr]
        for z in parts:
            if len(z)<2 or max(v[0] for v in z)-min(v[0] for v in z)<.2*w:continue
            G.append([min(v[0] for v in z)-2,int(np.median([v[1] for v in z]))-3,max(v[0] for v in z)+3,int(np.median([v[2] for v in z]))+4])
            for k in g:
                if V[k] in z:used.add(k)
    # join tint areas with the frames they lie in
    out=[]
    for f in G:
        if any(min(f[2],o[2])-max(f[0],o[0])>.7*(f[2]-f[0]) and min(f[3],o[3])-max(f[1],o[1])>.7*(f[3]-f[1]) for o in out):continue
        keep=[];hit=[]
        for r in R:
            ix=min(f[2],r[2])-max(f[0],r[0]);iy=min(f[3],r[3])-max(f[1],r[1]);(hit if ix>.55*(r[2]-r[0]) and iy>.5*(r[3]-r[1]) else keep).append(r)
        big=[r for r in keep if min(f[2],r[2])-max(f[0],r[0])>.8*(f[2]-f[0]) and min(f[3],r[3])-max(f[1],r[1])>.8*(f[3]-f[1])]
        if big:continue
        top=rules(im,[f[0]+8,f[1]-12,f[2]-8,f[1]+16]);bot=rules(im,[f[0]+8,f[3]-18,f[2]-8,f[3]+12])
        if not hit and not (top and bot):continue
        R=keep
        for r in hit:
            if r[1]<f[1]-4 and r[3]<=f[3]+30 and f[1]-r[1]<60:f[1]=r[1]
            if r[3]>f[3]+4 and f[3]-r[1]>0 and r[3]-f[3]<60:f[3]=r[3]
        out.append(f)
    # one border line only: the area reaches as far as the line
    for r in R:
        for x,a,b in V:
            if (abs(x-r[0])<26 or abs(x-r[2])<26) and min(b,r[3])-max(a,r[1])>.5*min(b-a,r[3]-r[1]) and not any(min(o[2],r[2])-max(o[0],r[0])>40 and min(o[3],max(b,r[3]))-max(o[1],min(a,r[1]))>30 for o in out):r[1]=min(r[1],a);r[3]=max(r[3],b)
        same=[o for o in out if min(o[2],r[2])-max(o[0],r[0])>.6*(r[2]-r[0]) and min(o[3],r[3])-max(o[1],r[1])>.5*(r[3]-r[1])]
        if not same:out.append(r)
    out.sort(key=lambda r:r[1]);return out
_H=None
_T=None
def tnum():
    global _T
    if _T is None:_T=json.load(open('tools/tnum.json',encoding='utf8')) if os.path.exists('tools/tnum.json') else {}
    return _T
def hand():
    global _H
    if _H is None:_H=json.load(open('tools/regions.json',encoding='utf8')) if os.path.exists('tools/regions.json') else {}
    return _H
_S=None
def starts():
    global _S
    if _S is None:
        from pagemap import pdf
        _S={pdf(c[2]) for c in json.load(open('tools/chapters.json',encoding='utf8'))['chapters']}
    return _S
_G=None
def ghosts():
    """stray pieces of a word at a column edge, read twice (tools/ghost.json, made by raw/t/ghosts.py)"""
    global _G
    if _G is None:_G=json.load(open('tools/ghost.json',encoding='utf8')) if os.path.exists('tools/ghost.json') else {}
    return _G
def analyse(n,debug=False):
    P=json.load(open(f'raw/final/{n:04d}.json' if os.path.exists(f'raw/final/{n:04d}.json') and not os.environ.get('VOTED') else f'raw/voted/{n:04d}.json',encoding='utf8'));F=json.load(open(f'raw/feat/{n:04d}.json'));im=cv2.imread(f'raw/str/{n:04d}.jpg');h,w=im.shape[:2]
    gh=ghosts().get(str(n))
    if gh:P['lines']=[q for q in ([x for x in l if not (isinstance(x,list) and len(x)>2 and any(abs(x[1]-g0[0])<3 and abs(x[2]-g0[1])<3 and x[0]==g0[2] for g0 in gh))] for l in P['lines']) if any(isinstance(x,list) and x[0] for x in q)]
    L=lines(P,im);g=P.get('gutter') or [w/2,0.]
    two=P.get('gutter') is not None
    gx=lambda y:g[0]+g[1]*(y-h/2)
    # running header: page number + title in the top band
    head=[];body=[]
    hy=[(l['box'][1]+l['box'][3])/2 for l in L if (l['box'][1]+l['box'][3])/2<.05*h+6 and (re.fullmatch(r'\d{1,4}',l['t']) or caps(l['t']))];hy=float(np.median(hy)) if hy else None
    for l in L:
        yc=(l['box'][1]+l['box'][3])/2;t=l['t']
        if hy is not None and yc>hy+19:body.append(l);continue
        if hy is not None and abs(yc-hy)<13 and len(l['ws'])<9:head.append(l);continue
        if yc<.078*h and not CAPT.match(t) and l['ink']*0==0 and (re.fullmatch(r'\d{1,4}',t) or (caps(t) and yc<.05*h+6) or len(re.sub(r'\W','',t))<4 or (l['ink']>12 and yc<.06*h) ):head.append(l);continue
        body.append(l)
    L=body
    R=tinted(im,two,gx,P)
    def headbox(b):
        q=[l for l in L if b[0]-5<=(l['box'][0]+l['box'][2])/2<=b[2]+5 and b[1]-8<=(l['box'][1]+l['box'][3])/2<=b[3]+8]
        k=sum(len(l['t']) for l in q);good=sum(len(l['t']) for l in q if heading_colour(l) or (caps(l['t']) and l['ink']>5))
        if b[3]-b[1]<135 and q and len(q)<=5 and all(caps(l['t']) for l in q) and any(heading_colour(l) for l in q):return True
        return b[3]-b[1]<95 and q and len(q)<=5 and good>=.85*k and any(len(l['t'])>5 for l in q)
    R=[b for b in R if not headbox(b)]
    xx=[l['box'][0] for l in L],[l['box'][2] for l in L]
    if len(L)>12:R=framed(im,[list(map(int,b[:4])) for b in R],two,gx,np.percentile(xx[0],3),np.percentile(xx[1],97))
    R=[b for b in R if not headbox(b)]
    regs=[]
    for b in R:regs.append(dict(box=[int(v) for v in b[:4]],kind='box',cap=[]))
    used=set()
    def colof(b):
        if not two:return 'F'
        if len(g)>2 and g[2] is not None and not any(u-4<(b[1]+b[3])/2<v+4 for u,v in g[2]):return 'F'
        c=gx((b[1]+b[3])/2)
        if b[0]<c-25 and b[2]>c+25:return 'F'
        return 'L' if (b[0]+b[2])/2<c else 'R'
    for l in L:l['col']=colof(l['box'])
    # table captions: TABLE n, then title lines, then the box
    for i,l in enumerate(L):
        m=CAPT.match(l['t'])
        if not m or i in used:continue
        cx=(l['box'][0]+l['box'][2])/2;c=[r for r in regs if r['box'][0]-20<=cx<=r['box'][2]+20 and -60<r['box'][1]-l['box'][3]<170 and r['box'][3]>l['box'][3]+20]
        num=(m[1] or '').replace(' ','').replace('l','1').replace('I','1').replace('O','0').replace('o','0').replace('S','5')
        num=tnum().get(str(n),{}).get(num,num)
        if c:
            r=min(c,key=lambda r:abs(r['box'][1]-l['box'][3]));r['kind']='table';r['num']=num;used.add(i);r['cap'].append(l)
            if r['box'][1]<l['box'][3]+45:
                ry=[y for y in rules(im,[r['box'][0]+6,l['box'][3]+2,r['box'][2]-6,min(r['box'][3]-25,l['box'][3]+150)])]
                if ry:r['box'][1]=ry[0]-3
            for k,q in enumerate(L):
                if k in used:continue
                yc=(q['box'][1]+q['box'][3])/2
                if l['box'][3]-6<yc<r['box'][1]+6 and r['box'][0]-30<(q['box'][0]+q['box'][2])/2<r['box'][2]+30:r['cap'].append(q);used.add(k)
        else:
            regs.append(dict(box=[l['box'][0],l['box'][1],l['box'][2],l['box'][3]],kind='table?',num=num,cap=[l]));used.add(i)
    # pieces of one table: joined with the table they lie in
    go=True
    while go:
        go=False
        for r in [r for r in regs if r['kind']=='table']:
            for q in [q for q in regs if q['kind']=='box']:
                a,b=r['box'],q['box'];ix=min(a[2],b[2])-max(a[0],b[0]);iy=min(a[3],b[3])-max(a[1],b[1])
                if ix>0 and iy>0 and ix*iy>.3*min((b[2]-b[0])*(b[3]-b[1]),(a[2]-a[0])*(a[3]-a[1])):r['box']=[min(a[0],b[0]),min(a[1],b[1]) if b[1]>r['cap'][0]['box'][3]-6 else a[1],max(a[2],b[2]),max(a[3],b[3])];regs.remove(q);go=True;break
            if go:break
    # a tinted place without printed border lines is a reader's marker pen or a shadow, not a box
    VL=None
    for r in [r for r in regs if r['kind']=='box']:
        b=r['box']
        if n in starts() and b[1]<.33*h:continue
        if VL is None:VL=vlines(im)
        t=bool(rules(im,[b[0]+10,b[1]-16,b[2]-10,b[1]+20]));u=bool(rules(im,[b[0]+10,b[3]-20,b[2]-10,b[3]+16]));v=sum(any(abs(q[0]-z)<22 and min(q[2],b[3])-max(q[1],b[1])>.5*(b[3]-b[1]) for q in VL) for z in (b[0],b[2]))
        if t+u+v<2:regs.remove(r)
    H=hand().get(str(n))
    if isinstance(H,dict):          # {"drop":[[x,y],..],"add":[region,..]}: small repairs; a list replaces every region of the page
        bad=[r for r in regs if any(r['box'][0]<=x<=r['box'][2] and r['box'][1]-40<=y<=r['box'][3] for x,y in H.get('drop',[])) or any(min(r['box'][2],a['box'][2])-max(r['box'][0],a['box'][0])>.4*(r['box'][2]-r['box'][0]) and min(r['box'][3],a['box'][3])-max(r['box'][1],a['box'][1])>.4*(r['box'][3]-r['box'][1]) for a in H.get('add',[]))]
        capl={id(q) for r in bad for q in r['cap']};used-={k for k,q in enumerate(L) if id(q) in capl};regs=[r for r in regs if r not in bad]
        for r in H.get('add',[]):regs.append(dict(box=list(r['box']),kind=r['kind'],num=r.get('num',''),cap=[],title=r.get('title'),hand=1))
    elif H is not None:
        regs=[];used=set()
        for r in H:regs.append(dict(box=list(r['box']),kind=r['kind'],num=r.get('num',''),cap=[],title=r.get('title'),hand=1))
    # words inside a region belong to it
    for r in regs:
        r['in']=[]
        for k,q in enumerate(L):
            if k in used:continue
            xc=(q['box'][0]+q['box'][2])/2;yc=(q['box'][1]+q['box'][3])/2;b=r['box']
            if b[0]-8<=xc<=b[2]+8 and b[1]-6<=yc<=b[3]+6 and r['kind']!='table?':r['in'].append(q);used.add(k)
    # a framed heading of a disease ("FOOD POISONING") is a heading, not a box
    if n not in starts():
        for r in [r for r in regs if r['kind']=='box' and not r.get('hand') and not r.get('num')]:
            yc=lambda q:(q['box'][1]+q['box'][3])/2
            I=sorted([q for q in r['in'] if r['box'][1]+6<yc(q)<r['box'][3]-6],key=lambda q:q['box'][1]);X=[q for q in r['in'] if q not in I]
            if 1<=len(I)<=3 and r['box'][3]-r['box'][1]<165 and caps(I[0]['t']) and sum(len(q['t']) for q in I)<110:
                for q in I:
                    while len(q['ws'])>1 and re.fullmatch(r'[Il1|\[\]]',q['ws'][0][0]):q['ws']=q['ws'][1:]
                    while len(q['ws'])>1 and re.fullmatch(r'[Il1|\[\]]',q['ws'][-1][0]):q['ws']=q['ws'][:-1]
                    q['t']=' '.join(w[0] for w in q['ws'])
                    q['ink']=max(q['ink'],9.);used.discard(next(k for k,l in enumerate(L) if l is q))
                for q in X:used.discard(next(k for k,l in enumerate(L) if l is q))
                regs.remove(r)
    # hand-made areas: the edge is moved so that no line of the table is cut in the picture
    for r in regs:
        if r.get('hand') and r['kind']!='fig' and r['in']:
            b=r['box'];u=[min(q['box'][0] for q in r['in']),min(q['box'][1] for q in r['in']),max(q['box'][2] for q in r['in']),max(q['box'][3] for q in r['in'])]
            r['box']=[max(0,min(b[0],max(u[0]-4,b[0]-45))),max(0,min(b[1],max(u[1]-3,b[1]-24))),min(w,max(b[2],min(u[2]+4,b[2]+45))),min(h,max(b[3],min(u[3]+3,b[3]+24)))]
    rest=glue([l for k,l in enumerate(L) if k not in used])
    regs=[r for r in regs if r.get('hand') or r['kind']!='box' or (len(r['in'])>=2 and r['box'][1]<.95*h) or (len(r['in'])==1 and r['box'][1]<.33*h)]
    # column margins (robust) from long lines
    cm={}
    for c in 'LRF':
        xs=[l for l in rest if l['col']==c and l['box'][2]-l['box'][0]>(.27 if c!='F' else .5)*w]
        if len(xs)>=5:
            A=np.array([[l['box'][1],l['box'][0],l['box'][2]] for l in xs],float)
            def lin(y,x,q):
                p=np.polyfit(y,x,1)
                for _ in range(8):
                    e=x-np.polyval(p,y);wt=np.where(np.abs(e)<5,1,5/np.maximum(np.abs(e),1e-9))*np.where((e>0) if q==0 else (e<0),.5,1);p=np.polyfit(y,x,1,w=wt)
                return p
            cm[c]=(lin(A[:,0],A[:,1],0),lin(A[:,0],A[:,2],1))
    def marg(c,y):
        if c in cm:return float(np.polyval(cm[c][0],y)),float(np.polyval(cm[c][1],y))
        if c=='L':return .06*w,gx(y)-12
        if c=='R':return gx(y)+12,.95*w
        return .06*w,.95*w
    return dict(n=n,w=w,h=h,head=head,regs=regs,rest=rest,marg=marg,two=two,gx=gx,colof=colof,im=im)
def figures(A):
    """a figure = the area above a 'FIG. n' line up to the last full text line above it"""
    rest=A['rest'];regs=A['regs'];w,h=A['w'],A['h'];take=set();figs=[]
    pit=A['pitch']
    for i,l in enumerate(rest):
        m=CAPF.match(l['t']);one=None
        if not m:
            m=CAPF2.match(l['t'])
            if not m:continue
            one=m[2]
        num=(m[1] or '').replace(' ','').replace('l','1').replace('I','1').replace('O','0').replace('o','0');b=l['box'];cx=(b[0]+b[2])/2
        gx=A['gx'](b[1]);wide=A['two'] and abs(cx-gx)<.09*w
        if not A['two']:wide=True
        x0,x1=(A['marg']('L',b[1])[0],A['marg']('R',b[1])[1]) if wide else A['marg']('L' if cx<gx else 'R',b[1])
        cap=[l]+([dict(l,t=one)] if one else []);take.add(i);yb=b[3]
        # title lines right under the number (centred or full lines, until a gap)
        for k in sorted(range(len(rest)),key=lambda k:rest[k]['box'][1]):
            q=rest[k];qb=q['box']
            if k in take or qb[1]<b[1]+.5*l['hh']:continue
            qx=(qb[0]+qb[2])/2
            if not(x0-20<=qx<=x1+20):continue
            ww=(qb[2]-qb[0])/(x1-x0);near=abs(qx-cx)<=(max(5.5,.03*(qb[2]-qb[0])) if ww<.6 else 4.5 if ww<.86 else 2.5)
            if not near and (qb[1]+qb[3])/2<yb+.4*pit:continue        # something beside the number line (a source note)
            if qb[1]-yb<.75*pit and len(cap)<5 and near and not (len(cap)>1 and cap[-1]['t'].rstrip().endswith('.')):cap.append(q);take.add(k);yb=qb[3]
            else:break
        top=.075*h
        for k,q in enumerate(rest):
            qb=q['box']
            if k in take or qb[3]>b[1]-4 or min(qb[2],x1)-max(qb[0],x0)<10:continue
            cw=x1-x0;full=(qb[2]-qb[0])>.8*(cw if not wide else cw*.47) and len(q['t'].split())>=5
            if full or (heading_colour(q) and qb[1]<b[1]-60 and len(q['t'])>5):top=max(top,qb[3])
        for r in regs:
            if r['kind'].startswith('table') and r['box'][3]<b[1] and min(r['box'][2],x1)-max(r['box'][0],x0)>30:top=max(top,r['box'][3])
        for f in figs:
            if f['box'][3]<b[1] and min(f['box'][2],x1)-max(f['box'][0],x0)>30:top=max(top,f['box'][3])
        nb=[r for r in regs if r['kind']=='box' and r['box'][1]<b[1] and -10<b[1]-r['box'][3]<130 and min(r['box'][2],x1+20)-max(r['box'][0],x0-20)>.6*(r['box'][2]-r['box'][0])]
        if nb:top=min(top,min(r['box'][1] for r in nb)-4)
        lab=[]
        for k,q in enumerate(rest):
            if k in take:continue
            qb=q['box'];yc=(qb[1]+qb[3])/2
            if top<yc<b[1] and x0-15<=(qb[0]+qb[2])/2<=x1+15:lab.append(q);take.add(k)
        for r in [r for r in regs if r['kind']=='box' and top-10<(r['box'][1]+r['box'][3])/2<b[1]+5 and x0-20<=(r['box'][0]+r['box'][2])/2<=x1+20]:lab+=r['in'];regs.remove(r)
        figs.append(dict(kind='fig',num=num,box=[int(max(0,x0-14)),int(top+3),int(min(w,x1+14)),int(yb+8)],cap=cap,lab=lab))
    A['rest']=[l for k,l in enumerate(rest) if k not in take];return figs
def order(items,A):
    """full-width items cut the page into bands; in a band the left column comes before the right one"""
    F=sorted([i for i in items if i['c']=='F'],key=lambda i:i['box'][1]);R=[i for i in items if i['c']!='F'];out=[];lo=-1e9
    for f in F+[None]:
        hi=(f['box'][1]+min(20,(f['box'][3]-f['box'][1])/2)) if f else 1e9;B=[i for i in R if lo<=(i['box'][1]+i['box'][3])/2<hi]
        for c in 'LR':out+=sorted([i for i in B if i['c']==c],key=lambda i:((i['box'][1]+i['box'][3])/2,i['box'][0]))
        if f:out.append(f);lo=hi
    return out
def glue(L):
    """pieces of one printed line in the same column -> one line, left to right"""
    L=sorted(L,key=lambda l:-(l['box'][2]-l['box'][0]));out=[]
    al=lambda t:re.sub(r'[^a-z0-9]','',t.lower())
    for l in L:
        b=l['box'];yc=(b[1]+b[3])/2;done=False
        for o in out:
            q=o['box']
            if o['col']!=l['col'] or abs((q[1]+q[3])/2-yc)>.5*max(12,min(o['hh'],l['hh']))+2:continue
            ys=[w[2]+w[4]/2 for w in sorted(o['ws'],key=lambda w:min(abs(w[1]-b[2]),abs(w[1]+w[3]-b[0])))[:2]]
            if abs(np.mean(ys)-yc)>.62*max(12,min(o['hh'],l['hh'])):continue
            xo=sum(max(0,min(w[1]+w[3],b[2])-max(w[1],b[0])) for w in o['ws'])
            if xo>.3*(b[2]-b[0]):
                # the same place read twice: keep the longer reading of the two
                hit=[w for w in o['ws'] if min(w[1]+w[3],b[2])-max(w[1],b[0])>.3*min(w[3],b[2]-b[0])]
                if len(l['ws'])==1 and len(hit)==1 and (al(l['ws'][0][0]) in al(hit[0][0]) or al(hit[0][0]) in al(l['ws'][0][0])):
                    if len(al(l['ws'][0][0]))>len(al(hit[0][0])):o['ws'][o['ws'].index(hit[0])]=l['ws'][0]
                    done=True;break
                continue
            o['ws']=o['ws']+l['ws'];o['box']=[min(q[0],b[0]),min(q[1],b[1]),max(q[2],b[2]),max(q[3],b[3])];o['ink']=o['ink'];done=True;break
        if not done:out.append(dict(l))
    for o in out:
        o['ws']=sorted(o['ws'],key=lambda w:w[1]);o['t']=' '.join(w[0] for w in o['ws']).strip()
    return sorted(out,key=lambda l:l['box'][1])
def byrow(L):
    L=sorted(L,key=lambda q:(q['box'][1]+q['box'][3])/2);R=[]
    for q in L:
        y=(q['box'][1]+q['box'][3])/2
        if R and abs(y-R[-1][0])<9:R[-1][1].append(q)
        else:R.append([y,[q]])
    return [q for _,r in R for q in sorted(r,key=lambda q:q['box'][0])]
def join(a,b):
    if a.endswith(('-','\u00ad')) and b[:1].islower():return a[:-1]+'\u00ad'+b        # decided later with the word list
    return a+' '+b
def blocks(n):
    A=analyse(n)
    ys=sorted(l['box'][1] for l in A['rest'] if l['col']!='R');d=[b-a for a,b in zip(ys,ys[1:]) if 14<b-a<45];A['pitch']=float(np.median(d)) if d else 24.
    figs=figures(A);items=[]
    for r in A['regs']:items.append(dict(c=A['colof'](r['box']),box=r['box'] if not r['cap'] else [min(r['box'][0],*[c['box'][0] for c in r['cap']]),min(r['box'][1],*[c['box'][1] for c in r['cap']]),max(r['box'][2],*[c['box'][2] for c in r['cap']]),r['box'][3]],o=r,k=r['kind']))
    for f in figs:items.append(dict(c=A['colof'](f['box']),box=f['box'],o=f,k='fig'))
    for l in A['rest']:items.append(dict(c=l['col'],box=l['box'],o=l,k='line'))
    O=order(items,A);B=[];cur=None;pit=A['pitch'];prev=None
    def push():
        nonlocal cur
        if cur:B.append(cur)
        cur=None
    LN=[it for it in O if it['k']=='line'];NX={id(a):b for a,b in zip(LN,LN[1:])}
    for it in O:
        if it['k']!='line':
            push();o=it['o'];B.append(dict(kind=it['k'],num=o.get('num',''),cap=' '.join(q['t'] for q in byrow(o['cap'][1:])) if o['cap'] else '',box=it['box'],inner=o['box'],col=it['c'],lines=[(q['t'],q['box']) for q in o.get('in',o.get('lab',[]))]));prev=None;continue
        l=it['o'];t=l['t'];b=l['box'];c=it['c'];m0,m1=A['marg'](c,b[1]);cw=m1-m0;col=heading_colour(l);ctr=abs((b[0]+b[2])/2-(m0+m1)/2)<.05*cw+8
        ind=b[0]-m0;kind='p'
        if col and len(t)>2 and re.search('[A-Za-z]{3}',t):
            kind='h2' if caps(t) else 'h3'
        elif caps(t) and len(t)<70 and (ctr or l['bold']>.24 and len(t.split())>1) and b[2]-b[0]<.85*cw and len(re.sub('[^A-Z]','',t))>4:kind='h2'
        elif LI.match(t):kind='li'
        gap=b[1]-prev['box'][1] if prev and prev['col']==c else None
        # a short line of its own, without a full stop, and the next line starts a paragraph: a small (italic) heading
        nx=NX.get(id(it))
        if kind in('p','li') and nx is not None and nx['c']==c and b[2]<m1-.2*cw and ind<.03*cw and len(t)<75 and re.match(r'^[A-Z("“\d]',t) and re.search('[a-z]{3}|[A-Z]{3}',t) and not re.search(r'[.:;,?!=]["”\')]?$|\d$',t.rstrip()) and (prev is None or cur is None or gap is None or gap>1.22*pit or cur['kind'] not in('p','li')) and (cur is None or cur['kind'] not in('p','li') or re.search(r'[.:;?!)]["”\')]?$',cur['text'].rstrip())):
            n0,n1=A['marg'](c,nx['box'][1]);nt=nx['o']['t']
            if nx['box'][0]-n0>.034*cw and nx['box'][1]-b[1]<2.1*pit and re.match(r'^["“(]?[A-Z]',nt) and len(nt)>25 and not LI.match(nt):kind='h4'
        if cur and prev:
            pm0,pm1=A['marg'](prev['col'],prev['box'][1]);pfull=prev['box'][2]>=pm1-.09*(pm1-pm0);same=gap is not None and gap<1.75*pit
            cont=False
            if kind in('h2','h3') and cur['kind']==kind and gap is not None and gap<1.6*pit and not re.match(r'^\(?(\d{1,2}|[a-z]|[ivx]+)[.)]',t) and (ctr or kind=='h3') and not cur['text'].rstrip().endswith('.'):cont=True
            elif kind in('p','li') and cur['kind'] in('p','li'):
                newcol=prev['col']!=c;end=re.search(r'[.:;?!]["”\')]?$',prev['t'].rstrip())
                if kind=='li':
                    # a number at a line start inside running text is not a list number
                    if pfull and not end and re.match(r'^(\d{1,2}|[A-Za-z])[.)]\s',t) is None and not re.match(r'^[-–—•·*(]',t):cont=True
                    elif re.match(r'^[-–—]\s',t) and pfull and not end and ind<.02*cw and cur['kind']=='p':cont=True
                elif newcol:cont=(not end) or (pfull and t[:1].islower()) or (pfull and ind<.03*cw and cur['kind']=='p' and not t[:1].isupper())
                elif same and prev['box'][2]<pm1-.2*(pm1-pm0) and not end and ind>.034*cw and re.match(r'^["“]?[A-Z]',t) and len(t)>25 and len(cur['ls'])==1:cont=False
                elif same:
                    if cur['kind']=='li' and end and prev['box'][2]<pm1-.12*(pm1-pm0) and .03*cw<ind<.09*cw and cur['ind']<.02*cw and re.match(r'^["“]?[A-Z]',t) and len(cur['ls'])>1 and all(abs(q['box'][0]-A['marg'](q['col'],q['box'][1])[0])<.02*cw for q in cur['ls'][1:]):cont=False      # a new paragraph after "(d) ..." lines that do not hang
                    elif cur['kind']=='li':cont=ind>cur['ind']+4 or t[:1].islower() or not end or pfull and ind>.025*cw
                    else:cont=ind<.034*cw or not end or (pfull and t[:1].islower())
                else:cont=t[:1].islower() and not end and gap is not None and gap<2.6*pit
            if cont:
                cur['text']=join(cur['text'],t);cur['ls'].append(l);cur['box']=[min(cur['box'][0],b[0]),cur['box'][1],max(cur['box'][2],b[2]),max(cur['box'][3],b[3])];prev=dict(l,col=c);continue
        push();cur=dict(kind=kind,text=t,box=list(b),col=c,ind=ind,ls=[l],ink=l['ink']);prev=dict(l,col=c)
    push();return B,A
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        B,A=blocks(n);print('=====',n,'two' if A['two'] else 'one','head',[l['t'] for l in A['head']])
        for b in B:
            if b['kind'] in('table','table?','box','fig'):print(f"<{b['kind']} {b['num']}> {b['cap'][:90]} box{b['inner']} {len(b['lines'])} lines")
            else:print(f"[{b['kind']}] {b['text']}")
