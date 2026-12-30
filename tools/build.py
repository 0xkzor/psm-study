"""Pages -> book/ chapter files, images/ (tables, figures). python tools/build.py [--noimg] [chapter ...]
Page contents: raw/voted + layout.py; typed tables: tables_src/pPPPP_tNUM.md, or pPPPP_xK.md for the K-th one without a number; word repairs: tools/word_fixes.json; whole pages typed by hand: tools/hand/pPPPP.md"""
import json,re,os,sys,cv2,shutil,collections,glob
sys.path.insert(0,'tools');import layout;from pagemap import printed,pdf,DUP,MISSING
C=json.load(open('tools/chapters.json',encoding='utf8'));VOC=json.load(open('raw/vocab.json',encoding='utf8'))
START={c[2] for c in C['chapters']}
BOOK="Park's Textbook of Preventive and Social Medicine (K. Park), 28th ed. 2025"
def slug(t,n=46):return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-')[:n].strip('-') or 'part'
def kn(w):
    a,b=VOC.get(w.lower(),(0,0));return a+min(b,3)
def soft(t):
    """word split at a line end: joined when the joined word is known, hyphen kept when both halves are words of their own"""
    def r(m):
        a,b=m[1],m[2]
        if kn(a+b)>=1:return a+b
        if len(a)>2 and len(b)>2 and kn(a)>=3 and kn(b)>=3 and a.lower() not in PRE:return a+'-'+b
        return a+b
    return re.sub(r"([A-Za-z]+)\u00ad([A-Za-z]+)",r,t).replace('\u00ad','-')
FIX=json.load(open('tools/word_fixes.json',encoding='utf8')) if os.path.exists('tools/word_fixes.json') else {}
FIXP=[(re.compile(r'(?<![A-Za-z0-9])'+re.escape(a)+r'(?![A-Za-z0-9])'),b) for a,b in FIX.items()]
def midcap(m):
    # a capital that slipped into the middle of a plain word ("diSease") is lowered when the lower-case word is well known and the other form is not
    w=m[0];l=w[0]+w[1:].lower()
    return l if kn(l)>=20 and VOC.get(w,(0,0))[0]<3 else w
PRE={'con','pro','inter','per','sub','trans','com','dis','pre','for','der','under','over','super','tion','ment','able'}
ABB=set('etc viz approx fig figs vs al eg ie no nos sp spp var wt vol ed eds min max hr hrs sec secs temp dept govt resp inj tab cap syr lit cu sq ft avg dr mr st incl excl wk wks yr yrs mth mths staph strep staphylo strepto shig trep clostr myco anoph approximately_ cont contd ref refs ht dist distt pop rev prof assoc'.split())
def stop(m):
    # a full stop before a small letter is a comma that lost its tail
    w=m[1];return m[0] if w.lower() in ABB or (w[0].isupper() and kn(w)<8) or kn(w)<2 else f'{w}, {m[2]}'
def degrees(t):
    """the degree sign was read as 0 / o: "+80 C", "37 oc", "106 OF" """
    t=re.sub(r'(?<![A-Za-z\d.,])(\d{1,4}(?:\.\d{1,2})?)\s?[oO](?:\s?[cC](?![A-Za-z0-9]|\.ft)| ?C(?=\.(?:\s|$)))',r'\1°C',t)
    t=re.sub(r'(?<![A-Za-z\d.,])(\d{1,3}(?:\.\d{1,2})?|\d{1,2}\.\d)0\s?(?:C(?![A-Za-z0-9])|c(?![A-Za-z0-9.]))',r'\1°C',t)
    t=re.sub(r'(?<![A-Za-z\d.,])((?:[6-9]\d|1\d\d)(?:\.\d)?)(?:0\s?F|\s?[oO]\s?F)(?![A-Za-z0-9])(?! ACT)',r'\1°F',t)
    return re.sub(r'(?<=\d)[º˚]\s?(?=[CF]\b)','°',t)
def dots(t):
    """a printed : ' or - that was read as a fat dot"""
    t=re.sub(r'[ .,;]*[•·]\s*$',' :',t) if len(t)>12 else t
    t=re.sub(r"(?<=[a-z])•s\b","'s",t);t=re.sub(r"^(\W*)•(?=[^\"•]*\")",r'\1"',t) if t.count('"')%2 else t
    t=re.sub(r'(?<=\w)[-–]?•(?=[A-Z\d][A-Za-z]*\b)(?=[A-Z]{2}|\d|child)','-',t);t=re.sub(r'\b(Soil|Mini|TB)•\s?(?=[A-Z])',r'\1-',t)      # MDR•TB, NFHS•5
    t=re.sub(r'-•(?=[a-z])','-',t);t=re.sub(r'(?<=ß)•','-',t)
    if t.count('"')%2:t=re.sub(r'(?<=[ (])\s*•\s?(?=[A-Za-z][^•"]{1,45}")','"',t,count=1)            # a lost opening quotation mark
    t=re.sub(r'(?<=[a-z)\d])\s?•\s*(?=(?:The|A|An|In|It|During|After|Rice|Female|Natural|Suffice|This|There|One|Since|Following|All|Known|Total)\b(?! \w+ (?:ANTIGEN|BASED)))','. ',t) if not re.search(r'(following|follows|are|include|through|with|report|collect|patient:|asking|about:)[^•]{0,12}•',t) else t
    t=re.sub(r'(?<=[.;,] )•\s?(?=[A-Z])','',t)
    t=re.sub(r'(?<=following)\s?•\s?|(?<=follows)\s?•\s?|(?<=follows \(\d\))\s?•\s?|(?<=follows \(\d\d\))\s?•\s?|(?<=follows \(\d\d\d\))\s?•\s?|(?<=include)\s?•\s?|(?<=include \(\d\d\))\s?•\s?|(?<=are \(\d\d\))\s?•\s?',' : ',t)
    t=re.sub(r'\b([Aa]bout|of|the|in|at|and|to|a|\d+) ?•\s?(?=[A-Za-z\d(])',lambda m:m[1]+' ',t) if len(re.findall('•',t))<3 else t
    t=re.sub(r'\b(e\.g|i\.e)•\'?',r'\1.',t);t=re.sub(r'\s?•\s?(?=\()',' ',t);t=re.sub(r'(?<=\d)• (?=[A-Z][a-z])','. ',t);t=re.sub(r'(?<=below)\s?•\s?',' : ',t);t=re.sub(r'(?<=[A-Z]{3})•(?=\d)','-',t)
    t=re.sub(r'(?<=[A-Z]{3}[)\s])\s?•\s?(?=[A-Z][a-z])',' : ',t)
    t=re.sub(r"\b([A-Za-z]+)•\.?([a-z]+)\b",lambda m:f'{m[1]}-{m[2]}' if len(m[1])<=5 or m[2] in('up','ups','to','day','year','term') or VOC.get(f'{m[1]}-{m[2]}'.lower(),(0,0))[0] else f'{m[1]} {m[2]}',t)
    t=re.sub(r'(?<=[A-Za-z,;)])\s*•\s*\.?(?=[a-z])',' ',t);return re.sub(r'(?<=[a-z0-9)])\s?•\s?(?=[,.;:)])','',t)
def refs(t):
    """(IO) -> (10), (l) -> (1), Table IO -> Table 10"""
    t=re.sub(r'\((?:IO|lO|1O|Io|lo|I0|l0)\)','(10)',t);t=re.sub(r'\(l\)','(1)',t)
    if '(II)' not in t:t=re.sub(r'\(I\)','(1)',t)
    t=re.sub(r'(?<=[a-z0-9] )(?<!ondary )(?<!ulphur )(?<!mycin )\(S\)(?=[\s.,;:]|$)','(8)',t)
    t=re.sub(r'\b(Table|Fig\.|Figure) (?:li|ll|Il)\b(?! \()',r'\1 1,',t);t=re.sub(r'\b(Table|Fig\.|Figure) [lI]\b',r'\1 1',t);t=re.sub(r'\b(Table|Fig\.|Figure) (?:IO|lO|1O)\b',r'\1 10',t)
    t=re.sub(r'(?<![A-Za-z])[iIl]9(?=[4-9]\d\b)','19',t)
    return re.sub(r'\b(?!had\b|that\b)([a-z]{2,})(?: \1\b)+',r'\1',t)
def tidy(t):
    t=refs(dots(degrees(t)))
    t=t.replace('—','–');t=re.sub(r'\b(e\.g|i\.e|viz)\.\.(?!\.)',r'\1.,',t);t=re.sub(r'\betc\.\.(?=\s+[a-z(])','etc.,',t);t=re.sub(r'(?<=[A-Za-z)])\.\.(?=\s|$)','.',t)
    t=re.sub(r"\b([A-Za-z][a-z'’-]{2,})\. ([a-z]{2,})",stop,t);t=re.sub(r'\bB C\.','B.C.',t);t=re.sub(r'\bA D\.','A.D.',t)
    t=soft(t);t=t.replace('``','"').replace("''",'"')
    t=re.sub(r'(?<=[a-z,] )(Of|Or|Is|On|To|In|As|An|By|At|It|If|Are|For|From|With|And)(?= [a-z(\d])',lambda m:m[0].lower(),t);t=re.sub(r'(?<=\w)([–—]) (?=[A-Z]{2})',r'\1',t);t=re.sub(r' - ',' – ',t)
    t=re.sub(r'\s+([,;.])(?=\s|$)',r'\1',t);t=re.sub(r'\(\s+','(',t);t=re.sub(r'\s+\)',')',t);t=re.sub(r'\s{2,}',' ',t)
    t=re.sub(r'\b[A-Za-z][a-z]+[A-Z][a-z]{2,}\b',midcap,t)
    t=re.sub(r'(?<=[a-z] )(IS|OF|THE|TO|AND|FOR|WITH)(?= [a-z])',lambda m:m[0].lower(),t);t=re.sub(r'\b(the|to|of|and|is|it|in|for|with|are|by) \1\b(?![-–.])',lambda m:m[1],t,flags=re.I)
    t=re.sub(r'(?<=[a-z)]), (?=(The|This|These|It|There|However,?|According to) [a-z])','. ',t)          # a full stop read as a comma
    for a,b in FIXP:t=a.sub(b,t)
    return t.strip()
def tid(p,b,k):
    s=re.sub(r'[^0-9A-Za-z]','',b['num']).lower();return f'p{p:04d}_t{s}' if s else f'p{p:04d}_x{k}'
def page_md(n,img=None,hand=True):
    """-> list of (kind,text). kinds: h2 h3 p li tbl fig"""
    p=printed(n);hf=f'tools/hand/p{p:04d}.md'
    if hand and os.path.exists(hf):
        out=[];AU=None
        for q in re.split(r'\n\s*\n',open(hf,encoding='utf8').read().strip()):
            k='h2' if q.startswith('## ') else 'h3' if q.startswith('### ') else 'raw' if q[:1] in '|!<' or q.startswith('**') else 'li' if re.match(r'(- |\d{1,2}[.)] )',q) else 'p'
            m=re.fullmatch(r'\{\{(\w+)(?: (.*))?\}\}',q)
            if m and m[1]=='area':        # {{area p0999_t1}} = the typed table / box / figure with its picture, as the program finds it on this page
                if AU is None:AU=[t for k_,t in page_md(n,img or (lambda n_,b_,name,kind:'x/'+name+'.jpg'),False) if k_=='raw']
                h=[t for t in AU if '/'+m[2].strip()+'.jpg' in t]
                if not h:print('hand page',p,': no area',m[2],'| there are',re.findall(r'/(p\d{4}_\w+)\.jpg',' '.join(AU)))
                out+=[('raw',t) for t in h[:1]]
            elif m:out.append(('raw',special(m,n,p,img)))
            else:out.append((k,re.sub(r'^#+ ','',q) if k in('h2','h3') else q))
        return out
    B,A=layout.blocks(n);out=[];k=0;fk=0;mot=[];starts={pdf(c[2]):c for c in C['chapters']}
    for b in B:
        if n in starts and b['kind'] in('box','table?') and b['box'][1]<.33*A['h'] and not b['num']:
            mot+=[(x[0],t) for t,x in b['lines'] if x[1]>b['inner'][3]-60 and len(t)>12]
            if mot and not any(q['kind']=='box' and q is not b and q['box'][1]<.33*A['h'] and not q['num'] for q in B[B.index(b)+1:]):out.insert(0,('p','*Motto under the chapter title:* '+tidy(' '.join(t for _,t in sorted(mot)))))
            continue
        if b['kind'] in('table','table?','box'):
            k+=not b['num'];i=tid(p,b,k);x=b['box'];pic=''
            if img:pic=img(n,[x[0]-6,x[1]-6,x[2]+6,x[3]+8],i,'table' if b['kind']!='box' else 'box')
            f=f'tables_src/{i}.md';cap=tidy(b['cap']);nm=f"Table {b['num']}" if b['num'] else 'Table' if b['kind']!='box' else 'Box'
            alt='formula' if re.match(r'f\d',b['num']) else nm.lower()
            if os.path.exists(f):
                src=open(f,encoding='utf8').read().strip();m=re.match(r'#\s*(.*)\n',src)
                head=m[1] if m else f'{nm} (p. {p}): {cap}';md=src[m.end():].strip() if m else src
            else:
                head=f'{nm} (p. {p}): {cap}';md='*(added: this table was not typed cell by cell yet. The words below are in rough order: read the picture.)*\n\n'+' / '.join(tidy(t) for t,_ in b['lines'])
            out.append(('raw',f"**{head}**\n\n![picture of {alt} on p. {p}]({pic})\n\n{md}"))
        elif b['kind']=='fig':
            fk+=1;pic=img(n,b['box'],f'p{p:04d}_fig{b["num"] or "x"+str(fk)}','fig') if img else ''
            s=f"![picture of figure {b['num']} on p. {p}]({pic})\n\n**Fig. {b['num']} (p. {p}): {tidy(b['cap'])}**";lab=[tidy(t) for t,_ in b['lines'] if re.search(r'\w\w',t)]
            tf=f'tables_src/p{p:04d}_fig{b["num"] or "x"+str(fk)}.md'
            if os.path.exists(tf):
                src=open(tf,encoding='utf8').read().strip();m=re.match(r'#\s*(.*)\n',src)
                if m and re.match(r'FIG',m[1],re.I):s=f"![picture of figure {b['num']} on p. {p}]({pic})\n\n**{m[1]}**"
                s+='\n\nWhat the figure says:\n\n'+re.sub(r'^#.*\n','',src).strip()
            elif lab:s+='\n\nLabels in the figure: '+'; '.join(lab)+'.'
            out.append(('raw',s))
        else:
            t=tidy(b['text'])
            nq=re.sub(r'[^a-z0-9]','',t.lower())
            if nq.startswith('source') and len(nq)<60 and any(k_=='raw' and nq in re.sub(r'[^a-z0-9]','',q_.lower()[-400:]) for k_,q_ in out[-3:]):continue       # already typed under its table
            if re.search(r'\w',t):out.append((b['kind'],t))
    out=heads(p,out)
    for i in range(len(out)-1):
        if out[i][0]=='p' and out[i+1][0] in('h2','h3') and re.search(r'[a-z)]{2},$',out[i][1]):out[i]=('p',out[i][1][:-1]+'.')
    return out
HEADS=json.load(open('tools/heads.json',encoding='utf8')) if os.path.exists('tools/heads.json') else {}
def heads(p,out):
    """headings put right by eye (tools/heads.json): {page: [[heading as read, right heading ("" = drop, ">" = belongs to the text before it), text to cut from the end of the item before, ... from the start of the item after]]}"""
    for q in HEADS.get(str(p),[]):
        old,new,cp,cn=(q+['',''])[:4];j=next((j for j,(k,t) in enumerate(out) if k in('h2','h3','h4') and t.startswith(old)),None)
        if j is None:print('heads.json: p.',p,'no heading',old);continue
        if new=='>' and j and out[j-1][0] in('p','li'):out[j-1]=(out[j-1][0],out[j-1][1]+' '+out[j][1]);out.pop(j)
        elif new=='>':out[j]=('p',out[j][1])
        elif not new:out.pop(j)
        else:
            out[j]=(out[j][0],new)
            if cn and j+1<len(out) and out[j+1][1].startswith(cn):
                r=out[j+1][1][len(cn):].strip();out[j+1]=(out[j+1][0],r)
                if not r:out.pop(j+1)
            if cp and j and out[j-1][1].endswith(cp):
                r=out[j-1][1][:-len(cp)].strip();out[j-1]=(out[j-1][0],r)
                if not r:out.pop(j-1)
    return out
def special(m,n,p,img):
    a=(m[2] or '').split('|')      # {{fig num|x0,y0,x1,y1|caption}}  {{pic x0,y0,x1,y1}}
    box=[int(v) for v in a[1].split(',')];i=f'p{p:04d}_{m[1]}{a[0].strip() or "x"}';pic=img(n,box,i,m[1]) if img else ''
    return f"![picture of {m[1]} {a[0].strip()} on p. {p}]({pic})\n\n**{a[2]}**"
END=re.compile(r'[.:;?!]["”\')]?\s*(\(\d+[A-Za-z]?(?:,\s*\d+[A-Za-z]?)*\)\.?)?$')
def chapter(first,last,img=None):
    out=[]
    for p in range(first,last+1):
        n=pdf(p);mk=f'[p. {p}]'
        if n is None:       # this printed page is not in the PDF
            out.append(('mark',mk));out.append(('raw',f'> **(added: printed page {p} is missing in the PDF. It was never photographed, so its text is not here. The sentence before may stop in the middle and the next page may start in the middle.)**'));continue
        items=page_md(n,img(p) if img else None)
        if items and items[0][0]=='p' and out and p-1 not in MISSING:
            j=len(out)-1
            while j>=0 and out[j][0]=='raw':j-=1       # a table at the page foot stands inside the sentence
            if j>=0 and out[j][0] in('p','li') and not END.search(out[j][1]) and (items[0][1][:1].islower() or not re.match(r'[A-Z]',items[0][1]) or not END.search(out[j][1])):
                a=out[j][1];b=items[0][1]
                if a.endswith('-') and b[:1].islower():
                    w1=re.search(r'([A-Za-z]+)-$',a);w2=re.match(r'[a-z]+',b)
                    if w1 and w2:
                        w=soft(w1[1]+'\u00ad'+w2[0]);a=a[:w1.start()]+w;b=b[w2.end():].lstrip() if b[w2.end():w2.end()+1]!=',' else b[w2.end():]
                out[j]=(out[j][0],f'{a} {mk} {b}'.replace('] ,','],'));out.append(('mark0',mk));out+=items[1:];continue
        out.append(('mark',mk));out+=items
    return out
def md(it):
    k,t=it
    return {'h2':'## ','h3':'### ','h4':'#### '}.get(k,'')+t if k!='li' else ('- '+re.sub(r'^[-–—•·*]\s*','',t) if re.match(r'^[-–—•·*]\s',t) else t)
def extra(noimg):
    """front matter, printed abbreviations, printed index: hand-typed pages; and the page pictures"""
    for d,title,fs in (('00-front-matter','Front matter: cover, preface, contents, competency table (PDF pages 1-12, no printed page numbers)',sorted(glob.glob('tools/hand/f*.md'))),
        ('26-abbreviations','Abbreviations printed in the book (p. 1049-1050)',['tools/hand/p1049.md','tools/hand/p1050.md']),
        ('27-book-index',"The book's own subject index (p. 1051-1060)",[f'tools/hand/p{p}.md' for p in range(C['index'],C['last']+1)])):
        os.makedirs(f'book/{d}',exist_ok=True);L=[f'# {title}','','| File | Page |','|---|---|']
        for f in fs:
            b=os.path.basename(f);mk=f'[p. {int(b[1:5])}]' if b[0]=='p' else f'[PDF page {int(b[1:5])}]'
            if not os.path.exists(f):print('MISSING hand page',f);continue
            t=open(f,encoding='utf8').read().strip();open(f'book/{d}/{b}','w',encoding='utf8',newline='\n').write(f'<!-- {BOOK}. {title}. Typed from the page photo. -->\n\n'+(t if t.startswith(mk) else mk+'\n\n'+t)+'\n');L.append(f'| {b} | {mk[1:-1]} |')
        open(f'book/{d}/index.md','w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n')
    if not noimg:
        os.makedirs('pages',exist_ok=True)
        for n in range(1,1074):
            p=printed(n);o=f'pages/p{p:04d}.jpg' if p else f'pages/pdf{n:04d}.jpg'
            if os.path.exists(o):continue
            im=cv2.imread(f'raw/str/{n:04d}.jpg');cv2.imwrite(o,im,[cv2.IMWRITE_JPEG_QUALITY,72])
def build(sel,noimg=False):
    os.makedirs('raw/old',exist_ok=True);files=[];CH=C['chapters']
    if not sel and os.path.exists('book'):
        for d in ('book','images'):
            if d=='images' and noimg:continue
            if os.path.exists(d):
                if os.path.exists(f'raw/old/{d}'):shutil.rmtree(f'raw/old/{d}')
                shutil.move(d,f'raw/old/{d}')
    cache={}
    for i,(c,title,first) in enumerate(CH):
        if sel and c not in sel:continue
        last=(CH[i+1][2] if i+1<len(CH) else C['abbrev'])-1;d=f'{c:02d}-{slug(title,40)}';os.makedirs(f'book/{d}',exist_ok=True)
        def mk(p):
            def img(n,box,name,kind):
                rel=f'images/{d}/{name}.jpg'
                if not noimg:
                    im=cache.get(n)
                    if im is None:cache.clear();im=cache[n]=cv2.imread(f'raw/str/{n:04d}.jpg')
                    h,w=im.shape[:2];x0,y0,x1,y1=[int(v) for v in box];c_=im[max(0,y0):min(h,y1),max(0,x0):min(w,x1)];os.makedirs(f'images/{d}',exist_ok=True)
                    if c_.size:cv2.imwrite(rel,c_,[cv2.IMWRITE_JPEG_QUALITY,88])
                return '../../'+rel
            return img
        it=chapter(first,last,mk);tp=C['topics'].get(str(c),[]);parts=[[title,[]]];size=0;cur=f'{first}';ti=0
        norm=lambda s:re.sub(r'[^a-z]','',s.lower())
        for k,t in it:
            m=re.findall(r'\[p\. (\d+)\]',t)
            new=None
            if k in('h2','h3') and len(t)<90:
                for j in range(ti,len(tp)):
                    if abs(int(cur)-tp[j][1])<=1:
                        a,b=norm(tp[j][0]),norm(t)
                        if b.startswith(a[:9]) or a in b or b in a and len(b)>4:new=tp[j][0];ti=j+1;break
                if not new and k=='h2' and size>(16000 if not tp else 24000):new=t
            if new and size>1500:
                parts.append([new,[]]);size=0
                if k!='mark':parts[-1][1].append(('mark',f'[p. {cur}]'))
            elif new and parts[-1][0]==title and size<=1500:parts[-1][0]=new if tp else title
            if k!='mark0':parts[-1][1].append((k,t));size+=len(t)
            if m:cur=m[-1]
        for k,(nm,its) in enumerate(parts,1):
            # a marker directly followed by another marker is an empty page start: keep the last
            fn=f'ch{c:02d}_{k:02d}_{slug(nm.title() if nm.isupper() else nm)}.md';pg=[int(x) for _,t in its for x in re.findall(r'\[p\. (\d+)\]',t)]
            hd=f"<!-- {BOOK}. Chapter {c}: {title}. Part {k} of {len(parts)}. Read from page photos by program and checked against them (see CLAUDE_INSTRUCTIONS.md). -->\n\n"+(f'# Chapter {c}: {title}\n\n' if k==1 else '')
            open(f'book/{d}/{fn}','w',encoding='utf8',newline='\n').write(hd+'\n\n'.join(md(x) for x in its)+'\n')
            files.append(dict(ch=c,title=title,dir=d,file=fn,name=nm,p0=min(pg) if pg else first,p1=max(pg) if pg else first,heads=[t for q,t in its if q=='h2'][:10],chars=sum(len(t) for _,t in its)))
        print('chapter',c,len(parts),'files',flush=True)
    if not sel or 1 in sel:extra(noimg)
    if sel:os.makedirs('raw/parts',exist_ok=True);[json.dump([f for f in files if f['ch']==c],open(f'raw/parts/{c:02d}.json','w',encoding='utf8'),ensure_ascii=False) for c in sel]
    if not sel:json.dump(files,open('tools/book_files.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--noimg']
    if a==['join']:json.dump([f for c in C['chapters'] for f in json.load(open(f'raw/parts/{c[0]:02d}.json',encoding='utf8'))],open('tools/book_files.json','w',encoding='utf8'),ensure_ascii=False,indent=0);sys.exit()
    build([int(x) for x in a],'--noimg' in sys.argv)
