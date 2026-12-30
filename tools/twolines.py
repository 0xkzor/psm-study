"""lines that are second copies: every word (2+ letters) of a short line stands in twice/ and its partner stands in another line
-> adds those words to tools/ghost.json   python tools/twolines.py [write]"""
import sys,json,re,os
nm=lambda s:re.sub(r'\W','',s).lower()
G=json.load(open('tools/ghost.json',encoding='utf8'));hand={int(f[1:5]) for f in os.listdir('tools/hand') if f.startswith('p')}
tot=0;np=0;ex=[];left=0
for f in sorted(os.listdir('raw/t/twice')):
    n=int(f[:4]);T=json.load(open('raw/t/twice/'+f,encoding='utf8'))
    if not T:continue
    L=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines'];fl={}
    for t,b,i,k,c,m in T:fl.setdefault(i,[]).append((t,b))
    W={i:[x for x in l if isinstance(x,list) and x[0]] for i,l in enumerate(L)}
    gone=set();add=[]
    for i in sorted(fl,key=lambda i:len(W[i])):
        w=[x for x in W[i] if len(nm(x[0]))>1]
        if not w or len(fl[i])<len(w):continue
        ok=True
        for x in w:                       # partner in another line that stays, at least as long
            cx,cy=x[1]+x[3]/2,x[2]+x[4]/2
            if not any(j!=i and j not in gone and len(W[j])>=len(W[i]) and nm(y[0])==nm(x[0]) and abs(y[1]+y[3]/2-cx)<=x[3]/2+45 and abs(y[2]+y[4]/2-cy)<=27 for j in fl for y in W[j]):ok=False;break
        if ok:gone.add(i);add+=[[x[1],x[2],x[0]] for x in W[i]]
    left+=sum(1 for i in fl if i not in gone for _ in fl[i])
    if add:
        np+=1;tot+=len(add);old=G.setdefault(str(n),[]);G[str(n)]=old+[a for a in add if a not in old]
        if len(ex)<40 or n%60==0:ex.append(f"{n}: "+' | '.join(' '.join(x[0] for x in W[i]) for i in sorted(gone)))
print(np,'pages',tot,'words; flagged words left',left);print('\n'.join(e[:200] for e in ex))
if 'write' in sys.argv:json.dump(G,open('tools/ghost.json','w',encoding='utf8'),ensure_ascii=False)
