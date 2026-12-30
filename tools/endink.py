"""Ink beside the end (or start) of a read line that no read word covers: curled line ends the readers did not see.
python tools/endink.py A B -> raw/endink/NNNN.json [[side,x0,y0,x1,y1,line text end]]"""
import json,sys,os
sys.path.insert(0,'tools');sys.path.insert(0,'raw/lib')
import cv2,numpy as np
def find(n):
    import layout
    f=f'raw/final/{n:04d}.json'
    if not os.path.exists(f):return []
    A=layout.analyse(n);A['pitch']=24.;R=[r['box'] for r in A['regs']]
    try:R+=[q['box'] for q in layout.figures(A)]
    except Exception:pass
    im=A['im'];h,w=im.shape[:2];g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);bg=cv2.medianBlur(cv2.dilate(g,np.ones((7,7),np.uint8)),31);M=((bg.astype(int)-g)>55).astype(np.uint8)
    # rules drawn by hand and long lines out
    lo=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((1,34),np.uint8));M[cv2.dilate(lo,np.ones((3,3),np.uint8))>0]=0
    W=[x for l in json.load(open(f,encoding='utf8'))['lines'] for x in l if isinstance(x,list) and x[0]];hh=float(np.median([x[4] for x in W]))
    C=M.copy()
    for x in W:
        e=int(max(2,(hh*1.3-x[4])/2));C[max(0,int(x[2])-e):int(x[2]+x[4])+e,max(0,int(x[1])-2):int(x[1]+x[3])+3]=0
    out=[];L=[l for l in A['rest']]
    for l in L:
        ws=sorted(l['ws'],key=lambda q:q[1]);b=l['box']
        if b[1]<.05*h or any(r[0]-5<(b[0]+b[2])/2<r[2]+5 and r[1]-5<(b[1]+b[3])/2<r[3]+5 for r in R):continue
        m0,m1=A['marg'](l['col'],b[1]) if l['col']!='F' else (b[0],b[2])
        for side in 'LR':
            q=ws[-1] if side=='R' else ws[0];yc=q[2]+q[4]/2
            if side=='R':x0=int(q[1]+q[3])+3;x1=min(w,int(max(m1+1.6*hh,x0+1.5*hh)));near=m1-x0
            else:x1=int(q[1])-2;x0=max(0,int(min(m0-1.6*hh,x1-1.5*hh)));near=x1-m0
            if A['two'] and l['col']=='L' and side=='R' or A['two'] and l['col']=='R' and side=='L':
                gx=A['gx'](yc)
                if side=='R':x1=min(x1,int(gx))
                else:x0=max(x0,int(gx))
            if x1-x0<5 or near>9*hh:continue
            z=C[max(0,int(yc-.62*hh)):int(yc+.75*hh),x0:x1]
            if not z.size:continue
            c=z.any(0)
            # ink joined to other lines is only counted by columns with enough height
            s=(z.sum(0)>=max(2,.12*hh)).sum()
            if s>=.55*hh:
                xs=np.flatnonzero(z.any(0));out.append([side,x0+int(xs[0]),int(yc-.6*hh),x0+int(xs[-1]),int(yc+.7*hh),' '.join(str(x[0]) for x in (ws[-3:] if side=='R' else ws[:3])),l['col'],int(s)])
    return out
if __name__=='__main__':
    os.makedirs('raw/endink',exist_ok=True);t=0
    for n in range(int(sys.argv[1]),int(sys.argv[2])+1):
        try:o=find(n)
        except Exception as e:print(n,'ERR',repr(e));o=[]
        json.dump(o,open(f'raw/endink/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False);t+=len(o)
        if os.environ.get('SHOW'):
            for x in o:print(n,*x)
    print('line ends with unread ink',t)
