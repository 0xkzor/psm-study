"""index.md, book/<folder>/index.md, chapters.csv, manifest.json, abbreviations.md from tools/book_files.json"""
import json,re,csv,collections,sys,glob
sys.path.insert(0,'tools');from pagemap import printed,pdf,DUP,MISSING
C=json.load(open('tools/chapters.json',encoding='utf8'));F=json.load(open('tools/book_files.json',encoding='utf8'));CH=C['chapters']
D={}
for f in F:D.setdefault(f['ch'],f['dir'])
last={c[0]:(CH[i+1][2] if i+1<len(CH) else C['abbrev'])-1 for i,c in enumerate(CH)}
with open('chapters.csv','w',encoding='utf8',newline='') as f:
    w=csv.writer(f);w.writerow(['chapter','title','folder','pdf_first','pdf_last','printed_first','printed_last','files'])
    for c,t,a in CH:w.writerow([c,t,f'book/{D[c]}/',pdf(a),pdf(last[c]),a,last[c],sum(x['ch']==c for x in F)])
L=['# index.md: what is in this repo','',"Source: *Park's Textbook of Preventive and Social Medicine* by K. Park, 28th edition, 2025 (Banarsidas Bhanot), one phone-scanned PDF of 1,073 pages.","Private study copy. Page numbers are PRINTED page numbers, as in the `[p. N]` markers in every file. The pictures of the real pages are in `pages/` (`pages/p0146.jpg` = printed page 146).",'','How to find something:','1. Find the chapter below, then open `book/<folder>/index.md` for its files and headings.',"2. Search the files for the word AND other names of it (`abbreviations.md`, and the book's own index in `book/27-book-index/`).",'3. Tables are inside the chapter files, with a picture of each table in `images/`. Before using a dose, number or criterion, open the page picture in `pages/` and read it there.','','## Chapters','','| Chapter | Title | Folder | Printed pages |','|---|---|---|---|','| – | Front matter: preface, contents, competency table | book/00-front-matter/ | (PDF pages 1–12, no printed numbers) |']
for c,t,a in CH:L.append(f'| {c} | {t} | book/{D[c]}/ | {a}–{last[c]} |')
L+=[f"| – | Abbreviations (printed in the book) | book/26-abbreviations/ | 1049–1050 |",f"| – | The book's own subject index | book/27-book-index/ | {C['index']}–{C['last']} |",'','## Topics of the long chapters (from the contents page)','','| Chapter | Topic | Printed page |','|---|---|---|']
for c,t,a in CH:
    for q in C['topics'].get(str(c),[]):L.append(f'| {c} | {q[0]} | {q[1]} |')
open('index.md','w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n')
by=collections.OrderedDict()
for f in F:by.setdefault(f['dir'],[]).append(f)
for d,fs in by.items():
    c=fs[0]['ch'];L=[f"# Chapter {c}: {fs[0]['title']}",'','Pages are PRINTED page numbers (`[p. N]`).','','| File | Main headings in the file | Printed pages |','|---|---|---|']
    for f in fs:L.append(f"| {f['file']} | {'; '.join(h.replace('|','/') for h in f['heads']) or f['name']} | {f['p0']}–{f['p1']} |")
    open(f'book/{d}/index.md','w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n')
M={'source':{'file':'parthiv study book 3 PSM.pdf','pdf_pages':1073,'note':'phone scan; one JPEG per page; printed page 624 was never photographed'},'pages':{}}
for n in range(1,1074):
    p=printed(n);M['pages'][str(n)]={'pdf_page':n,'printed':p,'picture':f'pages/p{p:04d}.jpg' if p else f'pages/pdf{n:04d}.jpg'}
    if n in DUP:M['pages'][str(n)]['note']='second photo of printed page %d, not used'%{692:680,1013:998}[n]
for f in F:
    for p in [q for q in range(f['p0'],f['p1']+1) if q not in MISSING]:M['pages'][str(pdf(p))].setdefault('files',[]).append(f"book/{f['dir']}/{f['file']}")
json.dump(M,open('manifest.json','w',encoding='utf8'),indent=0,ensure_ascii=False)
txt='\n'.join(open(f,encoding='utf8').read() for f in glob.glob('book/*/ch*.md'))
pat=re.compile(r"((?:[A-Za-z][A-Za-z\-]+)(?: (?:[A-Za-z\-]+)){0,7}) \(([A-Z][A-Za-z\-]{1,8}s?)\)");cnt=collections.Counter()
for m in pat.finditer(txt):
    ab=m[2];U=re.sub('[^A-Z]','',ab);ws=m[1].split()
    if len(U)<2:continue
    for k in range(len(U),min(len(ws),len(U)+3)+1):
        c=ws[-k:];ini=''.join(x[0].upper() for x in c);small={'of','and','the','for','in','on','to','with'};i2=''.join(x[0].upper() for x in c if x.lower() not in small)
        if c[0].lower() not in small and (ini==U or i2==U):cnt[(ab,' '.join(c))]+=1;break
best={}
for (ab,lf),c in cnt.items():
    if ab not in best or c>best[ab][1]:best[ab]=(lf,c)
L=['# abbreviations.md','','Collected by program from the text ("long form (ABBR)"). Use them as extra search words. Not part of the book: check the book text before quoting. The list the book itself prints is in `book/26-abbreviations/`.','','| Abbreviation | Long form as written in the book |','|---|---|']+[f'| {a} | {b[0]} |' for a,b in sorted(best.items())]
open('abbreviations.md','w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n');print(len(best),'abbreviations',len(F),'files')
