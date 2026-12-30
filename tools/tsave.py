"""Save typed tables: python tools/tsave.py < text .  Text = blocks that start with "@@ id" ; then "# caption" (optional), the table, notes."""
import sys,re,os
os.makedirs('tables_src',exist_ok=True);t=sys.stdin.buffer.read().decode('utf8');k=0
for b in re.split(r'(?m)^@@ ',t)[1:]:
    i,_,body=b.partition('\n');i=i.strip();body=body.strip()
    rows=[l for l in body.split('\n') if l.startswith('|')];n=[len(re.findall(r'(?<!\\)\|',l)) for l in rows]
    if rows and len(set(n))>1:print('!! uneven rows in',i,[(j+1,x) for j,x in enumerate(n) if x!=n[0]])
    if not re.fullmatch(r'p\d{4}_(?:[tx][0-9a-z]+|fig[0-9a-z]+)',i):print('!! odd id',i)
    open(f'tables_src/{i}.md','w',encoding='utf8',newline='\n').write(body+'\n');k+=1
print(k,'saved')
