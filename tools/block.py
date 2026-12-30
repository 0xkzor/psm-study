"""Type a damaged piece of a column again, line by line, exactly as printed (one typed line = one printed line).
python tools/block.py < file      the file holds pieces like
@ 641 L 50 605            PDF page, column (L / R / x0-x1), y of the first and of the last typed line (px, see lines.py)
hospital initiative" (BFHI), created and promoted by WHO
  It is beyond ...        two spaces in front = the line is indented (new paragraph)
~                         one empty line (keep the place)
Kept in tools/ov/pNNNN.json; final.py puts the lines in place of everything it read there. The same place typed twice: the later one wins."""
import sys,json,os,re
def cols(n):
    L=[];R=[]
    for l in json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines']:
        q=[x for x in l if isinstance(x,list) and x[0] and x[4]<40]
        if len(q)>4:
            a,b=q[0][1],q[-1][1]+q[-1][3]
            (L if (a+b)/2<LIM(n) else R).append((a,b))
    f=lambda S:(sorted(a for a,_ in S)[len(S)//6],sorted(b for _,b in S)[-len(S)//6]) if S else None
    return f(L),f(R)
def LIM(n):
    P=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'));g=P.get('gutter');return g[0] if g else P.get('w',1200)/2
def words(o):
    """typed lines -> words with boxes"""
    T=o['lines'];k=len(T);p=(o['y1']-o['y0'])/max(1,k-1);W=o['x1']-o['x0'];M=sorted(len(t.strip()) for t in T)[-max(1,k//5+1)];h=min(24,max(9,.62*(p if k>1 else 17)));out=[]
    for i,t in enumerate(T):
        if t.strip() in('','~'):continue
        ind=24*W/480 if t.startswith('  ') else 0;s=t.split();y=o['y0']+i*p;L=sum(len(w)+1 for w in s)-1;w=W-ind if L>=.86*M-(3 if ind else 0) else (W-ind)*min(1,L/M);x=o['x0']+ind;l=[]
        for q in s:
            a=w*len(q)/L;l.append([q,round(x),round(y-h/2),max(3,round(a)),round(h),3,[]]);x+=w*(len(q)+1)/L
        out.append(l)
    return out,p if k>1 else 17
def put(P,op,O):
    """used by final.py"""
    for o in O:
        N,p=words(o);inn=lambda cx,cy:o['x0']-14<cx<o['x1']+14 and o['y0']-p/2<cy<o['y1']+p/2
        P['lines']=[[x for x in l if not isinstance(x,list) or not inn(x[1]+x[3]/2,x[2]+x[4]/2)] for l in P['lines']]
        P['lines']=[l for l in P['lines'] if any(isinstance(x,list) for x in l)]+N
        op[:]=[q for q in op if not inn((q[1]+q[3])/2,(q[2]+q[4])/2)]
if __name__=='__main__':
    B=[]
    for l in sys.stdin.buffer.read().decode('utf8').replace('\r','').split('\n'):
        if l.startswith('@ '):
            _,n,c,a,b=l.split()[:5];n=int(n);x=list(map(int,c.split('-'))) if '-' in c else cols(n)[c=='R'];B.append((n,dict(x0=round(x[0]),x1=round(x[1]),y0=int(a),y1=int(b),lines=[])))
        elif B and (l.strip() or 0):B[-1][1]['lines'].append(l.rstrip())
    os.makedirs('tools/ov',exist_ok=True)
    for n,o in B:
        f=f'tools/ov/p{n:04d}.json';E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else []
        E=[e for e in E if not(abs(e['x0']-o['x0'])<40 and abs(e['x1']-o['x1'])<40 and abs(e['y0']-o['y0'])<12)]+[o];json.dump(E,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
        k=len(o['lines']);print(n,o['x0'],o['x1'],k,'lines, one every',round((o['y1']-o['y0'])/max(1,k-1),1),'px')
