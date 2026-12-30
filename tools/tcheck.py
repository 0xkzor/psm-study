"""Second check of typed tables: every number and long word the readers see inside the table box against tables_src/<id>.md.
python tools/tcheck.py A B (PDF pages) -> only tables with a difference. Look at each one on its picture; the picture is right, not the reader."""
import json,re,os,sys,collections
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib');import vote,tsheet
def toks(s):
    s=re.sub(r'(?<=\d),(?=\d{2,3}\b)','',s.replace('—','-').replace('–','-').replace('−','-'))
    return [w.lower() for w in re.findall(r"[A-Za-z]{4,}|\d+(?:\.\d+)?",s)]
def check(i,n,x,cache={}):
    f=f'tables_src/{i}.md'
    if not os.path.exists(f):return None
    if n not in cache:
        cache.clear();R,w,h=vote.load(n);o=[r for r in('r3','r2','r1','r0','hid') if r in R];vote.register(R,o[0],w,h);cache[n]=R
    R=cache[n];md=re.sub(r'\(p\. \d+\)','',open(f,encoding='utf8').read());md=re.sub(r"\*\(added:.*?\)\*","",md);mine=collections.Counter(toks(re.sub(r'<br>|[*|]',' ',md)));mw=' '.join(mine)
    x0,y0,x1,y1=x['box'];rd={}
    for r,L in R.items():
        c=collections.Counter()
        for l in L:
            t=' '.join(q[0] for q in sorted(l,key=lambda q:q[1]) if x0-4<=q[1]+q[3]/2<=x1+4 and y0-4<=q[2]+q[4]/2<=y1+4)
            c.update(toks(t))
        rd[r]=c
    eng=[rd.get('hid')]+[rd[r] for r in rd if r!='hid'];eng=[e for e in eng if e]
    if not eng:return None
    cnt=collections.Counter()
    for e in eng:
        for w in e:cnt[w]+=1
    need=2 if len(eng)>1 else 1
    miss=[]
    for w,c in cnt.items():
        if c<need:continue
        k=sorted((e[w] for e in eng),reverse=True)[need-1]
        if re.match(r'\d',w):
            if k>mine.get(w,0):miss.append(f'{w}x{k-mine.get(w,0)}')
        elif w not in mw and len(w)>=5 and vote.known(w)>=.6:miss.append(w)
    allr=' '.join(' '.join(e) for e in eng);extra=[w for w in mine if re.match(r'\d',w) and mine[w]>max(e.get(w,0) for e in eng)]
    wx=[w for w in mine if not re.match(r'\d',w) and w not in allr and len(w)>=5][:10]
    return miss,extra,wx
if __name__=='__main__':
    k=t=0
    for i,n,x in tsheet.items(int(sys.argv[1]),int(sys.argv[2]),todo=False):
        r=check(i,n,x)
        if r is None:continue
        t+=1
        if r[0] or r[1]:k+=1;print(i,'pdf',n,'| readers see, typed lacks:',r[0][:25],'| typed numbers not seen:',r[1][:20],'| words not seen:',r[2])
    print(k,'of',t,'typed tables to look at')
