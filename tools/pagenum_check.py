# every printed page number read in the top band vs "PDF page - 12"
import json,os,re,collections
ok=[];bad=[];none=[]
for n in range(13,1074):
    seen=[]
    for r,f in (('hid',1),('r0',1),('r1',2),('r2',2.5),('r3',3)):
        p=f'raw/{r}/{n:04d}.json'
        if not os.path.exists(p):continue
        j=json.load(open(p,encoding='utf8'));W=j['words'] if 'words' in j else [w for l in j['lines'] for w in l]
        for w in W:
            if (w[2]+w[4]/2)<0.075*j['h'] and re.fullmatch(r'\d{1,4}',w[0]):
                x=(w[1]+w[3]/2)/j['w']
                if x<.2 or x>.8:seen.append(int(w[0]))
    if n-12 in seen:ok.append(n)
    elif seen:bad.append((n,n-12,seen))
    else:none.append(n)
print(len(ok),'agree with PDF-12');print('other numbers',bad);print('none',len(none),none)
