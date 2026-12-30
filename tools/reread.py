"""Second engine (RapidOCR) on the doubtful words (conf 1) and on the places the readers missed.
python tools/reread.py A B -> raw/rr/NNNN.json {"w":[[line,word,text,score]...],"g":[[x0,y0,x1,y1,text,score]...]}"""
import json,os,sys,re,cv2,numpy as np
sys.path.insert(0,'tools')
os.environ.setdefault('OMP_NUM_THREADS','1')
from rapidocr_onnxruntime import RapidOCR
FW={i:i-0xfee0 for i in range(0xff01,0xff5f)};FW.update({0x3002:'.',0x3001:',',0x201c:'"',0x201d:'"',0x2018:"'",0x2019:"'",0x3010:'[',0x3011:']',0x300a:'"',0x300b:'"',0x3000:' '})
def main(a,b):
    R=RapidOCR(intra_op_num_threads=1,inter_op_num_threads=1).text_rec;os.makedirs('raw/rr',exist_ok=True)
    for n in range(a,b+1):
        f=f'raw/voted/{n:04d}.json';o=f'raw/rr/{n:04d}.json'
        if not os.path.exists(f) or (os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f)):continue
        if os.path.exists('tools/STOP'):return
        P=json.load(open(f,encoding='utf8'));im=cv2.imread(f'raw/str/{n:04d}.jpg');G=json.load(open(f'raw/gaps/{n:04d}.json')) if os.path.exists(f'raw/gaps/{n:04d}.json') else [];C=[];K=[]
        def crop(x0,y0,x1,y1):
            c=im[max(0,int(y0)):max(1,int(y1)),max(0,int(x0)):max(1,int(x1))]
            return c if c.size and min(c.shape[:2])>=6 else None
        for i,l in enumerate(P['lines']):
            ws=[x for x in l if isinstance(x,list)]
            for j,x in enumerate(ws):
                if x[5]!=1:continue
                a0=x[1]-4 if not j else max(x[1]-6,(ws[j-1][1]+ws[j-1][3]+x[1])/2);b0=x[1]+x[3]+4 if j==len(ws)-1 else min(x[1]+x[3]+6,(x[1]+x[3]+ws[j+1][1])/2);c=crop(a0,x[2]-4,b0,x[2]+x[4]+4)
                if c is not None:C.append(c);K.append(('w',i,j))
        for k,g in enumerate(G):
            c=crop(*g)
            if c is not None:C.append(c);K.append(('g',k))
        out=dict(w=[],g=[])
        if C:
            C=[cv2.copyMakeBorder(c,2,2,6,6,cv2.BORDER_REPLICATE) for c in C];ix=sorted(range(len(C)),key=lambda i:C[i].shape[1]/C[i].shape[0]);T=[None]*len(C)
            for s in range(0,len(ix),6):
                r,_=R([C[i] for i in ix[s:s+6]])
                for i,q in zip(ix[s:s+6],r):T[i]=(q[0].translate(FW),round(float(q[1]),3))
            for k,t in zip(K,T):
                if k[0]=='w':out['w'].append([k[1],k[2],*t])
                else:out['g'].append([*G[k[1]],*t])
        json.dump(out,open(o,'w',encoding='utf8'),ensure_ascii=False)
if __name__=='__main__':main(int(sys.argv[1]),int(sys.argv[2]))
