"""Word pairs of ordinary medical English: the three finished books + the sure words of this book -> raw/big.pkl (word counts, pair counts). python tools/bigpairs.py"""
import glob,re,collections,pickle,sys
U=collections.Counter();B=collections.Counter();W=re.compile(r"[A-Za-z]+(?:[-'’][A-Za-z]+)*|[.;:?!]|\d[\d.,]*|\S")
for d in ('../ent-study/book','../ophthalmology-study/book','../harrison-study/book'):
    fs=glob.glob(d+'/**/*.md',recursive=True);print(d,len(fs))
    for f in fs:
        for l in open(f,encoding='utf8',errors='ignore'):
            if l.startswith(('|','<','![')):continue
            p=None
            for t in W.findall(l):
                if t[0].isalpha():
                    t=t.lower().replace('’',"'");U[t]+=1
                    if p:B[(p,t)]+=1
                    p=t
                elif t not in '*_`,()"“”\'':p=None
B=collections.Counter({k:v for k,v in B.items() if v>1})
u,b=pickle.load(open('raw/lm.pkl','rb'))
for k,v in u.items():U[k]+=2*v
for k,v in b.items():B[k]+=3*v
pickle.dump((U,B),open('raw/big.pkl','wb'),protocol=4);print(len(U),'words',len(B),'pairs',sum(U.values()))
