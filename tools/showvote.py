# python tools/showvote.py PAGE [y0 y1] : voted lines; words with conf 1 in {braces with the other versions}
import json,sys
P=json.load(open(f'raw/voted/{int(sys.argv[1]):04d}.json',encoding='utf8'));y0=float(sys.argv[2]) if len(sys.argv)>2 else 0;y1=float(sys.argv[3]) if len(sys.argv)>3 else 1
for l in P['lines']:
    if not y0<=l[0][2]/P['h']<=y1:continue
    s=' '.join(x[0] if x[5]>1 else '{'+x[0]+'|'+'|'.join(o[0]+':'+','.join(o[1]) for o in x[6])+'}' for x in l)
    print(f"{l[0][1]:4d},{l[0][2]:4d} {'+' if isinstance(l[0][-1],str) else ' '} {s}")
