"""What follows what in this book: python tools/lm.py -> raw/lm.pkl (word and word-pair counts of the sure words of all voted pages).
fix(prev,versions,next) -> (word, margin, cost): the known word that fits the misread versions and the neighbours best"""
import json,glob,re,os,sys,pickle,collections,math
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
from rapidfuzz import process
from rapidfuzz.distance import Levenshtein as Lev
W=re.compile(r"^[^A-Za-z0-9]*([A-Za-z]+(?:[-'’][A-Za-z]+)*)([^A-Za-z0-9]*)$")
def core(t):
    m=W.match(t);return m[1].lower() if m else None
def make():
    U=collections.Counter();B=collections.Counter()
    for f in sorted(glob.glob('raw/voted/*.json')):
        P=json.load(open(f,encoding='utf8'));last=None
        for l in P['lines']:
            q=[x for x in l if isinstance(x,list)];pr=None
            for x in q:
                c=core(x[0]) if x[5]>=2 else None
                if c:
                    U[c]+=1
                    if pr and not re.search(r'[.;:?!]$',pr[1]):B[(pr[0],c)]+=1
                    pr=(c,x[0])
                else:pr=None
    pickle.dump((U,B),open('raw/lm.pkl','wb'));print(len(U),'words',len(B),'pairs')
_M=None
def model():
    global _M
    if _M is None:
        U,B=pickle.load(open('raw/lm.pkl','rb'));V=json.load(open('raw/vocab.json',encoding='utf8'));N=sum(U.values())
        words=[w for w in V if w.isalpha() and (len(w)>1 or w=='a') and (V[w][0]>=3 or V[w][1]>=6 or (V[w][0]>=1 and V[w][1]>=2))]
        short={'a','i','an','as','at','be','by','do','go','he','if','in','is','it','me','my','no','of','on','or','so','to','up','us','we','vs','kg','mg','ml','cm','mm','km','gm','et','al','eg','ie','dr','un','hb','ph','tb'}
        words=[w for w in words if len(w)>2 or w in short];_M=(U,B,V,N,words)
    return _M
NEAR={}
for a,b in ['yu','yv','ga','gq','pn','po','qa','oe','ce','li','it','ft','hb','nu','nr','ji','bo','ae','ao','gy','tl','lj','dc','dl','kl','jt','sa','xt','ko','kh','vw','mn','rt','er','fi','fl','tr','zs','co','gs','yg','ha','pr','ep','es','as','pd','qg','uv','un','ui','il','ij','bh','lb']:NEAR[(a,b)]=NEAR[(b,a)]=.4
TWO={('rn','m'):.3,('m','rn'):.3,('cl','d'):.3,('d','cl'):.3,('li','h'):.5,('h','li'):.5,('ii','n'):.5,('vv','w'):.3,('nn','m'):.4,('in','m'):.4,('lu','h'):.6,('ri','n'):.4,('n','ri'):.4,('m','in'):.4,('m','nn'):.4}
def dist(a,b,lim=9):
    """a = read, b = true word; missing letters at the ends are cheaper (cut off at the page edge or under the pen)"""
    n,m=len(a),len(b);D=[[0]*(m+1) for _ in range(n+1)]
    for j in range(1,m+1):D[0][j]=D[0][j-1]+(.75 if j<=2 else .9)
    for i in range(1,n+1):
        D[i][0]=D[i-1][0]+.9
        for j in range(1,m+1):
            x,y=a[i-1],b[j-1];q=D[i-1][j-1]+(0 if x==y else NEAR.get((x,y),1.));q=min(q,D[i-1][j]+.9,D[i][j-1]+(.7 if i==n else .85))
            if i>1:
                t=TWO.get((a[i-2:i],y))
                if t:q=min(q,D[i-2][j-1]+t)
            if j>1:
                t=TWO.get((x,b[j-2:j]))
                if t:q=min(q,D[i-1][j-2]+t)
            D[i][j]=q
    return D[n][m]
def fix(prev,vers,nxt):
    U,B,V,N,words=model();cs=[]
    for v in vers:
        c=re.sub(r'[^A-Za-z]','',v or '').lower()
        if c:cs.append(c)
    if not cs:return None,0,9
    L=max(map(len,cs))
    if L<2:return None,0,9
    pool=set()
    for c in set(cs):
        for w,s,_ in process.extract(c,words,scorer=Lev.distance,limit=45,score_cutoff=max(1,round(.45*len(c)))):pool.add(w)
    if prev or nxt:
        for c in set(cs):
            if len(c)<=3:pool|={w for w in ('the','of','in','is','it','to','and','an','a','by','for','on','or','as','at','be','are','has','was','not','may','its','this','that','with','from','who','per')}
    R=[]
    for w in pool:
        d=sorted(dist(c,w) for c in cs);k=d[0] if len(d)==1 else .6*d[0]+.4*sum(d[1:3])/len(d[1:3])
        a,b=V.get(w,(0,0));p=.12*(a+.3*min(b,60)+.2)/N
        if prev:p+=.45*B.get((prev,w),0)/(U.get(prev,0)+4)
        if nxt:p+=.43*B.get((w,nxt),0)/(U.get(nxt,0)+4)
        R.append((math.log(p+1e-10)-2.9*k,w,k))
    if not R:return None,0,9
    R.sort(reverse=True);return R[0][1],R[0][0]-(R[1][0] if len(R)>1 else R[0][0]-9),R[0][2]
if __name__=='__main__':make()
