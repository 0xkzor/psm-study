"""words that stand twice in the final reading although no single reader saw them twice at that place -> raw/t/twice/NNNN.json   python tools/twice.py A B
a word counts for a place when it lies within half its width + 45 px sideways and 27 px up or down"""
import sys,json,re,os
sys.path.insert(0,'tools');import vote
nm=lambda s:re.sub(r'\W','',s).lower()
def page(n):
    D=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'));R=vote.load(n);R=R if isinstance(R,dict) else R[0]
    F=[(x,i,len([y for y in l if isinstance(y,list) and y[0]])) for i,l in enumerate(D['lines']) for x in l if isinstance(x,list) and x[0]]
    def idx(L):
        d={}
        for a in L:
            t=nm(a[0])
            if len(t)>1:d.setdefault(t,[]).append((a[1]+a[3]/2,a[2]+a[4]/2))
        return d
    def near(b,d,t):
        cx,cy=b[1]+b[3]/2,b[2]+b[4]/2;return [a for a in d.get(t,()) if abs(a[0]-cx)<=b[3]/2+45 and abs(a[1]-cy)<=27]
    RW={k:[w for l in (v['lines'] if isinstance(v,dict) else v) for w in (l if isinstance(l[0],(list,tuple)) else [l])] for k,v in R.items()};RW={k:idx(v) for k,v in RW.items()};FF=idx([a for a,_,_ in F])
    out=[]
    for x,i,k in F:
        t=nm(x[0])
        if len(t)<2:continue
        f=near(x,FF,t)
        if len(f)<2:continue
        m=max((len(near(x,L,t)) for L in RW.values()),default=0)
        if m and len(f)>m:out.append([x[0],x[1:5],i,k,len(f),m])
    return out
if __name__=='__main__':
    os.makedirs('raw/t/twice',exist_ok=True)
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        if os.path.exists(f'raw/final/{n:04d}.json') and not os.path.exists(f'raw/t/twice/{n:04d}.json'):json.dump(page(n),open(f'raw/t/twice/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False)
