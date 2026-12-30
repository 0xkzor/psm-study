"""Doubtful line ends and starts (unread ink beside them, or an open word there) -> picture sheets for the eye.
python tools/endsheet.py find A B  -> raw/ends/NNNN.json ;  make A B [K] -> raw/ends/sNNN.jpg + .json
python tools/endsheet.py save NNN < answers : "12 words" = add at the end (left side: in front) ; "12 ^2 words" = they replace the last (first) 2 words ; "12 ^1 -" = nothing there. Not named = right as shown."""
import sys,json,os,re,glob
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
def find(n,ink):
    import autook,putw,layout
    U,B,N,words,S=autook.big();A=layout.analyse(n);A['pitch']=24.;R=[r['box'] for r in A['regs']]
    try:R+=[q['box'] for q in layout.figures(A)]
    except Exception:pass
    ID={(x[1],x[2],t):g for L in putw.ids(n) for t,g,x in L};f=f'raw/open/{n:04d}.json';op={o[0] for o in json.load(open(f,encoding='utf8'))} if os.path.exists(f) else set()
    W,H=A['w'],A['h'];T={}
    for l in A['rest']:
        b=l['box']
        if b[1]<.045*H or any(r[0]-5<(b[0]+b[2])/2<r[2]+5 and r[1]-5<(b[1]+b[3])/2<r[3]+5 for r in R):continue
        ws=sorted(l['ws'],key=lambda q:q[1]);T.setdefault(l['col'],[]).append([(x[0],ID.get((x[1],x[2],x[0])),x) for x in ws])
    RF=re.compile(r'\((?:19|20)\d\d[a-z]?\)|\b(?:19|20)\d\d\b.*\bp\. ?\d|\bJ\.|Geneva|New Delhi|\bet al\b|Tech\. ?Rep|Lancet|Ibid|Govt\. of India|^\d{1,3}\. ')
    out=[];core=lambda t:autook.core(t)
    for col,L in T.items():
        L.sort(key=lambda w:sum(z[2][2] for z in w)/len(w));y=lambda w:sum(z[2][2]+z[2][4]/2 for z in w)/len(w)
        tx=[' '.join(z[0] for z in w) for w in L]
        for i,w in enumerate(L):
            q=[RF.search(tx[j]) for j in range(max(0,i-4),min(len(L),i+5))]
            if len(q)>=4 and sum(map(bool,q))>=.42*len(q):continue        # reference lists
            nx=L[i+1] if i+1<len(L) and y(L[i+1])-y(w)<36 else None;pv=L[i-1] if i and y(w)-y(L[i-1])<36 else None
            for side in 'RL':
                z=w[-1] if side=='R' else w[0];yy=z[2][2]+z[2][4]/2;I=[q[2] for k in (f'{n}{col}{side}',) for q in ink.get(k,[]) if abs(q[0]-yy)<9 and (q[1].split() or [''])[-1 if side=='R' else 0]==z[0].split()[-1 if side=='R' else 0]]
                if not I and z[1] not in op:continue
                t=z[0];c=core(t);o=(nx[0][0] if side=='R' else pv[-1][0]) if (nx if side=='R' else pv) else None;d=core(o) if o else None;ok=False
                if z[1] not in op:
                    if side=='R':
                        if t.endswith('-') and d:ok=(re.sub(r'-$','',t).lower().strip('("')+d) in S
                        elif c in S and d in S:ok=B.get((c,d),0)>=2 and not re.search('[.;:?!]$',t)
                        elif re.search(r'[.:;)]$',t) and (nx is None or nx[0][2][1]-w[0][2][1]>8):ok=c in S or bool(re.search(r'\d',t))
                    else:
                        if o and o.endswith('-') and c:ok=(re.sub(r'-$','',o).lower().strip('("')+c) in S
                        elif c in S and len(c)>2 and max(I)<.95:ok=True
                        elif c in S and d in S:ok=B.get((d,c),0)>=2
                if ok:continue
                out.append(dict(side=side,col=col,w=[(a,g) for a,g,_ in w],xy=[z[2][1],yy,z[2][1]+z[2][3]],nb=o or '',ink=max(I) if I else 0,open=z[1] in op))
    return out
def keep(o):
    """False = surely right as it stands"""
    import autook
    w=o['w'];s=o['side'];t=w[-1][0] if s=='R' else w[0][0]
    if s=='L' and len(w)==1:return False                       # the same piece stands on the list as a line end
    if o['open']:return True
    S=autook.big()[4];c=autook.core(t);nb=o['nb'];k=o['ink']
    if re.fullmatch(r'\W*',t):return k>=1.5
    good=(c in S and len(c)>1) or bool(re.fullmatch(r'\(?[\d.,/–-]+[).:,;%]*|\(?[a-z]\)|[ivx]+\.|[a-z]\.',t))
    if s=='L':return not good and k>=.7 or k>=(1.5 if not t[:1].isupper() else 2.2)
    if not good:return True
    if k<1. and (re.search(r'[.,;:?!)"”]$',t) or re.match(r'[("“]',nb)):return False
    return k>=.7
if sys.argv[1]=='find':
    os.makedirs('raw/ends',exist_ok=True);ink=json.load(open('raw/endink2.json',encoding='utf8'));t=0
    for n in range(int(sys.argv[2]),int(sys.argv[3])+1):
        if not os.path.exists(f'raw/final/{n:04d}.json'):continue
        try:o=find(n,ink)
        except Exception as e:print(n,'ERR',repr(e));o=[]
        json.dump(o,open(f'raw/ends/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False);t+=len(o)
    print('line ends to look at',t)
elif sys.argv[1]=='count':
    import collections
    C=collections.Counter();T=collections.Counter()
    for n in range(int(sys.argv[2]),int(sys.argv[3])+1):
        f=f'raw/ends/{n:04d}.json'
        if not os.path.exists(f):continue
        for o in json.load(open(f,encoding='utf8')):
            C['all '+o['side']]+=1
            if keep(o):C[('open ' if o['open'] else 'ink ')+o['side']]+=1;T[f"{n}{o['col']}{o['side']}"]+=1
    print(C,sum(v for k,v in C.items() if k[0]!='a'));print(T.most_common(60))
elif sys.argv[1]=='make':
    import cv2
    from PIL import Image,ImageDraw,ImageFont
    CW,CH,NC,NR=500,66,3,23;F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14);FB=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',12);k=int(sys.argv[4]) if len(sys.argv)>4 else 1+max([int(re.findall(r's(\d+)',f)[0]) for f in glob.glob('raw/ends/s*.jpg')]+[0]);cells=[];meta=[]
    def flush():
        global cells,meta,k
        if not cells:return
        S=Image.new('RGB',(CW*NC,CH*((len(cells)+NC-1)//NC)),'white')
        for j,c in enumerate(cells):S.paste(c,((j%NC)*CW,(j//NC)*CH))
        S.save(f'raw/ends/s{k:03d}.jpg',quality=88);json.dump(meta,open(f'raw/ends/s{k:03d}.json','w',encoding='utf8'),ensure_ascii=False);print('sheet',k,len(cells),'pdf',meta[0][0],'-',meta[-1][0]);cells=[];meta=[];k+=1
    for n in range(int(sys.argv[2]),int(sys.argv[3])+1):
        f=f'raw/ends/{n:04d}.json'
        if not os.path.exists(f):continue
        O=[o for o in json.load(open(f,encoding='utf8')) if keep(o)]
        if not O:continue
        im=cv2.imread(f'raw/str/{n:04d}.jpg');H,W=im.shape[:2]
        for o in O:
            s=o['side'];x0,cy,x1=o['xy'];cy=int(cy);y0=max(0,cy-22);w=460;sx=int(min(W-w,max(0,x1-w+95)) if s=='R' else max(0,min(W-w,x0-80)));c=im[y0:y0+48,sx:sx+w].copy();xm=int(x1 if s=='R' else x0)-sx
            c[:6,max(0,xm-1):xm+1]=(0,0,255);c[-6:,max(0,xm-1):xm+1]=(0,0,255)
            I=Image.new('RGB',(CW,CH),'white');I.paste(Image.fromarray(c[...,::-1]),(34,0));d=ImageDraw.Draw(I);d.text((2,8),str(len(cells)+1),font=FB,fill=(200,0,0));z=lambda t:t.encode('cp1252','replace').decode('cp1252');xx=36;q=[a for a,_ in o['w']];nb=o['nb']
            if s=='R':P=((' '.join(q[:-1])[-26:]+' ',(130,130,130)),('['+q[-1]+']',(0,0,220)),(' > '+nb[:20],(130,130,130)))
            else:P=((nb[-20:]+' > ',(130,130,130)),('['+q[0]+']',(0,0,220)),(' '+' '.join(q[1:])[:26],(130,130,130)))
            for t,e in P:t=z(t);d.text((xx,48),t,font=F,fill=e);xx+=d.textlength(t,font=F)
            d.line([(0,CH-1),(CW,CH-1)],fill=(210,210,210));cells.append(I);meta.append([n,s,o['w']])
            if len(cells)==NC*NR:flush()
    flush()
else:
    k=int(sys.argv[2]);M=json.load(open(f'raw/ends/s{k:03d}.json',encoding='utf8'));A={}
    for l in sys.stdin.buffer.read().decode('utf8').splitlines():
        m=re.match(r'\s*(\d+)\s+(?:\^(\d+)\s+)?(.*\S)\s*$',l)
        if m:A[int(m[1])]=(int(m[2] or 0),'' if m[3]=='-' else m[3])
    bad=[i for i in A if not 1<=i<=len(M)]
    if bad:print('!! no such number',bad)
    for j,(n,side,w) in enumerate(M,1):
        r,new=A.get(j,(0,''));f=f'tools/eye/p{n:04d}.json';E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {}
        kk=max(r,1);sel=w[-kk:] if side=='R' else w[:kk];ids=[]
        for _,g in sel:
            if g not in ids:ids.append(g)
        if None in ids:
            if j in A:print('!! no id',n,j,sel)
            continue
        keep=[t for t,g in w if g in ids]
        if side=='R':stay=keep[:len(keep)-r] if r else keep;txt=' '.join(stay+[new]).strip()
        else:stay=keep[r:] if r else keep;txt=' '.join([new]+stay).strip()
        if j not in A and ids[0] in E:continue
        for g in ids:E[g]=''
        E[ids[0]]=txt;json.dump(E,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    json.dump({str(a):b for a,b in A.items()},open(f'raw/ends/done{k:03d}.json','w',encoding='utf8'),ensure_ascii=False);print('sheet',k,'saved',len(M),'lines,',len(A),'corrected by eye')
