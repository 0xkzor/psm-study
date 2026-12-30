"""Are the table / box areas placed right?  python tools/areacheck.py A B  (PDF pages)
SIDE  = a word group outside the area, right beside it (a column that was cut off)
TEXT  = the first or last lines inside the area look like running text (text that would be lost in the table)
Look at each page and correct tools/regions.json."""
import sys,re;sys.path.insert(0,'tools');import layout
def check(n):
    A=layout.analyse(n);out=[];w=A['w']
    for r in A['regs']:
        if r['kind']=='fig' or r['kind']=='table?' and not r.get('hand'):continue
        b=r['box'];c=A['colof'](b)
        for l in A['rest']:
            q=l['box'];yc=(q[1]+q[3])/2
            if not b[1]+4<yc<b[3]-4:continue
            gl=b[0]-q[2];gr=q[0]-b[2]
            if (-60<gl<42 or -60<gr<42) and not(A['two'] and c!='F' and l['col']!=c and l['col']!='F'):out.append(('SIDE',r.get('num',''),l['t'][:50]))
        if r.get('hand') and r['in']:
            I=sorted(r['in'],key=lambda q:q['box'][1])
            for e in (I[:2],I[-2:]):
                for l in e:
                    q=l['box']
                    if len(l['t'].split())>=7 and q[2]-q[0]>.8*(b[2]-b[0]) and not re.match(r'^(source|note|table|\*|\(?[a-z1-9][.)])',l['t'].lower()):out.append(('TEXT',r.get('num',''),l['t'][:90]))
    return out
if __name__=='__main__':
    for n in range(int(sys.argv[1]),int(sys.argv[2])+1):
        try:o=check(n)
        except Exception as e:print(n,'ERR',repr(e));continue
        for x in o:print(n,*x,sep=' | ',flush=True)
