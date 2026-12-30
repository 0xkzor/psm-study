"""List of every table / box / figure found. python tools/tlist.py A B [--sheet OUT PREFIX COLS] -> raw/tlist/NNNN.json and a printed list"""
import json,sys,os
sys.path.insert(0,'tools');import layout;from pagemap import printed
a,b=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('raw/tlist',exist_ok=True)
for n in range(a,b+1):
    if not os.path.exists(f'raw/feat/{n:04d}.json') or not os.path.exists(f'raw/voted/{n:04d}.json') or printed(n) is None:continue
    try:B,A=layout.blocks(n)
    except Exception as e:print(n,'ERR',repr(e));continue
    o=[dict(kind=x['kind'],num=x['num'],cap=x['cap'],box=x['box'],inner=x['inner'],nl=len(x['lines'])) for x in B if x['kind'] in('table','table?','box','fig')]
    json.dump(o,open(f'raw/tlist/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False)
    for x in o:print(n,x['kind'],x['num'],'|',x['cap'][:70],'|',x['box'],x['nl'])
