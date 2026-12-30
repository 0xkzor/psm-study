"""Set words by hand:  python tools/putw.py < lines   "PDFPAGE | words as read (raw/final, may span several words standing side by side on ONE line) | right words"   ("-" = nothing there). Add " | y" (px) when the words stand on the page twice.
Writes tools/eye/pNNNN.json. Words split off one missed place share one id; the rest of the piece is kept."""
import sys,json,os
def ids(n):
    V={}
    for i,l in enumerate(json.load(open(f'raw/voted/{n:04d}.json',encoding='utf8'))['lines']):
        j=-1
        for x in l:
            if isinstance(x,list):j+=1;V[(x[1],x[2])]=f'w{i}.{j}'
    f=f'raw/rr/{n:04d}.json';G=json.load(open(f,encoding='utf8'))['g'] if os.path.exists(f) else []
    def wid(x):
        k=(x[1],x[2])
        if k in V:return V[k]
        c=[g for g in G if g[0]-1<=x[1]<=g[2] and abs((g[1]+g[3])/2-x[2]-x[4]/2)<4];return f'g{c[0][0]}_{c[0][1]}' if c else None
    L=[]
    for l in json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'))['lines']:
        q=[x for x in l if isinstance(x,list) and x[0]]
        if q:L.append([(x[0],wid(x),x) for x in q])
    return L
if __name__=='__main__':
    C={};cnt=0
    for l in sys.stdin.buffer.read().decode('utf8').splitlines():
        q=[x.strip() for x in l.split('|')]
        if len(q)<3:continue
        n=int(q[0]);W=q[1].split();y=int(q[3]) if len(q)>3 else None;H=[]
        if n not in C:C[n]=ids(n)
        for L in C[n]:
            for j in range(len(L)):
                k=j;t=[]
                while k<len(L) and len(t)<len(W):t+=L[k][0].split();k+=1
                if t==W:H.append((abs(L[j][2][2]-(y or 0)),j,k,L))
        if y is None and len(H)!=1 or not H:print('!!',len(H),'places:',l,[h[3][h[1]][2][1:3] for h in H][:6]);continue
        _,j,k,L=min(H,key=lambda h:h[0]);S=[];new='' if q[2]=='-' else q[2]
        for _,g,_ in L[j:k]:
            if g not in S:S.append(g)
        if None in S:print('!! no id',l);continue
        before=[t for i,(t,g,_) in enumerate(L) if g==S[0] and i<j];after=[t for i,(t,g,_) in enumerate(L) if g==S[-1] and i>=k]
        f=f'tools/eye/p{n:04d}.json';E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {}
        for g in S:E[g]=''
        E[S[0]]=' '.join(before+[new]+after).strip();cnt+=1;json.dump(E,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    print('set',cnt)
