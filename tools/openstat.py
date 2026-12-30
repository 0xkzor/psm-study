"""How many open words are left outside tables, figures and reference lists: python tools/openstat.py A B -> raw/t/items_A.json"""
import sys,json,collections
A,B=int(sys.argv[1]),int(sys.argv[2]);out=sys.argv[3];sys.argv=['x','none'];src=open('tools/eyesheet.py',encoding='utf8').read().split("if sys.argv[1]=='make'")[0];exec(src)
I=[(n,o) for n,o,im in items(A,B)];json.dump(I,open(out,'w',encoding='utf8'),ensure_ascii=False);print(A,B,len(I),collections.Counter('gap' if o[7]=='gap' else o[7][0] for n,o in I))
