# bash tools/par.sh SCRIPT A B : run a page-range tool in two halves at the same time
m=$((($2+$3)/2)); python $1 $2 $m & python $1 $((m+1)) $3 & wait
