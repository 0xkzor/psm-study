"""How badly was each page read?  python tools/bad.py -> raw/t/bad.json, and the worst pages (outside tables / figures; typed pages left out)"""
import json,glob,os,re,sys,collections
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib');import autook;from pagemap import printed
S=autook.big()[4];U=autook.big()[0];T={}
for n in range(13,1061):
    p=printed(n);f=f'raw/final/{n:04d}.json'
    if not isinstance(p,int) or not os.path.exists(f) or os.path.exists(f'tools/hand/p{p:04d}.md'):continue
    X=[r['box'] for r in json.load(open(f'raw/tlist/{n:04d}.json',encoding='utf8'))] if os.path.exists(f'raw/tlist/{n:04d}.json') else []
    ins=lambda x,y:any(b[0]-5<x<b[2]+5 and b[1]-5<y<b[3]+5 for b in X);w=u=0
    for l in json.load(open(f,encoding='utf8'))['lines']:
        for x in l:
            if not isinstance(x,list) or not x[0] or ins(x[1]+x[3]/2,x[2]+x[4]/2):continue
            w+=1;c=re.sub(r"^[^A-Za-z]+|[^A-Za-z]+$",'',x[0]).lower()
            if c and len(c)>1 and not all(q in S or U.get(q,0)>=3 for q in re.split(r"[-/–—'’]",c) if q):u+=1
            elif len(x[0])==1 and x[0] not in 'aA0123456789–—-+=&:%AIx':u+=1
    o=sum(not ins((q[1]+q[3])/2,(q[2]+q[4])/2) for q in json.load(open(f'raw/open/{n:04d}.json',encoding='utf8'))) if os.path.exists(f'raw/open/{n:04d}.json') else 0
    e=[q for q in json.load(open(f'raw/ends/{n:04d}.json',encoding='utf8')) if not q['open']] if os.path.exists(f'raw/ends/{n:04d}.json') else []
    T[n]=dict(p=p,words=w,unknown=u,open=o,ends=len(e))
json.dump(T,open('raw/t/bad.json','w'))
q=sorted(T.items(),key=lambda t:-(t[1]['open']+t[1]['ends']))
print('open outside tables',sum(t['open'] for t in T.values()),'unknown',sum(t['unknown'] for t in T.values()))
print([(k,sum(t['open']+t['ends']>=k for t in T.values()),sum(t['open']+t['ends'] for t in T.values() if t['open']+t['ends']<k)) for k in (10,15,20,25,30,40,50,60,80)])
print([(n,t['open'],t['ends'],t['unknown'],t['words']) for n,t in q[:110]])
