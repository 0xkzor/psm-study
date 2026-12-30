"""Ink on the page that no voted word covers = words the readers missed. python tools/gaps.py A B  -> raw/gaps/NNNN.json [[x0,y0,x1,y1],...] (straight page px)"""
import json,sys,os
os.environ["VOTED"]="1"
import cv2,numpy as np
sys.path.insert(0,'tools');import layout
def find(n,A=None):
    A=A or layout.analyse(n);im=A['im'];h,w=im.shape[:2];g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);bg=cv2.medianBlur(cv2.dilate(g,np.ones((7,7),np.uint8)),31);M=((bg.astype(int)-g)>62).astype(np.uint8)
    B,A2=layout.blocks(n);pit=A2['pitch'];W=[]
    # figures and boxes are read from their picture
    for b in B:
        if b['kind']=='fig':x=b['box'];M[max(0,x[1]):x[3],max(0,x[0]):x[2]]=0
    P=json.load(open(f'raw/voted/{n:04d}.json',encoding='utf8'));H=[]
    for l in P['lines']:
        for q in l:
            if isinstance(q,list):
                x,y,a,b=[int(v) for v in q[1:5]];W.append((x,y,a,b));H.append(b)
    if not H:return [],A
    hh=float(np.median(H));C=M.copy()
    for x,y,a,b in W:
        e=int(max(2,(hh*1.25-b)/2));C[max(0,y-e):y+b+e,max(0,x-3):x+a+4]=0
    k,lab,st,_=cv2.connectedComponentsWithStats(C,8);keep=np.zeros_like(C);xs=[q for l in (A['marg']('L',h/2),A['marg']('R',h/2)) for q in l] if A['two'] else list(A['marg']('F',h/2))
    lo,hi=min(xs)-6,max(xs)+10
    for i in range(1,k):
        x,y,a,b,s=st[i]
        if not(.42*hh<=b<=1.7*hh and 2<=a<=3.2*hh and s>=14 and a/b<2.6 and lo<=x+a/2<=hi and .035*h<y<.985*h):continue
        keep[y:y+b,x:x+a][lab[y:y+b,x:x+a]==i]=1
    D=cv2.dilate(keep,np.ones((3,int(.75*hh)),np.uint8));k,lab,st,_=cv2.connectedComponentsWithStats(D,8);out=[]
    for i in range(1,k):
        x,y,a,b,s=st[i];z=keep[y:y+b,x:x+a]*(lab[y:y+b,x:x+a]==i);cx=np.flatnonzero(z.any(0));cy=np.flatnonzero(z.any(1))
        if len(cx)==0:continue
        X0,X1,Y0,Y1=x+cx[0],x+cx[-1]+1,y+cy[0],y+cy[-1]+1;nc=cv2.connectedComponents(z.astype(np.uint8))[0]-1
        if X1-X0<.95*hh or nc<2 or Y1-Y0>2.6*hh:continue
        out.append([int(X0),int(Y0),int(X1),int(Y1)])
    # wide empty places between the words of a body line that do have ink (letters stuck to a hand-drawn underline)
    N=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((max(3,int(.3*hh)),1),np.uint8))
    for l in A['rest']:
        ws=sorted(l['ws'],key=lambda q:q[1]);m0,m1=A['marg'](l['col'],l['box'][1]) if l['col']!='F' else (l['box'][0],l['box'][2]);full=l['box'][2]-l['box'][0]>.5*(m1-m0)
        if len(ws)<3:continue
        E=[(a[1]+a[3],b[1],(a[2]+b[2])/2,(a[4]+b[4])/2) for a,b in zip(ws,ws[1:])]
        if full:E+=[(m0-4,ws[0][1],ws[0][2],ws[0][4]),(ws[-1][1]+ws[-1][3],m1+4,ws[-1][2],ws[-1][4])]
        for x0,x1,y,b in E:
            if x1-x0<1.05*hh:continue
            x0,x1,y,b=int(x0+2),int(x1-2),int(y),int(max(b,hh*.8));z=N[max(0,y):y+b,max(0,x0):x1]
            if z.size and z.any(0).mean()>.3 and z.any(0).sum()>.55*hh and not any(min(q[2],x1)-max(q[0],x0)>0 and min(q[3],y+b)-max(q[1],y)>3 for q in out):out.append([max(0,x0),max(0,y),x1,y+b])
    # each place reaches from the word before it to the word after it
    fin=[]
    for x0,y0,x1,y1 in out:
        yc=(y0+y1)/2;xm=(x0+x1)/2;gxx=A['gx'](yc) if A['two'] else None;same=lambda x:gxx is None or (x<gxx)==(xm<gxx)
        row=[w_ for w_ in W if abs(w_[1]+w_[3]/2-yc)<.55*hh and same(w_[0]+w_[2]/2)];L=[a+c for a,_,c,_ in row if a+c/2<xm];R=[a for a,_,c,_ in row if a+c/2>xm]
        a=max(L)+1 if L and x0-max(L)<9*hh else x0-int(.8*hh);b=min(R)-1 if R and min(R)-x1<9*hh else x1+int(.8*hh)
        a=min(a,x0+int(.35*hh));b=max(b,x1-int(.35*hh));q=[int(a),int(yc-.72*hh),int(b),int(yc+.72*hh)]
        if fin and any(abs(f[1]-q[1])<.4*hh and min(f[2],q[2])-max(f[0],q[0])>.6*(q[2]-q[0]) for f in fin):continue
        fin.append(q)
    return fin,A
if __name__=='__main__':
    os.makedirs('raw/gaps',exist_ok=True);a,b=int(sys.argv[1]),int(sys.argv[2]);t=0
    for n in range(a,b+1):
        if not os.path.exists(f'raw/voted/{n:04d}.json'):continue
        try:g,_=find(n)
        except Exception as e:print(n,'ERR',repr(e));g=[]
        json.dump(g,open(f'raw/gaps/{n:04d}.json','w'));t+=len(g)
    print('places without a word:',t)
