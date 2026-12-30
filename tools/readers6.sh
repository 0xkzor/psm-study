# bash tools/readers6.sh WORKER(0|1) : reading r5 for all pages, then r2 for pages 511-812 (they have no hidden text layer)
cd "$(dirname "$0")/.."; W=$1
bash tools/readers5.sh $W 1 1073
for ((a=511+W*30;a<=812;a+=60)); do
  [ -f tools/STOP ] && exit 0
  b=$((a+29)); [ $b -gt 812 ] && b=812
  c=0; for ((n=a;n<=b;n++)); do [ -f raw/r2/$(printf %04d $n).json ] && c=$((c+1)); done
  [ $c -eq $((b-a+1)) ] && continue
  T="raw/tmp6_${W}"; mkdir -p "$T"
  python tools/prep.py r2 "$T" $a $b && powershell -NoProfile -ExecutionPolicy Bypass -File tools/win_ocr.ps1 -In "$T" -Out raw/r2 >/dev/null && rm -f "${T:?}"/*.jpg
  echo "$(date +%H:%M:%S) r2 $a-$b"
done; echo WORKER6 $W ALL DONE
