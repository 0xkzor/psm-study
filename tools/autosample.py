"""Random sample of what autook.py settled, as a picture sheet: python tools/autosample.py SEED N OUT.jpg [rule]"""
import json,random,sys,cv2,glob
from PIL import Image,ImageDraw,ImageFont
E=[e for f in glob.glob('raw/t/auto_*.json') for e in json.load(open(f,encoding='utf8'))];random.seed(int(sys.argv[1]))
if len(sys.argv)>4:E=[e for e in E if e[3]==sys.argv[4]]
E=sorted(random.sample(E,min(len(E),int(sys.argv[2]))));CWI,CH,NC=366,58,4;F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14);S=Image.new('RGB',(CWI*NC,CH*((len(E)+NC-1)//NC)),'white')
for i,(n,k,g,r,t,v,b) in enumerate(E):
    im=cv2.imread(f'raw/str/{n:04d}.jpg');x0,y0,x1,y1=map(int,b);w=CWI-34;sx=max(0,min(im.shape[1]-w,(x0+x1)//2-w//2));cy=(y0+y1)//2;c=im[max(0,cy-19):max(0,cy-19)+38,sx:sx+w].copy()
    for x in (x0,x1):
        if 0<=x-sx<w:c[:7,max(0,x-sx-1):x-sx+1]=(0,0,255);c[-7:,max(0,x-sx-1):x-sx+1]=(0,0,255)
    I=Image.new('RGB',(CWI,CH),'white');I.paste(Image.fromarray(c[...,::-1]),(32,0));d=ImageDraw.Draw(I);d.text((2,8),str(i+1),font=F,fill=(200,0,0));z=lambda t:t.encode('cp1252','replace').decode('cp1252')
    d.text((34,40),z(f'[{g}]  {r}  (was: {t})  p{n}'),font=F,fill=(0,0,200));d.line([(0,CH-1),(CWI,CH-1)],fill=(200,200,200));S.paste(I,((i%NC)*CWI,(i//NC)*CH))
S.save(sys.argv[3],quality=88)
