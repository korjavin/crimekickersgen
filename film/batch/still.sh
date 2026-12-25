#!/bin/bash
# batch/still.sh <work folder> <name> <script> [part] <frame ...>: waits for one of two slots for stills, draws them in half size, and makes one sheet  <work>/<name>/sheet.jpg. Prints errors.
S=$1; n=$2; sc=$3; shift 3; mkdir -p $S/slots; D=$S/$n; mkdir -p $D; rm -f $D/still_*.png
while :; do for i in 1 2; do if mkdir $S/slots/$i 2>/dev/null; then slot=$i; break 2; fi; done; sleep 2; done
trap "rmdir $S/slots/$slot" EXIT
cd "$(dirname "$0")/.."
p=(); case "$1" in [a-z]*) p=("$1"); shift;; esac
blender -b --python-exit-code 1 --python scenes/$sc.py -- $D "${p[@]}" half "$@" > $D/log.txt 2>&1
grep -E "Error|File .*line [0-9]|buffer|assert" $D/log.txt | tail -8
a=(); f=""; l=""; i=0; m=$(ls $D/still_*.png 2>/dev/null | wc -l | tr -d ' '); [ "$m" = 0 ] && exit 1
for x in $D/still_*.png; do a+=(-i "$x"); f+="[$i]scale=640:360[v$i];"; l+="$([ $i -gt 0 ] && echo '|')$((i%3*640))_$((i/3*360))"; i=$((i+1)); done
if [ $m = 1 ]; then ffmpeg -v error -y -i $D/still_*.png $D/sheet.jpg; else for ((k=0;k<m;k++)); do f+="[v$k]"; done; ffmpeg -v error -y "${a[@]}" -filter_complex "${f}xstack=inputs=$m:layout=$l:fill=black" $D/sheet.jpg; fi
echo "$D/sheet.jpg  frames in order, three in a row: $(ls $D/still_*.png | sed 's/.*still_0*//;s/.png//' | tr '\n' ' ')"
