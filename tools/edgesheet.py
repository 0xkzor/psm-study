"""Lines that run into the edge of the photo -> picture sheets for the eye (letters that the photo cuts are completed by hand).
python tools/edgesheet.py make A B : raw/edge/sNN.jpg + .json . Every cell: picture of the line end, number, the read words, [blue] = the word at the edge, > = first word of the next line.
python tools/edgesheet.py save NN < answers : "12 right word" (12 - = nothing) ; "12 ^2 right words" replaces the last (left edge: first) 2 words. Not named = right as shown."""
import sys,json,os,re,glob
sys.path.insert(0,'tools');os.environ.setdefault('VOTED','1')
def items(a,b):
    import layout,vote;vote.voc();from pagemap import printed
    for n in range(a,b+1):
        f=f'raw/voted/{n:04d}.json'
        if not os.path.exists(f):continue
        p=printed(n)
        if p is None or os.path.exists(f'tools/hand/p{p:04d}.md' if isinstance(p,int) else 'x'):continue
        d=json.load(open(f,encoding='utf8'));W=d['w'];Q=[]
        for i,l in enumerate(d['lines']):
            w=[x for x in l if isinstance(x,list)]
            if w:Q.append((i,w,min(x[1] for x in w),max(x[1]+x[3] for x in w)))
        for side in 'LR':
            T=[q for q in Q if (q[2]<=5 if side=='L' else q[3]>=W-5)]
            if len(T)<3:continue
            T=[q for q in Q if (q[2]<=14 if side=='L' else q[3]>=W-22)];A=layout.analyse(n);A['pitch']=24.;R=[r['box'] for r in A['regs']]
            try:R+=[q['box'] for q in layout.figures(A)]
            except Exception:pass
            for i,w,x0,x1 in T:
                x=w[0] if side=='L' else w[-1];cx,cy=x[1]+x[3]/2,x[2]+x[4]/2
                if cy<.045*d['h'] or any(b[0]-5<cx<b[2]+5 and b[1]-5<cy<b[3]+5 for b in R):continue
                far=(x[1]>8 if side=='L' else x[1]+x[3]<W-8);t=re.sub(r'^\W+|\W+$','',x[0])
                if far and x[5]>=2 and vote.known(t)>=.99:continue      # whole word, clear of the edge
                # first word of the next line of the same column (right edge) / last word of the line before (left edge)
                nb=[q for q in Q if (0<(q[1][0][2]-w[0][2])<34 if side=='R' else 0<(w[-1][2]-q[1][-1][2])<34) and (abs(q[2]-x0)<60 if side=='R' else abs(q[3]-x1)<90)]
                nb=min(nb,key=lambda q:abs(q[1][0][2]-w[0][2])) if nb else None
                yield n,i,side,w,x,(nb[1][0][0] if side=='R' else nb[1][-1][0]) if nb else '',A['im']
if sys.argv[1]=='make':
    from PIL import Image,ImageDraw,ImageFont
    os.makedirs('raw/edge',exist_ok=True)
    CW,CH,NC,NR=500,62,3,26;F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14);FB=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',12);k=1+max([int(re.findall(r's(\d+)',f)[0]) for f in glob.glob('raw/edge/s*.jpg')]+[0]);cells=[];meta=[]
    def flush():
        global cells,meta,k
        if not cells:return
        S=Image.new('RGB',(CW*NC,CH*((len(cells)+NC-1)//NC)),'white')
        for j,c in enumerate(cells):S.paste(c,((j%NC)*CW,(j//NC)*CH))
        S.save(f'raw/edge/s{k:02d}.jpg',quality=88);json.dump(meta,open(f'raw/edge/s{k:02d}.json','w',encoding='utf8'),ensure_ascii=False);print('sheet',k,len(cells),'pdf',meta[0][0],'-',meta[-1][0]);cells=[];meta=[];k+=1
    for n,i,s,w,x,nb,im in items(int(sys.argv[2]),int(sys.argv[3])):
        cy=int(x[2]+x[4]/2);H,W=im.shape[:2];y0=max(0,cy-20);c=im[y0:y0+44,(W-460 if s=='R' else 0):(W if s=='R' else 460)].copy()
        I=Image.new('RGB',(CW,CH),'white');I.paste(Image.fromarray(c[...,::-1]),(34,0));d=ImageDraw.Draw(I);d.text((2,8),str(len(cells)+1),font=FB,fill=(200,0,0));z=lambda t:t.encode('cp1252','replace').decode('cp1252');xx=36
        if s=='R':P=((' '.join(q[0] for q in w[:-1])[-26:]+' ',(130,130,130)),('['+w[-1][0]+']',(0,0,220)),(' > '+nb[:20],(130,130,130)))
        else:P=((nb[-20:]+' > ',(130,130,130)),('['+w[0][0]+']',(0,0,220)),(' '+' '.join(q[0] for q in w[1:])[:26],(130,130,130)))
        for t,q in P:t=z(t);d.text((xx,45),t,font=F,fill=q);xx+=d.textlength(t,font=F)
        d.line([(0,CH-1),(CW,CH-1)],fill=(210,210,210));cells.append(I);meta.append([n,i,s,len(w),w[-1][0] if s=='R' else w[0][0]])
        if len(cells)==NC*NR:flush()
    flush()
else:
    k=int(sys.argv[2]);M=json.load(open(f'raw/edge/s{k:02d}.json',encoding='utf8'));A={}
    for l in sys.stdin.buffer.read().decode('utf8').splitlines():
        m=re.match(r'\s*(\d+)\s+(?:\^(\d+)\s+)?(.*\S)\s*$',l)
        if m:A[int(m[1])]=(int(m[2] or 1),'' if m[3]=='-' else m[3])
    bad=[i for i in A if not 1<=i<=len(M)]
    if bad:print('!! no such number',bad)
    for j,(n,i,s,L,t) in enumerate(M,1):
        c,a=A.get(j,(1,None));f=f'tools/eye/p{n:04d}.json';os.makedirs('tools/eye',exist_ok=True);E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {}
        ids=[f'w{i}.{q}' for q in (range(L-c,L) if s=='R' else range(c))]
        if a is None:E.setdefault(ids[0],'=')
        else:
            for q in ids:E[q]=''
            E[ids[0]]=a
        json.dump(E,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    json.dump({str(a):b for a,b in A.items()},open(f'raw/edge/done{k:02d}.json','w',encoding='utf8'),ensure_ascii=False);print('sheet',k,'saved',len(M),'lines,',len(A),'completed by eye')
