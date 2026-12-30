#!/bin/bash
# whole book, 2 parts in parallel. bash tools/pipeline.sh [first step: vocab|vote|lm|gaps|reread|final|tlist]
# NEVER run vote or gaps again once tools/eye/*.json answers exist (they are tied to the word numbers); then start from "final".
cd "$(dirname "$0")/.."; export PYTHONIOENCODING=utf8 OMP_NUM_THREADS=1
S=${1:-vocab};go=0
two(){ python tools/$1.py 1 536 > raw/$1.a.log 2>&1 & python tools/$1.py 537 1073 > raw/$1.b.log 2>&1 & wait; }
for s in vocab vote lm gaps reread final tlist;do
 [ $s = $S ]&&go=1;[ $go = 1 ]||continue
 echo "$(date +%T) $s"
 case $s in vocab|lm) python tools/$s.py > raw/$s.log 2>&1;; *) two $s;; esac
done
echo "$(date +%T) DONE"
