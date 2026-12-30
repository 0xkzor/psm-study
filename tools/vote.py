"""All readers -> one voted reading per page. python tools/vote.py A B  -> raw/voted/NNNN.json
All word boxes are first moved to the straightened page (px of the original photo size).
Lines come from the best straight reader; every other reader's words standing on the same place are aligned letter by letter, and each word is decided by votes.
word = [text,x,y,w,h,conf,[other versions]]   conf: 3 sure (two engines or all), 2 fine, 1 doubtful"""
import json,os,sys,re,collections,numpy as np
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
import dewarp
from rapidfuzz.distance import Levenshtein as Lev
SRC={'hid':('hid',1.0,False),'r0':('r0',1.0,False),'r1':('r1',2.0,False),'r2':('r2',2.5,True),'r3':('r3',3.0,True),'r4':('r4',1.0,True),'r5':('r5',2.5,True)}
VOC=None
def voc():
    global VOC
    if VOC is None:VOC=json.load(open('raw/vocab.json',encoding='utf8'))
    return VOC
def known(t):
    """0..1 how much the letters parts of t are known words"""
    ws=re.findall(r"[A-Za-z]+",t)
    if not ws:return 0.5
    s=0
    for w in ws:
        a,b=voc().get(w.lower(),(0,0));s+=1 if a>=3 or b>=3 else .6 if a>=1 else 0
    return s/len(ws)
_c={}
def warp(n):
    j=json.load(open(f'raw/r1/{n:04d}.json',encoding='utf8'));c=dewarp.fit(j)
    from cv2 import imread
    j0=json.load(open(f'raw/hid/{n:04d}.json',encoding='utf8'));w,h=j0['w'],j0['h']
    if c is None:return None,w,h
    f=dewarp.field(c,w,h)
    if float(np.percentile(np.abs(f),98))>0.12*h:return None,w,h
    return f,w,h
def fix_marks(t):
    return t.replace('�','°').replace('\u00ad','-')
def load(n):
    f,w,h=warp(n);out={}
    for r,(d,k,straight) in SRC.items():
        p=f'raw/{d}/{n:04d}.json'
        if not os.path.exists(p):continue
        j=json.load(open(p,encoding='utf8'));L=[]
        if 'words' in j:
            g=collections.OrderedDict()
            for x in j['words']:g.setdefault((x[5],x[6]),[]).append(x)
            src=[[x[:5] for x in v if x[0].strip()] for v in g.values()]
            # stamp of the program that made the PDF (not on the page)
            src=[l for l in src if not re.search(r'Xodo|KRANSHMAHA|^Edited by:|^Made with$|^PDF Reader',' '.join(x[0] for x in l))]
        else:src=j['lines']
        if not src:continue
        xs=np.load(f'raw/xs/{n:04d}.npy') if r=='r5' else None
        for l in src:
            q=[]
            for t,x,y,ww,hh in l:
                x,y,ww,hh=x/k,y/k,ww/k,hh/k
                if xs is not None:      # columns back to the unstretched page
                    a,b=np.interp([x,x+ww],np.arange(len(xs)),xs);x,ww=float(a),float(b-a)
                if not straight and f is not None:
                    xi=min(f.shape[1]-1,max(0,int((x+ww/2)/8)));yi=min(f.shape[0]-1,max(0,int((y+hh/2)/8)));y-=f[yi,xi]
                q.append([fix_marks(t),x,y,ww,hh])
            if q:L.append(q)
        out[r]=L
    return out,w,h
def rows2(L,g,h):
    if g is None:return rows(L)
    side=lambda l:(l[0][1]+l[-1][1]+l[-1][3])/2<g[0]+g[1]*(l[0][2]-h/2);wide=lambda l:l[0][1]<g[0]-15 and l[-1][1]+l[-1][3]>g[0]+15
    nb=lambda l:not inband(g,float(np.median([q[2]+q[4]/2 for q in l])))
    return rows([l for l in L if wide(l) or nb(l)])+rows([l for l in L if not(wide(l) or nb(l)) and side(l)])+rows([l for l in L if not(wide(l) or nb(l)) and not side(l)])
def polyA(x,y):return np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],-1)
def register(R,base,w,h):
    """shift each reader's boxes onto the base reader's (same word seen by both, smooth correction over the page)"""
    B=[q for l in R[base] for q in l];ix=collections.defaultdict(list)
    for q in B:
        t=re.sub(r'\W','',q[0].lower())
        if len(t)>=4:ix[t].append((q[1]+q[3]/2,q[2]+q[4]/2))
    for r in R:
        if r==base:continue
        P=[]
        for l in R[r]:
            for q in l:
                t=re.sub(r'\W','',q[0].lower())
                if t in ix:
                    cx,cy=q[1]+q[3]/2,q[2]+q[4]/2;b=min(ix[t],key=lambda p:abs(p[0]-cx)+abs(p[1]-cy))
                    if abs(b[0]-cx)<60 and abs(b[1]-cy)<60:P.append((cx/w,cy/h,b[0]-cx,b[1]-cy))
        if len(P)<25:continue
        P=np.array(P);A=polyA(P[:,0],P[:,1]);C=[]
        for k in (2,3):
            wt=np.ones(len(P))
            for _ in range(10):
                M=A*wt[:,None];c=np.linalg.solve(M.T@A+1e-4*len(P)*np.eye(A.shape[1]),M.T@P[:,k]);e=np.abs(A@c-P[:,k]);sg=max(np.median(e)*1.5,.8);wt=np.where(e<sg,1,(sg/np.maximum(e,1e-9))**2)
            C.append(c)
        Q=[q for l in R[r] for q in l];X=np.array([q[1]+q[3]/2 for q in Q])/w;Y=np.array([q[2]+q[4]/2 for q in Q])/h;A=polyA(X,Y);dx=np.clip(A@C[0],-60,60);dy=np.clip(A@C[1],-60,60)
        for q,a,b in zip(Q,dx,dy):q[1]+=float(a);q[2]+=float(b)
def gutter(R,w,h):
    """the empty strip between the two text columns: x = a + b*(y-h/2). None when the page is not in two columns"""
    B=[q for r in R for l in R[r] for q in l if re.search(r'\w',q[0]) and .1*h<q[2]<.95*h]
    if len(B)<80:return None
    x0=np.array([q[1] for q in B]);x1=x0+np.array([q[3] for q in B]);y=np.array([q[2]+q[4]/2 for q in B])-h/2;best=None
    for b in np.arange(-.05,.0501,.01):
        a0=x0-b*y;a1=x1-b*y
        for a in np.arange(.40*w,.60*w,3):
            c=int(np.sum((a0<a+5)&(a1>a-5)))
            if best is None or c<best[0]:best=(c,[a],b)
            elif c==best[0] and b==best[2]:best[1].append(a)
    if best[0]<=.035*len(B):return float(np.median(best[1])),float(best[2]),None
    # part of the page in two columns (a full-width table or text on the rest): longest free strips
    yy=y+h/2;best=(0,)
    for b in np.arange(-.05,.0501,.01):
        a0=x0-b*y;a1=x1-b*y
        for a in np.arange(.42*w,.58*w,3):
            cr=np.sort(yy[(a0<a+5)&(a1>a-5)]);E=np.concatenate([[.06*h],cr,[.96*h]]);bands=[]
            for u,v in zip(E,E[1:]):
                if v-u<80:continue
                m=(yy>u)&(yy<v);l=m&(a1<=a)&(a1>a-75);r=m&(a0>=a)&(a0<a+75)
                if l.sum()<3 or r.sum()<3:continue
                ly=len(set((yy[l]//18).astype(int)));ry=len(set((yy[r]//18).astype(int)))
                if min(ly,ry)>=.3*(v-u)/22:bands.append((float(u),float(v)))
            t=sum(v-u for u,v in bands)
            if t>best[0]+.5:best=(t,[a],b,bands)
            elif t and abs(t-best[0])<=.5 and b==best[2]:best[1].append(a)
    if best[0]<110:return None
    return float(np.median(best[1])),float(best[2]),best[3]
def inband(g,y):
    return g is not None and (g[2] is None or any(u<y<v for u,v in g[2]))
def cut(L,g,h):
    """split lines at the gutter"""
    if g is None:return L
    out=[]
    for l in L:
        l=sorted(l,key=lambda q:q[1]);k=None
        if not inband(g,float(np.median([q[2]+q[4]/2 for q in l]))):out.append(l);continue
        for i in range(1,len(l)):
            gx=g[0]+g[1]*(l[i][2]+l[i][4]/2-h/2);e=l[i-1][1]+l[i-1][3]
            if e<=gx+6 and l[i][1]>=gx-6 and l[i][1]-e>=11:k=i;break
        out+= [l[:k],l[k:]] if k else [l]
    return out
def margins(R,w,h):
    """left and right text edge as straight lines (px at height y): slivers of the facing page outside them are dropped"""
    B=[l for r in R if r!='hid' for l in R[r] if l[-1][1]+l[-1][3]-l[0][1]>.3*w and .08*h<l[0][2]<.95*h]
    if len(B)<20:return None
    E=[]
    for side in (0,1):
        P=np.array([(l[0][2]/h,l[0][1]) if side==0 else (l[-1][2]/h,l[-1][1]+l[-1][3]) for l in B if (l[0][1]<.3*w if side==0 else l[-1][1]>.7*w)])
        if len(P)<12:return None
        A=np.stack([np.ones(len(P)),P[:,0],P[:,0]**2],-1);wt=np.ones(len(P))
        for _ in range(15):
            M=A*wt[:,None];c=np.linalg.solve(M.T@A+1e-6*np.eye(3),M.T@P[:,1]);e=P[:,1]-A@c
            out=e>0 if side==0 else e<0      # indents pull inwards: trust the outermost lines more
            wt=np.where(np.abs(e)<6,1,6/np.maximum(np.abs(e),1e-9))*np.where(out,.45,1)
        E.append(c)
    return E
def inside(q,E,h):
    if E is None:return True
    y=q[2]/h;l=E[0]@np.array([1,y,y*y]);r=E[1]@np.array([1,y,y*y])
    return q[1]+q[3]>l+3 and q[1]<r-3
def rows(L):
    """pieces of one printed line that the reader split: joined when on the same height and close"""
    P=[sorted(l,key=lambda w:w[1]) for l in L];P.sort(key=lambda l:(np.median([w[2]+w[4]/2 for w in l]),l[0][1]));out=[]
    for l in P:
        yc=np.median([w[2]+w[4]/2 for w in l]);hh=np.median([w[4] for w in l]);x0=l[0][1];x1=l[-1][1]+l[-1][3];best=None
        for o in out[-14:]:
            oy=np.median([w[2]+w[4]/2 for w in o]);ox0=o[0][1];ox1=o[-1][1]+o[-1][3]
            if abs(oy-yc)<0.45*max(hh,9) and (0<=x0-ox1+4<2.2*hh or 0<=ox0-x1+4<2.2*hh):best=o;break
        if best is not None:best+=l;best.sort(key=lambda w:w[1])
        else:out.append(list(l))
    return out
W={'hid':1.45,'r0':.7,'r1':1.0,'r2':1.0,'r3':1.0,'r4':.8,'r5':1.15}
def score(vs):
    """votes of a version: the Windows readers are one engine, so each further one counts less"""
    win=sorted((W[r] for r in vs if r not in('hid','rap')),reverse=True);s=sum(v*[1,.7,.55,.4,.3][i] for i,v in enumerate(win))
    return s+(W['hid'] if 'hid' in vs else 0)+(1.4 if 'rap' in vs else 0)
def joinline(ws):
    s='';M=[]
    for i,w in enumerate(ws):
        if i:s+=' ';M.append(-1)
        s+=w[0];M+= [i]*len(w[0])
    return s,M
def amap(a,b):
    """position in a -> position in b (len a + 1 entries, monotone)"""
    m=[0]*(len(a)+1)
    for op in Lev.opcodes(a,b):
        t,i1,i2,j1,j2=op
        n=i2-i1
        for k in range(n):m[i1+k]=j1+(k if t in('equal','replace') else 0)
    m[len(a)]=len(b)
    st={};
    for op in Lev.opcodes(a,b):
        t,i1,i2,j1,j2=op
        if t=='insert':st[i1]=(j1,j2)
        for k in range(i2-i1):m[i1+k]=j1+min(k,j2-j1)
    return m,st
SIG=lambda t:re.sub(r'\s+','',t)
def decide(vers):
    """vers: {reader:text}. returns text, conf, others"""
    G=collections.defaultdict(list)
    for r,t in vers.items():G[t].append(r)
    if len(G)==1:
        t=next(iter(G));e=('hid' in vers)+(len(vers)>('hid' in vers));k=known(t);dig=bool(re.search(r'\d',t))
        return t,(3 if (e==2 or (len(vers)>=3 and (k>=.6))) else 2 if (k>=.6 or dig) else 1),[]
    S={}
    for t,rs in G.items():
        s=score(rs);k=known(t)
        if re.search('[A-Za-z]{2}',t):s+=1.5*k-(1.0 if k<.5 else 0)
        if not t:s-=.6
        if re.search(r'[a-z][A-Z]',t) or re.search(r'[^\w\s.,;:()\[\]/%°\'"“”‘’–—\-+=<>≥≤±×&*•@#₹$?!|]',t):s-=.35
        if re.search(r'[A-Za-z]\d|\d[A-Za-z]',t) and any(not re.search(r'[A-Za-z]\d|\d[A-Za-z]',o) for o in G):s-=.3
        S[t]=s
    o=sorted(S,key=lambda t:-S[t]);b,c=o[0],o[1];mg=S[b]-S[c]
    # same letters, only punctuation differs -> not doubtful
    core=lambda t:re.sub(r'[^0-9A-Za-z%°<>≥≤±+]','',t).lower()
    diff=[t for t in o[1:] if core(t)!=core(b)]
    if not diff:conf=3
    else:
        d2=S[b]-S[diff[0]];num=bool(re.search(r'\d',b+''.join(diff)))
        both='hid' in G[b] and len(G[b])>1
        if num:conf=3 if (both and d2>.8) else 2 if (both or d2>1.6) else 1
        else:conf=3 if (both or d2>2.0) else 2 if (d2>1.2 and known(b)>=.6) else 1
    return b,conf,[[t,G[t]] for t in o[1:]]
def page(n):
    R,w,h=load(n);order=[r for r in('r5','r3','r2','r1','r0','hid') if r in R]
    if not order:return dict(n=n,w=w,h=h,lines=[])
    base=order[0];register(R,base,w,h);E=margins(R,w,h);g=gutter(R,w,h)
    for r in R:
        R[r]=[l for l in ([q for q in l if inside(q,E,h)] for l in cut(R[r],g,h)) if l]
    BL=rows2(R[base],g,h);used={r:set() for r in R}
    flat={r:[x for l in R[r] for x in l] for r in R}
    CX={r:np.array([q[1]+q[3]/2 for q in flat[r]]) for r in R};CY={r:np.array([q[2]+q[4]/2 for q in flat[r]]) for r in R};FREE={r:np.ones(len(flat[r]),bool) for r in R}
    def collect(bl,r):
        x0=bl[0][1];x1=bl[-1][1]+bl[-1][3];xs=np.array([w_[1]+w_[3]/2 for w_ in bl]);ys=np.array([w_[2]+w_[4]/2 for w_ in bl]);hh=float(np.median([w_[4] for w_ in bl]));ys0=float(np.median(ys))
        cx,cy=CX[r],CY[r];I=np.nonzero(FREE[r]&(cx>=x0-6)&(cx<=x1+6)&(np.abs(cy-ys0)<=2.2*hh))[0]
        if len(I)==0:return []
        k=np.argmin(np.abs(xs[None,:]-cx[I][:,None]),1);ym=np.array([float(np.median(ys[max(0,a-1):a+2])) for a in range(len(ys))])
        got=[int(i) for i,kk in zip(I,k) if abs(cy[i]-ym[kk])<0.52*max(hh,10)];FREE[r][got]=False
        for i in got:used[r].add(i)
        return sorted((flat[r][i] for i in got),key=lambda q:q[1])
    out=[]
    def vote_line(bl,br,others):
        s,M=joinline(bl);strs={br:s};maps={}
        for r in others:
            q=collect(bl,r)
            if not q:continue
            t=joinline(q)[0]
            if Lev.normalized_similarity(s,t)<0.35:continue
            strs[r]=t;maps[r]=amap(s,t)
        res=[];pos=0
        i=0
        while i<len(bl):
            a=pos;b=a+len(bl[i][0]);vers={br:bl[i][0]}
            for r,(m,ins) in maps.items():
                j1=m[a];j2=m[b]
                if b in ins and b<len(s):j2=ins[b][0]
                if a in ins:j1=ins[a][0] if a==0 or True else j1
                v=strs[r][j1:j2] if j2>=j1 else ''
                # letters added right after the word (before the space) belong to it
                if b in ins and b<len(s):
                    add=strs[r][ins[b][0]:ins[b][1]]
                    if add and not add.startswith(' '):v+=add
                vers[r]=v.strip()
            t,c,o=decide(vers)
            res.append([t,round(bl[i][1]),round(bl[i][2]),round(bl[i][3]),round(bl[i][4]),c,o]);pos=b+1;i+=1
        # spaces: a gap that most other readers do not have -> join
        k=0;fin=[];pos=0
        for i,x in enumerate(res):
            if fin and maps:
                sp=pos-1;no=0
                for r,(m,ins) in maps.items():
                    seg=strs[r][m[sp]:m[sp+1]]
                    if ' ' not in seg and m[sp+1]-m[sp]==0:no+=1
                jw=re.sub(r'[^A-Za-z]','',fin[-1][0]+x[0])
                if no>len(maps)/2 and no>=2 and (known(jw)>=.6 or known(fin[-1][0])<.5):
                    p=fin[-1];p[0]+=x[0];p[3]=x[1]+x[3]-p[1];p[5]=min(p[5],x[5]);p[6]=p[6]+x[6];pos+=len(bl[i][0])+1;continue
            fin.append(x);pos+=len(bl[i][0])+1
        return [x for x in fin if x[0]]
    for bl in BL:
        L=vote_line(bl,base,[r for r in order if r!=base])
        if L:out.append(L)
    used[base]=set(range(len(flat[base])))
    # words that the base reader missed: build lines from the next readers' unused words
    for ri,r in enumerate(order[1:],1):
        rest=[[flat[r][i] for i in range(len(flat[r])) if i not in used[r]]]
        acc=np.array([[x[1],x[2],x[1]+x[3],x[2]+x[4]] for l in out for x in l])
        def free(q):
            if len(acc)==0:return True
            iw=np.minimum(acc[:,2],q[1]+q[3])-np.maximum(acc[:,0],q[1]);ih=np.minimum(acc[:,3],q[2]+q[4])-np.maximum(acc[:,1],q[2])
            return float(np.max(np.where((iw>0)&(ih>0),iw*ih,0)))<.22*max(q[3]*q[4],1)
        rest=[x for x in rest[0] if (re.search(r'\w',x[0]) or len(x[0])>1) and free(x)]
        if not rest:continue
        rest.sort(key=lambda q:q[1]);lines=[]
        for q in rest:
            bst=None
            for l in lines:
                p=l[-1];dy=abs((q[2]+q[4]/2)-(p[2]+p[4]/2));dx=q[1]-(p[1]+p[3])
                if dy<.5*max(p[4],9) and -4<=dx<2.4*max(p[4],9) and not(inband(g,p[2]+p[4]/2) and p[1]+p[3]<=g[0]+g[1]*(p[2]-h/2)+6 and q[1]>=g[0]+g[1]*(q[2]-h/2)-6 and dx>=11):
                    if bst is None or dx+2*dy<bst[0]:bst=(dx+2*dy,l)
            if bst:bst[1].append(q)
            else:lines.append([q])
        lines.sort(key=lambda l:(l[0][2],l[0][1]))
        for l in lines:
            idx={id(x) for x in l}
            L=vote_line(l,r,order[ri+1:])
            for x in L:x[5]=min(x[5],2) if x[6] or len(order[ri+1:]) else 1
            if L:
                L[0].append('added:'+r);out.append(L)
    return dict(n=n,w=w,h=h,readers=order,gutter=g,margins=[list(map(float,c)) for c in E] if E else None,lines=out)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('raw/voted',exist_ok=True);C=collections.Counter()
    for n in range(a,b+1):
        if not os.path.exists(f'raw/r1/{n:04d}.json'):continue
        P=page(n);json.dump(P,open(f'raw/voted/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False)
        for l in P['lines']:
            for x in l:C[x[5]]+=1
    print(a,b,dict(C))
