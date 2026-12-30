"""Settle the open words that are sure without the eye.  python tools/autook.py A B -> tools/auto/pNNNN.json {id: text} (rules below)
python tools/autook.py test : compares with the answers made by eye (sheets raw/eye/s*.json + done*.json)"""
import json,re,os,sys,math,pickle,glob,collections
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
import vote,lm,lookalike,final
from rapidfuzz import fuzz,process
from rapidfuzz.distance import Levenshtein as Lev
UB=None;NB={}
def big():
    global UB
    if UB is None:
        U,B=pickle.load(open('raw/big.pkl','rb'));V=vote.voc()
        e=final.english();words=[w for w in U if (U[w]>=6 and (w in e or V.get(w,(0,0))[0]>=6) or V.get(w,(0,0))[0]>=20) and len(w)>1 or w in('a','i')]
        S=set(words);bad={w for w in S if len(w)==2 and w not in lm.model()[4]};words=[w for w in words if w not in bad];UB=(U,B,sum(U.values()),words,set(words))
    return UB
C=re.compile(r"^([(\[\"“'‘*]*)([A-Za-z]+(?:[-'’][A-Za-z]+)*)([\])\"”'’.,;:?!*]*)$")
def core(t):
    m=C.match(t);return m[2].lower().replace('’',"'") if m else None
def lp(w,a,b):
    """log probability of w between a and b (words or None)"""
    U,B,N,_,_=big();p=(U.get(w,0)+.02)/N;s=0
    if a:q=.8*B.get((a,w),0)/(U.get(a,0)+3)+.2*p
    else:q=p
    s=math.log(q)
    if b:s+=math.log((.8*B.get((w,b),0)/(U.get(w,0)+3)+.2*(U.get(b,0)+.02)/N)/((U.get(b,0)+.02)/N))
    return s
def best(a,vs,b):
    U,B,N,words,S=big();cs=[re.sub("[^a-z'-]",'',v.lower().replace('’',"'")) for v in vs];cs=[c for c in cs if c]
    if not cs:return None
    pool=set()
    for c in set(cs):
        if c in S:pool.add(c)
        for w,_,_ in process.extract(c,words,scorer=Lev.distance,limit=40,score_cutoff=max(1,round(.42*len(c)))):pool.add(w)
        if len(c)<=4:pool|={w for w in ('the','of','in','is','it','to','and','an','a','by','for','on','or','as','at','be','are','has','was','not','may','its','this','that','with','from','who','per')}
    R=[]
    for w in pool:
        d=sorted(lm.dist(c,w) for c in cs);k=d[0] if len(d)==1 else .55*d[0]+.45*sum(d[1:3])/len(d[1:3]);R.append((lp(w,a,b)-3.3*k,w,k))
    R.sort(reverse=True);return R
def near(P,o):
    x0,y0,x1,y1=o[1:5];yc=(y0+y1)/2;L=[];R=[]
    for l in P['lines']:
        for x in l:
            if isinstance(x,list) and x[0] and abs(x[2]+x[4]/2-yc)<9:
                m=x[1]+x[3]/2
                if x[1]==x0 and x[2]==y0:continue
                if m<x0 and x0-x[1]-x[3]<26:L.append((m,x))
                elif m>x1 and x[1]-x1<26:R.append((m,x))
    return (max(L,key=lambda q:q[0])[1] if L else None),(min(R,key=lambda q:q[0])[1] if R else None)
LIST=re.compile(r'^(\((?:[a-zA-Z]|[ivx]{1,5}|\d{1,2})\)|(?:[a-h]|[ivx]{2,5})\.|\((?:19|20)\d\d\)|\(\d{1,3}\)[.,;]?)$')
def settle(P,o,W):
    """-> (text, rule) or None"""
    id,x0,y0,x1,y1,t,vs,why=o;h=(y1-y0);L,R=near(P,o)
    if why=='gap':
        h=(y1-y0)/1.44;yc=(y0+y1)/2;c=re.sub('[^a-z0-9]','',t.lower());xm=(x0+x1)/2
        # piece of the last / first word of a line that bends
        for w in W:
            if abs(w[2]+w[4]/2-yc)<1.15*h and (-.4*h<x0-w[1]-w[3]<.9*h or -.4*h<w[1]-x1<.9*h or w[1]<xm<w[1]+w[3]):
                k=re.sub('[^a-z0-9]','',w[0].lower())
                if len(c)>=3 and len(k)>=3 and len(k)>=.6*len(c) and abs(w[2]+w[4]/2-yc)>.3*h and fuzz.partial_ratio(c,k)>=(72 if len(c)>4 else 90) and (len(c)>4 or abs(w[2]+w[4]/2-yc)<.8*h):return '','again'
        return None
    a=core(L[0]) if L is not None and not re.search(r'[.;:?!]$',L[0]) and L[5]>=2 else None;b=core(R[0]) if R is not None and not re.search(r'[.;:?!,]$',t) and R[5]>=2 else None
    U,B,N,words,S=big();e=final.english()
    if LIST.match(t) and (why=='?') and any(re.sub(r'\W','',v or '')==re.sub(r'\W','',t) for v in vs) :return t,'mark'
    if why=='?' and t in ('a','A') and (R is not None) and re.match('[a-zA-Z]',R[0]) and L is not None and b and (B.get((a,'a'),0)>=8 or B.get(('a',b),0)>=5) and not re.match('[aeio]',R[0]):return t,'a'
    if why=='~'+t:      # the readers agree on a word that no book knows (names, places, medicines)
        c=core(t.rstrip('-'))
        if c and len(c)>=4 and '*' not in t and all((core((v or '').rstrip('-')) or c)==c for v in vs):
            if (c not in NB):
                q=[(lm.dist(c,w)*(.5 if U.get(w,0)>=100 else 1),w) for w,_,_ in process.extract(c,words,scorer=Lev.distance,limit=30,score_cutoff=2)];NB[c]=min(q)[0] if q else 9
            if NB[c]>.55 and final.split(t)==t and (re.sub(r'^\W+','',t)[:1].isupper() or U.get(c,0)>=4):return t,'agreed'
    c=core(t);alt=[t]+[v for v in vs if v and re.search('[A-Za-z]',v)]
    if any(re.search(r'\d',v) for v in alt) or any(' ' in v.strip() for v in alt):
        alt=[v for v in alt if not re.search(r'\d| ',v.strip())]
        if t not in alt:return None
    if why.startswith('~') and why[1:]!=t and core(why[1:]):alt_=alt;sug=core(why[1:])
    else:sug=None
    if not(a or b):
        # no neighbour: only when two readings agree in a common word
        if c in S and U[c]>=60 and len(c)>=5 and sum(core(v)==c for v in alt)>=2:return t,'two'
        return None
    r=best(a,alt,b)
    if not r:return None
    s,g,k=r[0];m=s-r[1][0] if len(r)>1 else 9
    seen=bool(a and B.get((a,g),0)>=2)+bool(b and B.get((g,b),0)>=2);strong=(a and B.get((a,g),0)>=6) or (b and B.get((g,b),0)>=6)
    if not seen:return None
    ok=m>=(3.2 if seen==2 or strong else 4.6) and k<=(.9 if len(g)<=4 else 1.5) and k<=.36*len(g)+.15
    if not ok:return None
    if re.search(r'[/\d+%]|\w-\w',t) and g!=c:return None
    q=re.sub('[^A-Za-z]','',t)
    if g!=c and (len(q)<2 or len(q)>len(g)):return None         # one letter, or a letter too many (often a plural s)
    nl=bool(R is not None and re.match(r'[a-z]',R[0]))
    if g==c:return t,'word'
    if c and (c in S or c in e or U.get(c,0)>=4):
        if c.replace('ae','e').replace('oe','e')==g.replace('ae','e').replace('oe','e'):return t,'word'
        return None                                       # both are real words
    r=final.dress(g,alt)
    if nl:r=re.sub(r'[.?:]$','',r)
    return r,'fixed'
def pagewords(P):return [x for l in P['lines'] for x in l if isinstance(x,list) and x[0]]
def run(n,E=None):
    if E is not None:
        old=final.eye;final.eye=lambda n:E;P,op=final.page(n);final.eye=old
    else:
        f=f'raw/open/{n:04d}.json'
        if not os.path.exists(f):return {},[]
        P=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'));op=json.load(open(f,encoding='utf8'))
    W=pagewords(P);A={}
    for o in op:
        r=settle(P,o,W)
        if r:A[o[0]]=(r[0],r[1],o)
    return A,op
if __name__=='__main__':
    if sys.argv[1]=='test':
        T={}
        for f in glob.glob('raw/eye/done*.json')+['s2']:
            if f=='s2':continue
            k=int(re.findall(r'done(\d+)',f)[0]);M=json.load(open(f'raw/eye/s{k:03d}.json',encoding='utf8'))
            for n,id,g in M:T.setdefault(n,{})[id]=g
        M=json.load(open('raw/eye/s002.json',encoding='utf8'))
        for n,id,g in M:T.setdefault(n,{})[id]=g
        C_=collections.Counter();LEFT=[]
        for n in sorted(T):
            f=f'tools/eye/p{n:04d}.json';E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {};E2={k:v for k,v in E.items() if k not in T[n]};A,op=run(n,E2)
            for id in T[n]:
                if id not in E:continue
                r=[o for o in op if o[0]==id]
                if not r:C_['not open']+=1;continue
                v=E[id];v=r[0][5] if v=='=' else v
                if id not in A:C_['left']+=1;LEFT.append((n,r[0][5],r[0][6],r[0][7],'=>',v));continue
                g,rule,_=A[id];good=g.strip()==v.strip();C_[rule+(' ok' if good else ' WRONG')]+=1
                if not good:print(n,id,rule,'got',repr(g),'eye',repr(v),'read',r[0][5:])
        print(C_)
        if os.environ.get('SHOW'):
            for l in LEFT:print(*l)
    else:
        os.makedirs('tools/auto',exist_ok=True);C_=collections.Counter();t=0;ex=[]
        for n in range(int(sys.argv[1]),int(sys.argv[2])+1):
            A,op=run(n);t+=len(op)
            if A:
                f=f'tools/auto/p{n:04d}.json';E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {};E.update({k:v[0] for k,v in A.items()});json.dump(E,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
            for k,(g,r,o) in A.items():C_[r]+=1;ex.append([n,k,g,r,o[5],o[6],o[1:5]])
        json.dump(ex,open(f'raw/t/auto_{sys.argv[1]}.json','w',encoding='utf8'),ensure_ascii=False);print('open',t,'settled',sum(C_.values()),C_)
