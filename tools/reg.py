"""Hand-made areas: python tools/reg.py < lines .  "131 fig x1 10 70 540 420 | title"  adds an area (kind: table box fig; num or - ; px of raw/str) ; "131 drop 300 200" removes the found area at that place"""
import sys,json,os
R=json.load(open('tools/regions.json',encoding='utf8')) if os.path.exists('tools/regions.json') else {};k=0
for l in sys.stdin.buffer.read().decode('utf8').splitlines():
    if not l.strip():continue
    a,_,t=l.partition('|');a=a.split();r=R.setdefault(a[0],{"drop":[],"add":[]})
    if a[1]=='drop':
        X,Y=int(a[2]),int(a[3]);r['add']=[q for q in r['add'] if not(q['box'][0]<=X<=q['box'][2] and q['box'][1]<=Y<=q['box'][3])]        # also takes away an older hand-made area at that place
        r['drop'].append([X,Y])
    else:
        d={"kind":a[1],"num":'' if a[2]=='-' else a[2],"box":[int(v) for v in a[3:7]]}
        if t.strip():d['title']=t.strip()
        r['add']=[q for q in r['add'] if not(q['kind']==d['kind'] and q['num']==d['num'] and (d['num'] or q['box']==d['box']))]+[d]
    k+=1
json.dump(R,open('tools/regions.json','w',encoding='utf8'),ensure_ascii=False,indent=0);print(k,'lines saved')
