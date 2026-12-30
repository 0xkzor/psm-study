"""Figures whose words are not typed yet, packed on sheets: python tools/figsheet.py MINWORDS -> raw/fs/sNN.jpg + list
Type each one as tables_src/<id>.md with tsave.py (blocks start with @@ id)."""
import json,os,re,sys,cv2,numpy as np
sys.path.insert(0,'tools');from pagemap import printed
mn=int(sys.argv[1]);W,H=1540,1540;I=[]
for n in range(13,1062):
    p=printed(n);f=f'raw/tlist/{n:04d}.json'
    if p is None or os.path.exists(f'tools/hand/p{p:04d}.md') or not os.path.exists(f):continue
    fk=0
    for x in json.load(open(f,encoding='utf8')):
        if x['kind']!='fig':continue
        fk+=1;i=f'p{p:04d}_fig'+(x['num'] or f'x{fk}')
        if os.path.exists(f'tables_src/{i}.md'):continue
        P=json.load(open(f'raw/final/{n:04d}.json',encoding='utf8'));b=x['box']
        k=sum(1 for l in P['lines'] for q in l if isinstance(q,list) and re.search('[a-z]{3}',q[0].lower()) and b[0]<=q[1]+q[3]/2<=b[2] and b[1]<=q[2]+q[4]/2<=b[3])
        if k>=mn:I.append((i,n,b))
os.makedirs('raw/fs',exist_ok=True);[os.remove('raw/fs/'+f) for f in os.listdir('raw/fs')]
C=[]
for i,n,b in I:
    im=cv2.imread(f'raw/str/{n:04d}.jpg');h,w=im.shape[:2];c=im[max(0,b[1]-10):min(h,b[3]+14),max(0,b[0]-8):min(w,b[2]+8)]
    f=min(1.18,(W)/c.shape[1],(H-24)/c.shape[0]);c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC)
    t=np.full((24,c.shape[1],3),255,np.uint8);cv2.putText(t,i,(3,18),0,.6,(0,0,255),2);C.append((i,np.vstack([t,c])))
s=0
while C:
    S=np.full((H,W,3),255,np.uint8);y=0;ids=[];used=0
    while C:
        row=[];x0=0;h0=0;k=0
        while k<min(len(C),6):
            i,c=C[k];h,w=c.shape[:2]
            if y+h<=H and x0+w<=W:row.append((x0,c));ids.append(i);x0+=w+8;h0=max(h0,h);C.pop(k);used=max(used,x0)
            else:k+=1
        if not row:break
        for a,c in row:S[y:y+c.shape[0],a:a+c.shape[1]]=c
        y+=h0+6
    s+=1;cv2.imwrite(f'raw/fs/s{s:02d}.jpg',S[:y,:used],[1,84]);print(f's{s:02d}',S[:y,:used].shape,*ids)
