"""every 'Fig. N' / 'Table N' named in the text: is there a figure / table with that number on a page near by?  python tools/refcheck.py [pages around, default 4]"""
import json,re,glob,os,sys
sys.path.insert(0,'tools');W=int(sys.argv[1]) if len(sys.argv)>1 else 4
have={'fig':{},'table':{}};txt={}
for f in glob.glob('raw/tlist/*.json'):
    n=int(f[-9:-5])
    for x in json.load(open(f,encoding='utf8')):
        if x['kind'] in have and x['num']:have[x['kind']].setdefault(str(x['num']).lower(),set()).add(n)
for f in glob.glob('tables_src/*.md')+glob.glob('tools/hand/*.md'):
    t=open(f,encoding='utf8').read();m=re.search(r'p(\d{4})',os.path.basename(f))
    if not m:continue
    p=int(m[1]);n=p+12 if p<=623 else (p+11 if p<=680 else(p+12 if p<=1000 else p+13))
    for k,num in re.findall(r'(FIG|TABLE)S?\.? ?(\d+[A-Za-z]?)',t if 'hand' in f else t[:160],re.I):have[k.lower()].setdefault(num.lower(),set()).add(n)
for f in sorted(glob.glob('raw/final/*.json')):
    n=int(f[-9:-5]);t=' '.join(x[0] for l in json.load(open(f,encoding='utf8'))['lines'] for x in l if isinstance(x,list) and x[0])
    for m in re.finditer(r'\b(Fig(?:ure)?|Table)s?\.? ?(\d+[A-Za-z]?)\b((?:\s?(?:,|and|&|to|-|–)\s?\d+)*)',t):
        k='fig' if m[1][0]=='F' else 'table';nums=[m[2]]
        for q in nums:
            if not any(abs(a-n)<=W for a in have[k].get(q.lower(),())):print(n,n-12,m[1],q,'|',t[max(0,m.start()-60):m.end()+40])
