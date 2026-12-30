"""Typed index pages: python tools/idxsave.py < text. "@@ 1052", then one entry per line; a leading space = sub-entry; "#C" = letter heading. Then every word and number is compared with the readers of that page."""
import sys,re,json,os
sys.path.insert(0,'tools');from pagemap import pdf
t=sys.stdin.buffer.read().decode('utf8')
def readers(n):
    S=set();N=set()
    for r in('hid','r1','r5','r3'):
        f=f'raw/{r}/{n:04d}.json'
        if not os.path.exists(f):continue
        j=json.load(open(f,encoding='utf8'));w=[x[0] for x in j['words']] if 'words' in j else [x[0] for l in j['lines'] for x in l]
        for x in w:
            S.update(q.lower() for q in re.findall('[A-Za-z]{2,}',x));N.update(re.findall(r'\d+',x))
    return S,N
for b in re.split(r'(?m)^@@ ',t)[1:]:
    p,_,body=b.partition('\n');p=int(p);md=['## INDEX\n'] if p==1051 else [];k=0
    for l in body.rstrip('\n').split('\n'):
        if not l.strip():continue
        if l[0]=='#':md.append(f'\n### {l[1:].strip()}\n');continue
        k+=1;md.append(('  - ' if l[0]==' ' else '- ')+l.strip())
    open(f'tools/hand/p{p:04d}.md','w',encoding='utf8',newline='\n').write('\n'.join(md).strip()+'\n')
    S,N=readers(pdf(p));bad=[]
    for l in body.split('\n'):
        if l[:1]=='#':continue
        q=[x for x in re.findall('[A-Za-z]{2,}',l) if x.lower() not in S]+[x for x in re.findall(r'\d+',l) if x not in N]
        if q:bad.append((l.strip(),q))
    print(p,k,'entries; not seen by any reader:',bad)
