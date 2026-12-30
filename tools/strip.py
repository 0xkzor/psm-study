"""Curled line ends of whole pages, read by eye.
python tools/strip.py make n[RL] n[RL] ...  -> raw/strip/zK.png (2 pages per picture, each cut into an upper and a lower half; R = right side of the photo, L = left side) and the list: number, last words read (first words for L)
python tools/strip.py save < answers : page header line "50R", then "number words" = add these words at the end (start) ; "number ^2 words" = they replace the last (first) 2 words ; "number ^1 -" = word is wrong, nothing there.
Header "50R<" = the answers below it are about the START of the lines of that list, "50L>" = about the END."""
import sys,json,os,re,glob
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
def table(n,side):
    import layout
    A=layout.analyse(n);A['pitch']=24.;R=[r['box'] for r in A['regs']]
    try:R+=[q['box'] for q in layout.figures(A)]
    except Exception:pass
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
    W,H=A['w'],A['h'];T=[]
    for l in A['rest']:
        b=l['box']
        if b[1]<.045*H or any(r[0]-5<(b[0]+b[2])/2<r[2]+5 and r[1]-5<(b[1]+b[3])/2<r[3]+5 for r in R):continue
        if A['two'] and l['col']!='F' and l['col']!=side:continue
        ws=sorted(l['ws'],key=lambda q:q[1]);T.append((l,[(x[0],wid(x),x) for x in ws]))
    T.sort(key=lambda t:(t[1][-1] if side=='R' else t[1][0])[2][2]);return A,T
if sys.argv[1]=='make':
    from PIL import Image,ImageDraw,ImageFont
    os.makedirs('raw/strip',exist_ok=True);FB=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',17);Z=[];k=1+max([int(re.findall(r'z(\d+)',f)[0]) for f in glob.glob('raw/strip/z*.png')]+[0])
    for a in sys.argv[2:]:
        n,side=int(a[:-1]),a[-1];A,T=table(n,side);im=A['im'];H,W=im.shape[:2];cw=int(os.environ.get('CW','168'));S=1.9
        c=im[:,W-cw:W] if side=='R' else im[:,:cw];y0=int(min(t[0]['box'][1] for t in T))-20;y1=int(max(t[0]['box'][3] for t in T))+20;y0=max(0,y0);c=c[y0:y1]
        I=Image.new('RGB',(int(cw*S)+46,int((y1-y0)*S)),'white');I.paste(Image.fromarray(c[...,::-1]).resize((int(cw*S),int((y1-y0)*S)),Image.BICUBIC),(40 if side=='R' else 0,0));d=ImageDraw.Draw(I);M=[];print(f'== {a}')
        for i,(l,w) in enumerate(T,1):
            x=w[-1 if side=='R' else 0][2];y=(x[2]+x[4]/2-y0)*S;q=w if side=='R' else w
            # number at the height of the line where the strip begins
            v=[z[2] for z in w if (z[2][1]+z[2][3]>W-cw if side=='R' else z[2][1]<cw)]
            if v:z=v[0] if side=='R' else v[-1];y=(z[2]+z[4]/2-y0)*S
            d.text((4 if side=='R' else int(cw*S)+6,y-10),str(i),font=FB,fill=(200,0,0));M.append([(t,g) for t,g,_ in w])
            print(i,' '.join(t for t,_,_ in (w[-5:] if side=='R' else w[:5])))
        json.dump(M,open(f'raw/strip/{n:04d}{side}.json','w',encoding='utf8'),ensure_ascii=False)
        # cut between two lines near the middle
        nh=-(-I.height//1560);cuts=[0]
        for q in range(1,nh):
            t=I.height*q/nh;ys=sorted(((z[1][-1 if side=='R' else 0][2][2]-3-y0)*S for z in T),key=lambda v:abs(v-t));cuts.append(int(ys[0]))
        cuts.append(I.height)
        for u,v in zip(cuts,cuts[1:]):Z.append(I.crop((0,u,I.width,v)))
    while Z:
        q,Z=Z[:4],Z[4:];S_=Image.new('RGB',(sum(i.width for i in q)+8*(len(q)-1),max(i.height for i in q)),(120,120,120));x=0
        for i in q:S_.paste(i,(x,0));x+=i.width+8
        S_.save(f'raw/strip/z{k}.png');print('picture',f'raw/strip/z{k}.png',S_.size);k+=1
else:
    P=None;c=0
    for l in sys.stdin.buffer.read().decode('utf8').splitlines():
        m=re.match(r'\s*(\d+)([RL])([<>]?)\s*$',l)
        if m:P=(int(m[1]),m[2]);op={'<':'L','>':'R'}.get(m[3],m[2]);M=json.load(open(f'raw/strip/{P[0]:04d}{P[1]}.json',encoding='utf8'));continue
        m=re.match(r'\s*(\d+)\s+(?:\^(\d+)\s+)?(.*\S)\s*$',l)
        if not m:continue
        n,_=P;side=op;w=M[int(m[1])-1];k=int(m[2] or 0);new='' if m[3]=='-' else m[3];f=f'tools/eye/p{n:04d}.json';E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {}
        kk=max(k,1);sel=w[-kk:] if side=='R' else w[:kk];ids=[]
        for _,g in sel:
            if g not in ids:ids.append(g)
        if None in ids:print('!! no id',n,l);continue
        keep=[t for t,g in w if g in ids];
        # words of the same piece that stay
        if side=='R':stay=keep[:len(keep)-k] if k else keep;txt=' '.join(stay+[new]).strip()
        else:stay=keep[k:] if k else keep;txt=' '.join([new]+stay).strip()
        for g in ids:E[g]=''
        E[ids[0]]=txt;c+=1;json.dump(E,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    print('line ends saved',c)
