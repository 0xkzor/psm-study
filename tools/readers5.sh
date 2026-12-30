# bash tools/readers5.sh WORKER(0|1) [A B] : third reading, page with the pen lines lifted out (clean.py). 30 pages at a time, resumable; stop with "touch tools/STOP".
cd "$(dirname "$0")/.."; W=$1; A=${2:-1}; Z=${3:-1073}
for ((a=A+W*30;a<=Z;a+=60)); do
  [ -f tools/STOP ] && exit 0
  b=$((a+29)); [ $b -gt $Z ] && b=$Z
  c=0; for ((n=a;n<=b;n++)); do [ -f raw/r5/$(printf %04d $n).json ] && c=$((c+1)); done
  [ $c -eq $((b-a+1)) ] && continue
  T="raw/tmp5_${W}"; mkdir -p "$T"
  python tools/prep.py r5 "$T" $a $b && powershell -NoProfile -ExecutionPolicy Bypass -File tools/win_ocr.ps1 -In "$T" -Out raw/r5 >/dev/null && rm -f "${T:?}"/*.jpg
  echo "$(date +%H:%M:%S) r5 $a-$b"
done; echo WORKER $W ALL DONE
