# python -I tools/extract.py PDF START END : original JPEG of every PDF page -> raw/jpg/NNNN.jpg, hidden text words -> raw/hid/NNNN.json (px of the photo). Resumable.
import pymupdf,os,sys,json
d=pymupdf.open(sys.argv[1]);a,b=int(sys.argv[2]),int(sys.argv[3])
for i in range(a-1,min(b,len(d))):
    n=i+1;o=f'raw/jpg/{n:04d}.jpg';p=d[i];im=p.get_images(full=True)
    if len(im)!=1:print('page',n,'has',len(im),'images')
    x=im[0]
    if not os.path.exists(o):
        info=d.extract_image(x[0]);assert info['ext']=='jpeg',n
        open(o+'.tmp','wb').write(info['image']);os.replace(o+'.tmp',o)
    r=p.get_image_rects(x[0])[0];kx,ky=x[2]/r.width,x[3]/r.height
    W=[[w[4],round((w[0]-r.x0)*kx),round((w[1]-r.y0)*ky),round((w[2]-w[0])*kx),round((w[3]-w[1])*ky),w[5],w[6],w[7]] for w in p.get_text('words') if w[4]!='<br>']
    json.dump(dict(w=x[2],h=x[3],rect=[round(v,1) for v in r],words=W),open(f'raw/hid/{n:04d}.json','w',encoding='utf8'),ensure_ascii=False)
print('done',a,b)
