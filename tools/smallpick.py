"""Which of the little "a" found in the pictures are real: the sentence must want it.  python tools/smallpick.py A B [show]"""
import json,sys,os,math
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
import autook as A
def want(a,b,like,r):
    U,B,N,_,_=A.big();w=lambda t:A.core(t)
    x,y=w(a),w(b)
    if y is None or y[:1] in 'aeio' and y not in('one','once') and not y.startswith('eu'):return -9
    if a.rstrip()[-1:] in '.;:,?)' or x is None:x=None
    ay=B.get(('a',y),0);xa=B.get((x,'a'),0) if x else 5;xy=B.get((x,y),0) if x else 0
    return round(math.log((ay+.05)*(xa+.05)/(U.get('a',1)+1)/(xy+.15)),2)+2.5*(like-.4*r)
if __name__=='__main__':
    n=0;E=[]
    for p in range(int(sys.argv[1]),int(sys.argv[2])+1):
        f=f'raw/small/{p:04d}.json'
        if not os.path.exists(f):continue
        for q in json.load(open(f,encoding='utf8')):
            if q[4]=='a':E.append((round(want(q[7],q[8],q[5],q[6]),1),p,q[7],q[8],q[5],q[6],q[:4]))
    E.sort(reverse=True);print(len(E));json.dump(E,open('raw/t/smallpick.json','w',encoding='utf8'))
    for e in E[:int(sys.argv[3])]:print(e[:6])
