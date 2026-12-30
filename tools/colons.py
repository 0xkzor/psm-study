"""Colons lost after a small title in the running text ("(2) NUTRITION : Nutrition ..."): places where the sentence wants one -> picture sheets for the eye.
python tools/colons.py make -> raw/t/colK.jpg ; python tools/colons.py save "0 3 5-9 ..." (numbers that DO have a colon) -> tools/small.json"""
import json,re,cv2,sys,os,numpy as np
sys.path.insert(0,'tools')
W=120 
def find():
    S=json.load(open('tools/small.json',encoding='utf8'));H=[]
    for n in range(13,1049):
        f=f'raw/final/{n:04d}.json'
        if not os.path.exists(f) or 706<=n-12<=703:continue
        for l in json.load(open(f,encoding='utf8'))['lines']:
            q=sorted([x for x in l if isinstance(x,list) and x[0]],key=lambda x:x[1])
            if len(q)<3:continue
            g=[b[1]-a[1]-a[3] for a,b in zip(q,q[1:])];m=np.median(g)
            for i,(a,b) in enumerate(zip(q,q[1:])):
                if not re.match(r"[A-Z(“\"][a-z(“\"]?",b[0]) or re.fullmatch(r"[A-Z]{2,}\W*",b[0]) or re.search(r'[.,;:?!–—-]$',a[0]) or g[i]<9 or g[i]<m+4 or g[i]>70:continue
                cap=re.fullmatch(r"\(?[A-Z][A-Z/&'’-]{2,}\)?",a[0]);k=max([j for j in range(max(0,i-5),i+1) if re.fullmatch(r"\(?([a-zA-Z0-9]{1,2}|[ivx]{1,4})[.)]|[•–—-]",q[j][0])],default=-1)
                if not(cap or 0<=k<i):continue
                if any(t==':' and a[1]+a[3]-4<=x<=b[1]+4 and abs(y-b[2])<14 for t,x,y,w,h in S.get(str(n),[])):continue
                H.append((n,a,b,a[0],b[0]))
    return H
if __name__=='__main__':
    if sys.argv[1]=='make':
        H=find();json.dump(H,open('raw/t/colons.json','w',encoding='utf8'),ensure_ascii=False);print(len(H));T=[]
        for i,(n,a,b,_,_) in enumerate(H):
            im=cv2.imread(f'raw/str/{n:04d}.jpg');x=(a[1]+a[3]+b[1])//2;h=max(10,min(a[4],b[4]));y=(a[2]+b[2])//2;c=im[max(0,y-6):y+h+8,max(0,int(x-4.2*h)):int(x+4.2*h)];f=34/c.shape[0];c=cv2.resize(c,(int(c.shape[1]*f),34),interpolation=cv2.INTER_CUBIC)[:,:190];c=cv2.copyMakeBorder(c,3,3,46,195-c.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255));cv2.putText(c,str(i),(2,22),0,.52,(0,0,255),1);T.append(c)
        K=6*36
        for k in range(0,len(T),K):
            t=T[k:k+K]
            while len(t)%6:t.append(np.full_like(T[0],255))
            cv2.imwrite(f'raw/t/col{k//K}.jpg',np.vstack([np.hstack(t[i:i+6]) for i in range(0,len(t),6)]))
    else:
        H=json.load(open('raw/t/colons.json',encoding='utf8'));S=json.load(open('tools/small.json',encoding='utf8'));c=0
        for t in ' '.join(sys.argv[2:]).split():
            a,_,b=t.partition('-')
            for i in range(int(a),int(b or a)+1):
                n,p,q,_,_=H[i];x=(p[1]+p[3]+q[1])//2-2;S.setdefault(str(n),[]).append([':',x,min(p[2],q[2])+3,4,8]);c+=1
        json.dump(S,open('tools/small.json','w',encoding='utf8'));print('saved',c)
