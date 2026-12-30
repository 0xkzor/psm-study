"""Printed lines just above (and below) every table area that has no printed title: python tools/above.py A B   -> check captions I worded myself"""
import json,sys,os
sys.path.insert(0,'tools');from pagemap import printed
import build
def txt(l):return ' '.join(w[0] for w in l)
def main(a,b):
    for n in range(a,b+1):
        f=f'raw/tlist/{n:04d}.json'
        if not os.path.exists(f):continue
        d=json.load(open(f'raw/voted/{n:04d}.json',encoding='utf8'));k=0
        for x in json.load(open(f,encoding='utf8')):
            if x['kind']=='fig':continue
            k+=not x['num']
            if x['num']:continue
            i=build.tid(printed(n),x,k);b0=x['box'];cap=''
            p=f'tables_src/{i}.md'
            if os.path.exists(p):cap=open(p,encoding='utf8').readline().strip()
            up=[];dn=[]
            for l in d['lines']:
                if not l:continue
                q=[min(w[1] for w in l),min(w[2] for w in l),max(w[1]+w[3] for w in l),max(w[2]+w[4] for w in l)];cx=(q[0]+q[2])/2;cy=(q[1]+q[3])/2
                if not b0[0]-20<cx<b0[2]+20:continue
                if b0[1]-75<cy<b0[1]+30:up.append((cy,txt(l)))
                if b0[3]-20<cy<b0[3]+40:dn.append((cy,txt(l)))
            print(f'{i} [{cap}]\n   ^ '+' / '.join(t for _,t in sorted(up)[-4:])+'\n   v '+' / '.join(t for _,t in sorted(dn)[:2]))
main(int(sys.argv[1]),int(sys.argv[2]))
