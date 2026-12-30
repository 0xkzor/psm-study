"""which pages should be typed by hand next (worst first) -> raw/t/type_pages.txt     python tools/typelist.py
after a full build: python tools/badwords.py; python tools/broken.py; python tools/typelist.py"""
import re,os,sys
sys.path.insert(0,'tools')
hand={int(f[1:5]) for f in os.listdir('tools/hand') if f.startswith('p')};REF={810,576,618,716,162}
B={};PDF={}
for l in open('raw/t/badpages.txt',encoding='utf8'):
    m=re.match(r'(\d+) pdf (\d+) bad (\d+) of (\d+) :(.*)',l)
    if m:B[int(m[1])]=(int(m[3]),m[5].strip());PDF[int(m[1])]=int(m[2])
K={}
for l in open('raw/t/brokenpages.txt',encoding='utf8'):
    m=re.match(r'(\d+) n (\d+) :(.*)',l)
    if m:K[int(m[1])]=(int(m[2]),m[3].strip())
R=[]
for p in set(B)|set(K):
    if p in hand or PDF.get(p) in REF:continue
    b=B.get(p,(0,''));k=K.get(p,(0,''));s=b[0]+3*k[0]
    if s>=9:R.append((s,p,b,k))
R.sort(reverse=True)
with open('raw/t/type_pages.txt','w',encoding='utf8') as f:
    for s,p,b,k in R:f.write(f"{p} | score {s} | {b[0]} strange words: {b[1][:160]} | {k[0]} cut sentences: {k[1][:160]}\n")
print(len(R),'pages');print(' '.join(str(r[1]) for r in R))
