"""Pictures of tables that are not typed yet, packed on sheets to type from. python tools/tsheet.py A B [n sheets]  (PDF pages) -> raw/ts/sN.jpg + printed ids
Type each one into tables_src/<id>.md : first line "# caption line", then the Markdown table, then "Source: ..." if printed inside the box."""
import json,sys,os,cv2,numpy as np,re
sys.path.insert(0,'tools');from pagemap import printed
import build
W,H=1500,1500
def items(a,b,todo=True):
    out=[];skip=json.load(open('tools/noboxes.json')) if os.path.exists('tools/noboxes.json') else []
    for n in range(a,b+1):
        f=f'raw/tlist/{n:04d}.json'
        if not os.path.exists(f):continue
        k=0;st=printed(n) in build.START
        for x in json.load(open(f,encoding='utf8')):
            if x['kind']=='fig':continue
            if st and x['kind'] in('box','table?') and x['box'][1]<.33*1500 and not x['num']:continue
            k+=not x['num'];i=build.tid(printed(n),x,k)
            if i in skip or (todo and os.path.exists(f'tables_src/{i}.md')):continue
            out.append((i,n,x))
    return out
if __name__=='__main__':
    os.makedirs('raw/ts',exist_ok=True);I=items(int(sys.argv[1]),int(sys.argv[2]));lim=int(sys.argv[3]) if len(sys.argv)>3 else 99
    for f in os.listdir('raw/ts'):os.remove('raw/ts/'+f)
    C=[]
    for i,n,x in I:
        im=cv2.imread(f'raw/str/{n:04d}.jpg');b=x['box'];c=im[max(0,b[1]-6):b[3]+10,max(0,b[0]-6):b[2]+8]
        if c.size==0:continue
        t=np.full((24,c.shape[1],3),255,np.uint8);cv2.putText(t,f'{i} (pdf {n})',(3,18),0,.6,(0,0,255),2);C.append((i,np.vstack([t,c])))
    s=1
    while C and s<=lim:
        S=np.full((H,W,3),255,np.uint8);y=0;ids=[];used=0
        while C and y<H:
            h0=0;x0=0;any_=False;k=0;y1=y
            row=[]
            while k<len(C) and len(row)<3:
                i,c=C[k];h,w=c.shape[:2]
                if y+h<=H or (y==0 and not row):
                    if x0+w<=W or not row:
                        if h>H or w>W:f=min(H/h,W/w);c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);h,w=c.shape[:2]
                        row.append((x0,c,i));x0+=w+10;h0=max(h0,h);C.pop(k);continue
                k+=1
                if k>6:break
            if not row:break
            for xx,c,i in row:S[y:y+c.shape[0],xx:xx+c.shape[1]]=c;ids.append(i);used=max(used,xx+c.shape[1])
            y+=h0+8
        S=S[:min(y,H),:used];cv2.imwrite(f'raw/ts/s{s}.jpg',S,[cv2.IMWRITE_JPEG_QUALITY,90]);print(f's{s}',S.shape[1],'x',S.shape[0],' '.join(ids));s+=1
    print(len(I),'not typed yet in this range')
