# bash tools/readers2.sh : waits until pass r3 is complete, stops the first workers, then reads r2 and r0 only for pages 511-812 (no hidden text there) and for pages listed in raw/r2list.txt
cd "$(dirname "$0")/.."
while [ $(ls raw/r3 | wc -l) -lt 1073 ]; do sleep 20; done
touch tools/STOP; sleep 1
while [ $(ps -ef | grep -c '[r]eaders.sh') -gt 0 ]; do sleep 5; done
rm -f tools/STOP
one(){ # reader worker
 for ((a=511+$2*30;a<=812;a+=60)); do b=$((a+29)); [ $b -gt 812 ] && b=812
  c=0; for ((n=a;n<=b;n++)); do [ -f raw/$1/$(printf %04d $n).json ] && c=$((c+1)); done; [ $c -eq $((b-a+1)) ] && continue
  T=raw/tmp2_$2_$1; python tools/prep.py $1 $T $a $b && powershell -NoProfile -ExecutionPolicy Bypass -File tools/win_ocr.ps1 -In $T -Out raw/$1 >/dev/null && rm -f "${T:?}"/*.jpg; echo "$(date +%H:%M:%S) $1 $a-$b"; done; }
(one r2 0; one r0 0) & (one r2 1; one r0 1) & wait; echo READERS2 DONE
