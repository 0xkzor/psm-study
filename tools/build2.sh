# the whole book in two halves at once:  bash tools/build2.sh
export PYTHONIOENCODING=utf8 OMP_NUM_THREADS=1
python -m py_compile tools/build.py tools/layout.py || exit 1
rm -rf raw/old/book raw/old/images; mkdir -p raw/old raw/parts
[ -d book ] && mv book raw/old/book; [ -d images ] && mv images raw/old/images
python tools/build.py 1 2 3 4 5 6 > raw/build.a.log 2>&1 &
python tools/build.py 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 > raw/build.b.log 2>&1 &
wait
python tools/build.py join; cat raw/build.a.log raw/build.b.log
