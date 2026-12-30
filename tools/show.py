"""Built text of one printed page: python tools/show.py P [P2 ...]  (reads book/). With -l: only live from raw/final (build.page_md)"""
import re,glob,sys
sys.path.insert(0,'tools')
live='-l' in sys.argv
for p in [int(x) for x in sys.argv[1:] if x!='-l']:
    print('=====',p)
    if live:
        import build
        from pagemap import pdf
        print('\n'.join(build.md(i)[:4000] for i in build.page_md(pdf(p))));continue
    for f in sorted(glob.glob('book/*/*.md')):
        t=open(f,encoding='utf8').read();m=re.search(rf'\[p\. {p}\](.*?)(?=\[p\. {p+1}\]|\Z)',t,re.S)
        if m:print(f[-40:],m[1])
