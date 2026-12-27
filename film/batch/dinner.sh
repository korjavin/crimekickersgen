#!/bin/bash
# From film/, run under nice/taskpolicy. Single process at a time.
set -eu
root=../out/film4/dinner
mkdir -p "$root"
take(){
  local id=$1 scene=$2 part=$3
  shift 3
  local dest="$root/$id"
  mkdir -p "$dest"
  if [[ -f "$root/PAUSE" ]]; then exit; fi
  echo "$(date +%T) $id"
  blender -b -t 3 --python-exit-code 1 --python "scenes/$scene.py" -- "$dest" ${part:+"$part"} half "$@" > "$dest/log" 2>&1 || { tail -12 "$dest/log"; return 0; }
  magick montage -limit thread 1 "$dest"/still_*.png -tile 3x -geometry 276x156+1+1 "$dest/check.jpg"
}
if [[ $# -gt 0 ]]; then take "$@"; exit; fi
take title s17_card title4 48
take hall s401 hall 36 117
take river s401 arrival 46 109
take patrol s402 patrol 26 70
take hide s402 hide 30 88
take wall s404 wall 28 70 106 164 195
take escape s404 escape 44 97 155
take alarm s405 alarm 23 62 91
take run s406 run 30 87 107 129 197 230
take catch s406 catch 36 73 123 161
take warm s407 warm 21 86 136 193
take end s17_card end4 56
