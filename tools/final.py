"""Votes + second engine (raw/rr) + eye decisions (tools/eye/*.json) -> raw/final/NNNN.json, same shape as raw/voted.
python tools/final.py A B .  Words still open for the eye check are written to raw/open/NNNN.json [[id,x0,y0,x1,y1,shown text,[versions],why]]
id: w<line>.<word> or g<x0>_<y0>. Eye decisions: tools/eye/pNNNN.json {id: "right text"} ("" = nothing there; "=" = shown text is right)"""
import json,os,sys,re,collections
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
import vote
from rapidfuzz.distance import Levenshtein as Lev
V=vote.voc();N=sum(a+min(b,50) for a,b in V.values())
def cost(w):
    import math
    if not w:return 0
    if not re.fullmatch(r"[A-Za-z]+",w):return 2.+.2*len(w)
    a,b=V.get(w.lower(),(0,0));c=a+min(b,50)*.5
    if len(w)==1:return 5. if w in 'aAI' else 14.
    if len(w)==2 and c<40:return 13.
    return math.log(N/(c)) if c else 10+3.0*len(w)
def split(t):
    """put the missing spaces back into a run of letters"""
    out=[]
    for tok in t.split():
        # keep figures and marks with their neighbours; cut only runs of letters
        parts=re.findall(r"[A-Za-z]+|[^A-Za-z]+",tok);s=''
        for p in parts:
            if not p.isalpha() or len(p)<4 or cost(p)<9.5:
                s+=p+(' ' if re.search(r'[,;:)]$',p) and p!=parts[-1] else '');continue
            n=len(p);B=[0]+[1e9]*n;K=[0]*(n+1)
            for i in range(1,n+1):
                for j in range(max(0,i-22),i):
                    q=B[j]+cost(p[j:i])+1.2
                    if q<B[i]:B[i]=q;K[i]=j
            w=[];i=n
            while i:w.append(p[K[i]:i]);i=K[i]
            w=w[::-1];s+=' '.join(w) if B[n]<cost(p) and all(x in 'aAI' or vote.known(x)>=.6 for x in w) else p
        out.append(s.strip())
    return re.sub(r'\s+',' ',' '.join(out)).strip()
import lm,lookalike,cv2,block,numpy as np
def dark(im,b):
    x0,y0,x1,y1=[max(0,int(v)) for v in b];c=im[y0:y1,x0:x1]
    return float(np.percentile(c,88)-np.percentile(c,6)) if c.size>30 else 0.
def dress(w,vers):
    """the found word gets the capitals and marks that the readings show"""
    lead=collections.Counter();tail=collections.Counter();up=0;al=0;k=0
    for v in vers:
        m=re.match(r"^([^A-Za-z0-9]*)(.*?)([^A-Za-z0-9]*)$",v)
        if not m or not re.search('[A-Za-z]',m[2]):continue
        k+=1;lead[''.join(c for c in m[1] if c in '(["“\'‘')]+=1;tail[''.join(c for c in m[3] if c in ',.;:)]"”?')]+=1
        L=re.sub('[^A-Za-z]','',m[2]);up+=L[:1].isupper();al+=len(L)>1 and sum(c.isupper() for c in L)>.7*len(L)
    if not k:return w
    if al>k/2:w=w.upper()
    elif up>k/2:w=w[0].upper()+w[1:]
    return lead.most_common(1)[0][0]+w+tail.most_common(1)[0][0]
core=lambda t:re.sub(r'[^0-9A-Za-z%°<>≥≤±+]','',t).lower()
lk=lambda t:core(t).translate(str.maketrans({'0':'o','1':'l','i':'l','5':'s','|':'l'}))
SENSE=[]
OK3=None
DROP=[]
SM=None
def twice(P,b,t):
    """a missed place that only repeats words already read (bent lines near the spine): the same letters stand in a read line at the same place"""
    from rapidfuzz import fuzz
    x0,y0,x1,y1=b;h=(y1-y0)/1.44;yc=(y0+y1)/2;c=re.sub('[^a-z0-9]','',t.lower())
    if not c:return False
    for l in P['lines']:
        if 'gap' in l:continue
        q=[x for x in l if isinstance(x,list) and x[0] and min(x[1]+x[3],x1+.9*h)-max(x[1],x0-.9*h)>0 and abs(x[2]+x[4]/2-yc)<1.12*h]
        if not q:continue
        if len(c)<=3:
            if any(re.sub('[^a-z0-9]','',x[0].lower())==c and abs((x[1]+x[3]/2)-(x0+x1)/2)<1.6*h and abs(x[2]+x[4]/2-yc)<.95*h for x in q):return True
            if any(c in re.sub('[^a-z0-9]','',x[0].lower()) and len(x[0])>len(c)+1 and x[1]-.3*h<(x0+x1)/2<x[1]+x[3]+.3*h and abs(x[2]+x[4]/2-yc)<.95*h for x in q):return True
            continue
        d=re.sub('[^a-z0-9]','',''.join(x[0] for x in sorted(q,key=lambda x:x[1])).lower())
        if len(d)>=.7*len(c) and fuzz.partial_ratio(c,d)>=78:return True
    if len(c)>=8:       # stronger bend: the read line stands up to 1.35 letter heights away
        for l in P['lines']:
            if 'gap' in l:continue
            q=[x for x in l if isinstance(x,list) and x[0] and min(x[1]+x[3],x1+.9*h)-max(x[1],x0-.9*h)>0 and abs(x[2]+x[4]/2-yc)<1.35*h];d=re.sub('[^a-z0-9]','',''.join(x[0] for x in sorted(q,key=lambda x:x[1])).lower())
            if len(d)>=.7*len(c) and fuzz.partial_ratio(c,d)>=86:return True
    return False
def frag(P,b,t):
    """a missed place that holds only the head or the tail of a word that was read whole beside it ("necessary" + "ry")"""
    c=re.sub('[^a-z0-9]','',t.lower());x0,y0,x1,y1=b;h=(y1-y0)/1.44;yc=(y0+y1)/2
    if len(t.split())!=1 or not 1<=len(c)<=9 or c.isdigit():return False
    for l in P['lines']:
        if 'gap' in l:continue
        for x in l:
            if not isinstance(x,list) or not x[0] or abs(x[2]+x[4]/2-yc)>1.5*h:continue
            w=re.sub('[^a-z0-9]','',x[0].lower())
            if len(w)<=len(c):continue
            if w.endswith(c) and -1.2*h<x0-(x[1]+x[3])<.5*h:return True
            if w.startswith(c) and (-1.2*h<x[1]-x1<.5*h or abs(x[1]-x0)<.7*h):return True
    return False
def odd(w):
    """a word that two readers agree on but that no book knows"""
    global OK3
    m=re.match(r"^[^A-Za-z0-9]*([A-Za-z][a-z]+)[^A-Za-z0-9]*$",w)
    if not m:return None
    c=m[1].lower();a,b=V.get(c,(0,0));e=english()
    if len(c)<=3:return c if e.get(c,0)<3000 and b<12 and a<60 else None
    return c if a<4 and b<2 and not e.get(c,0) else None
_E=None
def english():
    """plain English words: {word: how common}"""
    global _E
    if _E is None:
        F={}
        for l in open('raw/words/en50k.txt',encoding='utf8'):
            q=l.split()
            if len(q)==2:F[q[0]]=int(q[1])
        A=set(open('raw/words/alpha.txt',encoding='utf8').read().split());_E={w:F.get(w,1) for w in A if len(w)>3 or F.get(w,0)>=3000}
    return _E
def ctx(l,x,d):
    q=[y for y in l if isinstance(y,list) and y[0]];i=[k for k,y in enumerate(q) if y is x][0]+d
    return lm.core(q[i][0]) if 0<=i<len(q) and q[i][5]>=2 else None
def eye(n):
    """answers: the program's own sure ones (tools/auto, made by autook.py) below the ones made by eye (tools/eye)"""
    E={}
    for d in ('auto','eye'):
        f=f'tools/{d}/p{n:04d}.json'
        if os.path.exists(f):E.update(json.load(open(f,encoding='utf8')))
    return E
def page(n):
    P=json.load(open(f'raw/voted/{n:04d}.json',encoding='utf8'));f=f'raw/rr/{n:04d}.json';R=json.load(open(f,encoding='utf8')) if os.path.exists(f) else dict(w=[],g=[]);E=eye(n)
    rw={(a,b):(t,s) for a,b,t,s in R['w']};op=[];im=cv2.imread(f'raw/str/{n:04d}.jpg',0)
    q=[dark(im,(x[1],x[2],x[1]+x[3],x[2]+x[4])) for l in P['lines'] for x in l if isinstance(x,list) and x[5]==3 and len(x[0])>3];body=np.median(q) if q else 150.;faint=lambda b:dark(im,b)<.6*body
    for i,l in enumerate(P['lines']):
        j=-1
        for x in l:
            if not isinstance(x,list):continue
            j+=1;id=f'w{i}.{j}'
            if id in E:
                if E[id]!='=':x[0]=E[id]
                x[5]=3;x[6]=[];continue
            if x[5]!=1:
                c=odd(x[0])
                if c and x[4]<40:
                    vs=[x[0]]+[q[0] for q in x[6] if q[0] and ' ' not in q[0].strip() and re.search('[A-Za-z]{2}',q[0])];g,m,k=lm.fix(ctx(l,x,-1),vs,ctx(l,x,1))
                    if g and g!=c and m>=3 and k<=.62 and (x[5]==2 or x[6] or k<=.42) and V.get(g,(0,0))[0]>=20:x[6]=[[x[0],['old']]]+x[6];x[0]=dress(g,vs);x[5]=2;SENSE.append((n,x[6][0][0],x[0],round(m,1),round(k,2)))
                    elif x[5]==2 or x[6] or len(c)<=3:op.append([id,x[1],x[2],x[1]+x[3],x[2]+x[4],x[0],vs[1:],'~'+x[0]])
                continue
            if faint((x[1],x[2],x[1]+x[3],x[2]+x[4])) and vote.known(x[0])<.99:x[0]='';continue       # shines through from the back of the page
            r,s=rw.get((i,j),('',0));why='?';o=[q[0] for q in x[6]];sp=split(r)
            if r and core(r)==core(x[0]) and s>.6:x[5]=2;continue
            if r and s>.8 and not re.search(r'\d',x[0]+r) and lk(r)==lk(x[0]) and vote.known(x[0])>=.6:x[5]=2;continue
            hit=[q for q in o if core(q) and core(q)==core(r)]
            if hit and s>.8 and len(core(r))>1:
                if vote.known(hit[0])>=vote.known(x[0]) or re.search(r'\d',r):x[6]=[[x[0],['old']]]+x[6];x[0]=hit[0];x[5]=2;continue
            if s>.9 and sp and re.search('[A-Za-z]{3}',sp) and vote.known(sp)>=.99 and vote.known(x[0])<.6 and Lev.normalized_similarity(core(sp),core(x[0]))>.55:x[6]=[[x[0],['old']]]+x[6];x[0]=sp;x[5]=2;continue
            if not core(x[0]) and not core(r) and len(x[0])<3:x[5]=2;continue
            vs=[v for v in [x[0],r]+o if v and re.search('[A-Za-z]',v)]
            if vs and not any(re.search(r'\d',v) for v in vs) and not any(' ' in v.strip() for v in vs):
                g,m,k=lm.fix(ctx(l,x,-1),vs,ctx(l,x,1))
                near=g and all(lm.dist(re.sub('[^a-z]','',v.lower()),g)<=max(1.25,.42*len(g)) for v in vs if len(re.sub('[^A-Za-z]','',v))>1)
                if g and m>=3 and k<=1.2 and len(g)>1 and near:x[6]=[[x[0],['old']]]+x[6];x[0]=dress(g,vs);x[5]=2;SENSE.append((n,x[6][0][0],x[0],round(m,1),round(k,2)));continue
                if g and m>=1 and near:why='~'+dress(g,vs)
            op.append([id,x[1],x[2],x[1]+x[3],x[2]+x[4],x[0],[r]+o,why])
        # real words that stand where a look-alike belongs
        q=[x for x in l if isinstance(x,list) and x[0]];j=-1
        for k,x in enumerate(q):
            w=lm.core(x[0]);id=f'w{i}.'+str([y for y in l if isinstance(y,list)].index(x))
            if not w or len(w)<3 or id in E or x[4]>40 or any(o[0]==id for o in op):continue
            if x[0].strip('("“\'‘')[:1].isupper() and k:continue
            a=lm.core(q[k-1][0]) if k and not re.search('[.;:?!]$',q[k-1][0]) else None;b=lm.core(q[k+1][0]) if k+1<len(q) and not re.search('[.;:?!,]$',x[0]) else None
            r=lookalike.better(a,w,b)
            if not r or r[1]<4.5 or not(a or b):continue
            if r[1]>=5 and r[0] in lookalike.ONE[w] and w in english():x[6]=[[x[0],['old']]]+x[6];x[0]=dress(r[0],[x[0]]);x[5]=2;SENSE.append((n,x[6][0][0],x[0],r[1],-1))
            else:op.append([id,x[1],x[2],x[1]+x[3],x[2]+x[4],x[0],[],'~'+dress(r[0],[x[0]])])
        l_=[x for x in l if not isinstance(x,list) or x[0]];P['lines'][i]=l_
    P['lines']=[l for l in P['lines'] if any(isinstance(x,list) for x in l)]
    for x0,y0,x1,y1,t,s in R['g']:
        if faint((x0,y0,x1,y1)):continue
        id=f'g{x0}_{y0}';h=(y1-y0)/1.44;sp=split(t) if t else ''
        if id not in E and (twice(P,(x0,y0,x1,y1),t or '') or frag(P,(x0,y0,x1,y1),t or '')):DROP.append((n,t));continue
        if id in E:sp=E[id] if E[id]!='=' else sp;ok=True
        else:
            ok=s>.9 and sp and vote.known(sp)>=.99 and len(core(sp))>1
            if not ok and (s<.5 or not core(sp)) and x1-x0<2.2*h:continue
            if not ok or re.search(r'\d',sp):op.append([id,x0,y0,x1,y1,sp,[],'gap'])
        if not sp:continue
        ws=sp.split();tot=sum(len(w)+1 for w in ws);x=x0+2;L=[]
        for w in ws:
            a=(x1-x0-4)*(len(w)+.6)/tot;L.append([w,round(x),round((y0+y1)/2-h/2),max(3,round(a)),round(h),2 if ok else 1,[]]);x+=(x1-x0-4)*(len(w)+1)/tot
        P['lines'].append(L+['gap'])
    global SM
    if SM is None:SM=json.load(open('tools/small.json',encoding='utf8')) if os.path.exists('tools/small.json') else {}
    for t,x,y,w,h in SM.get(str(n),[]):       # little words "a" and colons found in the pictures (small.py)
        for l in P['lines']:
            q=[z for z in l if isinstance(z,list)];r=[i for i,z in enumerate(l) if isinstance(z,list) and z[1]+z[3]<=x+4 and abs(z[2]+z[4]/2-y-h/2)<14]
            if r and any(z[1]>=x+w-5 for z in q) and not any(z[1]<x+w/2<z[1]+z[3] for z in q):l.insert(max(r)+1,[t,x,min(z[2] for z in q[:1]),w,q[0][4],3,[]]);break
    f=f'tools/ov/p{n:04d}.json'       # pieces typed again by eye (block.py)
    if os.path.exists(f):block.put(P,op,json.load(open(f,encoding='utf8')))
    return P,op
if __name__=='__main__':
    for d in ('raw/final','raw/open','tools/eye'):os.makedirs(d,exist_ok=True)
    a,b=int(sys.argv[1]),int(sys.argv[2]);t=0;g=0
    for n in range(a,b+1):
        if not os.path.exists(f'raw/voted/{n:04d}.json'):continue
        P,op=page(n);json.dump(P,open(f'raw/final/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False);json.dump(op,open(f'raw/open/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False);t+=len(op);g+=sum(o[7]=='gap' for o in op)
    os.makedirs('raw/sense',exist_ok=True);json.dump(SENSE,open(f'raw/sense/{a:04d}.json','w',encoding='utf8'),ensure_ascii=False);print(len(SENSE),'words settled by the sentence;',len(DROP),'repeated places left out')
    if os.environ.get('SHOW'):print([s for s in SENSE if s[4]==-1])
    if os.environ.get('SHOWDROP'):print(DROP)
    print(a,b,'open for the eye:',t,'of them missed places:',g)
