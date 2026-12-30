"""Printed subject index (3 columns) -> tools/hand/pPPPP.md draft. python tools/idx.py PDF [PDF ..]
Lines of the voted page are put into 3 columns; indents become sub-entries; a line without a new entry (only a number, or an extra-deep indent) joins the line above. Doubtful words are printed for the eye."""
import sys,json,re,numpy as np
sys.path.insert(0,'tools')
from pagemap import printed
def run(n):
    P=json.load(open(f'raw/voted/{n:04d}.json',encoding='utf8'));h=P.get('h') or 1612;W=[x for l in P['lines'] for x in l if isinstance(x,list) and x[0].strip() and x[2]>.05*h]
    xs=np.array([x[1] for x in W]);ys=np.array([x[2]+x[4]/2 for x in W]);w=max(x[1]+x[3] for x in W)
    # rows inside a column: words whose left neighbour is far away start a column line
    L=[];used=set();order=sorted(range(len(W)),key=lambda i:(W[i][1]))
    for i in order:
        if i in used:continue
        cur=[i];used.add(i)
        while True:
            a=W[cur[-1]];best=None
            for j in range(len(W)):
                if j in used:continue
                b=W[j];g=b[1]-a[1]-a[3]
                if -8<g<34 and abs((b[2]+b[4]/2)-(a[2]+a[4]/2))<9.5 and (best is None or g<best[0]):best=(g,j)
            if not best:break
            cur.append(best[1]);used.add(best[1])
        L.append(cur)
    R=[]
    for c in L:
        t=' '.join(W[i][0] for i in c);x=W[c[0]][1];y=float(np.median([W[i][2]+W[i][4]/2 for i in c]));R.append([x,y,t,min(W[i][5] for i in c)])
    R=[r for r in R if re.search(r'[A-Za-z0-9]',r[2])]
    # column left edges: fitted lines through the leftmost starts
    k=[r for r in R if len(r[2])>4];X=np.array([r[0] for r in k]);best=None
    for c1 in range(int(.33*w),int(.48*w),4):
        for c2 in range(int(.62*w),int(.76*w),4):
            s=0
            for a,b in ((0,c1),(c1,c2),(c2,w)):
                z=np.sort(X[(X>=a)&(X<b)]);
                if len(z)>5:s+=np.mean(np.minimum(np.abs(z-np.percentile(z,20)),60))
            # no line may cross a border
            s+=3*sum(1 for r in k if any(r[0]<c-14 and r[0]+9*len(r[2])>c+20 for c in(c1,c2)))
            if best is None or s<best[0]:best=(s,c1,c2)
    _,c1,c2=best;out=[];doubt=[]
    for a,b in ((0,c1),(c1,c2),(c2,w+1)):
        C=sorted([r for r in R if a<=r[0]<b],key=lambda r:r[1])
        if not C:continue
        # left edge drifts with y
        Y=np.array([r[1] for r in C]);Z=np.array([r[0] for r in C],float);p=np.polyfit(Y,Z,1)
        for _ in range(30):
            e=Z-np.polyval(p,Y);wt=np.where(np.abs(e)<4,1,4/np.maximum(np.abs(e),1e-9))*np.where(e>0,.35,1.);p=np.polyfit(Y,Z,1,w=wt)
        for r in C:
            d=r[0]-np.polyval(p,r[1]);t=re.sub(r'\s+([,;.])',r'\1',r[2]).strip();lv=0 if d<14 else 1 if d<47 else 2
            if re.fullmatch(r'\W*[A-Z]\W*',t) :out.append(['L',re.sub(r'\W','',t),r[1]]);continue
            if out and out[-1][0]!='L' and (lv==2 or re.fullmatch(r'[\d,\s]+',t) or (lv==1 and not re.search(r'\d$',out[-1][1]) and not re.search(r'\d',out[-1][1]) and out[-1][0]==1)):out[-1][1]+=' '+t
            else:out.append([lv,t,r[1]])
            if r[3]==1 or not re.search(r'(\d|^[A-Z][\w\s,()\'-]+)$',t):doubt.append((t,round(r[0]),round(r[1])))
    md=['## INDEX' if printed(n)==1051 else '']
    for lv,t,_ in out:md.append(f'\n### {t}\n' if lv=='L' else '  '*lv+'- '+t)
    return '\n'.join(md).strip()+'\n',doubt,len(out)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        t,d,k=run(n);open(f'tools/hand/p{printed(n):04d}.md','w',encoding='utf8',newline='\n').write(t);print(n,printed(n),k,'entries; look at:',d[:60])
