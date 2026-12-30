# proof pictures + text list for every page of raw/t/type_pages.txt that has none yet, two at a time:  bash tools/proofall.sh
export PYTHONIOENCODING=utf8 OMP_NUM_THREADS=1
python -c "
import sys;sys.path.insert(0,'tools')
f=lambda p:p+12 if p<=623 else p+11 if p<=680 else p+12 if p<=1000 else p+13
for l in open('raw/t/type_pages.txt',encoding='utf8'):print(f(int(l.split(' |')[0])))" | tr -d '\r' | xargs -P 2 -I N sh -c '[ -s raw/t/pf_N.txt ] && [ -s raw/t/f_$(printf %04d N)L.jpg ] || python tools/proof.py N > raw/t/pf_N.txt'
