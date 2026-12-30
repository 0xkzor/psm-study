"""Real words that stand where a look-alike word belongs ("arc" for "are", "ate" for "are", "bom" for "born").
better(prev,word,next) -> (other word, how much better in this book's own sentences) or None"""
import sys,math,re,collections
sys.path.insert(0,'tools');import lm
PAIR=collections.defaultdict(set)
for a,b in ['yv','ec','li','lt','it','ft','hb','nu','nr','tr','rt','fl','fi','ao','ae','oe','sa','il','gq','ij','ji','co','un','lf','ts','es','xs','zs','kh','cr','dl','ce','ot','cg','eo','nm','vr','hn','hk','dc','oc']:PAIR[a].add(b);PAIR[b].add(a)
MULTI=[('rn','m'),('m','rn'),('cl','d'),('d','cl'),('li','h'),('h','li'),('ii','n'),('vv','w'),('in','m'),('m','in'),('ri','n'),('n','ri'),('rt','n'),('ni','m'),('nt','ry'),('ry','nt'),('rm','nn'),('ln','in'),('tl','d'),('ll','h'),('lh','th'),('tb','th'),('ty','ly')]
C={};ONE={}
def alts(w):
    if w not in C:
        U,B,V,N,words=lm.model();K=C.setdefault('',set(words)) if '' in C else C.setdefault('',set(words));o=set()
        for i,ch in enumerate(w):
            for d in PAIR.get(ch,()):o.add(w[:i]+d+w[i+1:])
        for a,b in MULTI:
            i=w.find(a)
            while i>=0:o.add(w[:i]+b+w[i+len(a):]);i=w.find(a,i+1)
        ONE[w]=set(o)
        # two swaps for short words (Thcv -> They)
        if len(w)<=5:
            for q in list(o):
                for i,ch in enumerate(q):
                    for d in PAIR.get(ch,()):o.add(q[:i]+d+q[i+1:])
        C[w]=[q for q in o if q!=w and q in K and U.get(q,0)>=8]
    return C[w]
def p(prev,w,nxt):
    U,B,V,N,_=lm.model();a=U.get(w,0);q=.12*(a+.2)/N
    if prev:q+=.45*B.get((prev,w),0)/(U.get(prev,0)+4)
    if nxt:q+=.43*B.get((w,nxt),0)/(U.get(nxt,0)+4)
    return math.log(q)
def better(prev,w,nxt):
    A=alts(w)
    if not A:return None
    me=p(prev,w,nxt);s,g=max((p(prev,q,nxt),q) for q in A)
    return (g,round(s-me,1)) if s-me>2.5 else None
if __name__=='__main__':
    import json
    R=collections.Counter();E={}
    for n in range(int(sys.argv[1]),int(sys.argv[2])+1):
        P=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))
        for l in P['lines']:
            q=[x for x in l if isinstance(x,list) and x[0]]
            for i,x in enumerate(q):
                w=lm.core(x[0])
                if not w or len(w)<2:continue
                a=lm.core(q[i-1][0]) if i and not re.search('[.;:?!]$',q[i-1][0]) else None;b=lm.core(q[i+1][0]) if i+1<len(q) and not re.search('[.;:?!,]$',x[0]) else None
                r=better(a,w,b)
                if r:R[(w,r[0])]+=1;E.setdefault((w,r[0]),[]).append((n,r[1],a,b,x[5]))
    for k,c in sorted(E.items(),key=lambda t:-max(z[1] for z in t[1])):print(*k,c[:3])
