"""Doubtful words -> picture sheets for the eye. python tools/eyesheet.py make A B : raw/eye/sNNN.jpg + .json (only words outside tables and figures)
Every strip shows the place in the photo (word between the two red marks) with a number. Under it: grey = the words already read left and right, [blue] = what will stand between them.
An answer replaces only the blue part, so it must fit between the grey words (no word twice, none lost).
python tools/eyesheet.py save NNN < answers : one line per WRONG blue text: "12 right words" ("12 -" = nothing is there). Strips not named are taken as right."""
import sys,json,os,cv2,re,numpy as np,glob
sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
def around(n,o):
    P=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'));x0,y0,x1,y1=o[1:5];yc=(y0+y1)/2;L=[];R=[]
    for l in P['lines']:
        for x in l:
            if isinstance(x,list) and x[0] and abs(x[2]+x[4]/2-yc)<10.5:
                m=x[1]+x[3]/2
                if m<x0 and x0-x[1]-x[3]<70:L.append((m,x[0]))
                elif m>x1 and x[1]-x1<70:R.append((m,x[0]))
    return ' '.join(t for _,t in sorted(L)[-2:]),' '.join(t for _,t in sorted(R)[:2])
def items(a,b):
    import layout
    for n in range(a,b+1):
        f=f'raw/open/{n:04d}.json'
        if not os.path.exists(f):continue
        O=json.load(open(f,encoding='utf8'))
        if not O:continue
        A=layout.analyse(n);A['pitch']=24.;R=[r['box'] for r in A['regs']]
        try:R+=[q['box'] for q in layout.figures(A)]
        except Exception:pass
        im=A['im']
        RL=[l for l in A['rest']]
        def inrefs(x,y):        # lists of references are left out (REFS=1 takes them in)
            c=A['colof']([x-3,y-3,x+3,y+3]);q=[l for l in RL if l['col']==c and abs((l['box'][1]+l['box'][3])/2-y)<95]
            return len(q)>=4 and sum(bool(re.search(r'\((?:19|20)\d\d[a-z]?\)|\b(?:19|20)\d\d\b.*\bp\. ?\d|\bJ\.|Geneva|New Delhi|\bet al\b|Tech\. ?Rep|Lancet|Ibid|Govt\. of India|^\d{1,3}\. ',l['t'])) for l in q)>=.42*len(q)
        for o in O:
            x,y=(o[1]+o[3])/2,(o[2]+o[4])/2
            if not os.environ.get('REFS') and inrefs(x,y):continue
            if y<.055*A['h'] or any(b[0]-5<x<b[2]+5 and b[1]-5<y<b[3]+5 for b in R):continue
            yield n,o,im
if sys.argv[1]=='make':
    os.makedirs('raw/eye',exist_ok=True);a,b=int(sys.argv[2]),int(sys.argv[3]);k0=int(sys.argv[4]) if len(sys.argv)>4 else 1+max([int(re.findall(r's(\d+)',f)[0]) for f in glob.glob('raw/eye/s*.jpg')]+[0])
    CWI,CH,NC=366,58,4;NR=26;cells=[];meta=[];F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15);FB=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',13);k=k0
    def flush():
        global cells,meta,k
        if not cells:return
        rows=(len(cells)+NC-1)//NC;S=Image.new('RGB',(CWI*NC,CH*rows),'white')
        for i,c in enumerate(cells):S.paste(c,((i%NC)*CWI,(i//NC)*CH))
        S.save(f'raw/eye/s{k:03d}.jpg',quality=88);json.dump(meta,open(f'raw/eye/s{k:03d}.json','w',encoding='utf8'),ensure_ascii=False);print('sheet',k,len(cells),'words, pages',meta[0][0],'-',meta[-1][0]);cells=[];meta=[];k+=1
    for n,o,im in items(a,b):
        g=o[7][1:] if o[7].startswith('~') else o[5];x0,y0,x1,y1=[int(v) for v in o[1:5]];w=CWI-34;m=(x0+x1)//2;sx=max(0,min(im.shape[1]-w,m-w//2));cy=(y0+y1)//2;sy=max(0,cy-19);c=im[sy:sy+38,sx:sx+w].copy()
        for x in (x0,x1):
            if 0<=x-sx<w:c[:7,max(0,x-sx-1):x-sx+1]=(0,0,255);c[-7:,max(0,x-sx-1):x-sx+1]=(0,0,255)
        I=Image.new('RGB',(CWI,CH),'white');I.paste(Image.fromarray(c[...,::-1]),(32,0));d=ImageDraw.Draw(I);d.text((2,8),str(len(cells)+1),font=FB,fill=(200,0,0));ql,qr=around(n,o);z=lambda t:t.encode('cp1252','replace').decode('cp1252');xx=34
        for t,c_ in ((z(ql)[-16:]+' ',(130,130,130)),('['+z(g)[:34]+']',(0,0,220)),(' '+z(qr)[:18],(130,130,130))):d.text((xx,39),t,font=F,fill=c_);xx+=d.textlength(t,font=F)
        d.line([(0,CH-1),(CWI,CH-1)],fill=(200,200,200))
        cells.append(I);meta.append([n,o[0],g])
        if len(cells)==NC*NR:flush()
    flush()
else:
    k=int(sys.argv[2]);M=json.load(open(f'raw/eye/s{k:03d}.json',encoding='utf8'));A={}
    for l in sys.stdin.buffer.read().decode('utf8').splitlines():
        m=re.match(r'\s*(\d+)\s+(.*\S)\s*$',l)
        if m:A[int(m[1])]='' if m[2]=='-' else m[2]
    bad=[i for i in A if not 1<=i<=len(M)];
    if bad:print('!! no such number',bad)
    D={}
    for i,(n,id,g) in enumerate(M,1):D.setdefault(n,{})[id]=A.get(i,g)
    for n,d in D.items():
        f=f'tools/eye/p{n:04d}.json';E=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {};E.update(d);json.dump(E,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    json.dump({str(i):a for i,a in A.items()},open(f'raw/eye/done{k:03d}.json','w',encoding='utf8'),ensure_ascii=False);print('sheet',k,'saved:',len(M),'words,',len(A),'corrected by eye')
