# bash tools/readers.sh WORKER(0|1) : reads every page with 3 (or 4) picture preparations, 30 pages at a time, into raw/r0..r3. Resumable; stop with "touch tools/STOP".
cd "$(dirname "$0")/.."; W=$1
for r in r1 r3 r2 r0; do
 for ((a=1+W*30;a<=1073;a+=60)); do
  [ -f tools/STOP ] && exit 0
  b=$((a+29)); [ $b -gt 1073 ] && b=1073
  if [ $r = r0 ] && { [ $b -lt 513 ] || [ $a -gt 812 ]; }; then continue; fi
  c=0; for ((n=a;n<=b;n++)); do [ -f raw/$r/$(printf %04d $n).json ] && c=$((c+1)); done
  [ $c -eq $((b-a+1)) ] && continue
  T=raw/tmp_${W}_$r; python tools/prep.py $r $T $a $b && powershell -NoProfile -ExecutionPolicy Bypass -File tools/win_ocr.ps1 -In $T -Out raw/$r >/dev/null && rm -f "${T:?}"/*.jpg
  echo "$(date +%H:%M:%S) $r $a-$b"
 done
done; echo WORKER $W ALL DONE
