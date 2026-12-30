"""Every printed "TABLE n" / "FIG. n" line of the readers against the areas found (raw/tlist). python tools/capcheck.py
MISSING = printed caption on a page where no area has this number."""
import json,glob,re,os,sys;sys.path.insert(0,'tools');from pagemap import printed;import layout
T={}
for n in range(13,1063):
    p=printed(n);f=f'raw/voted/{n:04d}.json'
    if p is None or not os.path.exists(f):continue
    cap=[]
    for r in('voted','r1','r5','hid'):
        g=f'raw/{r}/{n:04d}.json'
        if not os.path.exists(g):continue
        P=json.load(open(g,encoding='utf8'))
        if 'lines' in P:L=P['lines']
        else:
            D={}
            for w in P.get('words',[]):D.setdefault((w[5],w[6]),[]).append(w)
            L=list(D.values())
        for l in L:
            try:t=' '.join(w[0] for w in l if isinstance(w,list) and isinstance(w[0],str)) if not isinstance(l,dict) else l.get('t','')
            except Exception:continue
            m=re.match(r'^\W*(T\s?A\s?B\s?L\s?E|F\s?[I1l]\s?G\s?S?)\s*[.,:-]?\s*(\d{1,2})\s*(\(?[A-Da-d]\)?)?\W*$',t.strip())
            if m:cap.append((r,'T' if m[1][0]=='T' else 'F',m[2]))
    k={(a,b) for _,a,b in cap};x=json.load(open(f'raw/tlist/{n:04d}.json',encoding='utf8')) if os.path.exists(f'raw/tlist/{n:04d}.json') else []
    h={('F' if q['kind']=='fig' else 'T',re.match(r'\d*',q['num'])[0]) for q in x}
    for c in sorted(k-h):print(n,'p.',p,'MISSING',*c,'read by',[a for a,b,d in cap if (b,d)==c],'| areas:',sorted(h))
