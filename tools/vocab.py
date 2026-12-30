"""Word list used only to break ties between readers: words of the ENT and eye study books (seen 3+ times) + words of THIS book that two different engines read the same."""
import re,glob,collections,json,os
def build():
    V=collections.Counter()
    for b in ('../ent-study/book','../ophthalmology-study/book'):
        for f in glob.glob(b+'/*/*.md'):V.update(w.lower() for w in re.findall(r"[A-Za-z]{2,}",open(f,encoding='utf8').read()))
    V=collections.Counter({k:v for k,v in V.items() if v>=3})
    # this book: hidden layer (engine A) and reader r1 (engine B) both have the word on the same page
    P=collections.Counter()
    for n in range(1,1074):
        a,b=f'raw/hid/{n:04d}.json',f'raw/r1/{n:04d}.json'
        if not os.path.exists(b):continue
        A=json.load(open(a,encoding='utf8'))['words']
        g=lambda ws:collections.Counter(t.lower() for w in ws for t in re.findall(r"[A-Za-z]{2,}",w))
        X=g([w[0] for w in A]);Y=g([w[0] for l in json.load(open(b,encoding='utf8'))['lines'] for w in l])
        P.update(X&Y) if A else None
    out={k:[P.get(k,0),V.get(k,0)] for k in set(P)|set(V)}
    json.dump(out,open('raw/vocab.json','w',encoding='utf8'),ensure_ascii=False);print(len(P),'own',len(V),'other books')
if __name__=='__main__':build()
