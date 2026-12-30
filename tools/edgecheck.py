"""Pages where the photo itself cuts text at the left or right edge. python tools/edgecheck.py  -> pages with many lines touching the picture edge"""
import json,sys,os
sys.path.insert(0,'tools');from pagemap import printed
for n in range(13,1063):
    d=json.load(open(f'raw/voted/{n:04d}.json',encoding='utf8'));W=d['w'];L=R=0;ex=[]
    for l in d['lines']:
        if not l:continue
        a=min(w[1] for w in l);b=max(w[1]+w[3] for w in l)
        if a<=5:L+=1;ex.append('<'+l[0][0])
        if b>=W-5:R+=1;ex.append(l[-1][0]+'>')
    if L>=4 or R>=4:print(f'pdf {n} p.{printed(n)} left {L} right {R}',' '.join(ex[:14]))
