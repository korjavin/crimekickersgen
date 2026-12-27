#!/bin/bash
# From film/, run under nice/taskpolicy. Only one Blender instance at a time.
set -eu
root=../out/film4/dinner
export FOUR_PREVIEW=1
for id in "$@"; do
  [[ ! -f "$root/PAUSE" ]] || break
  case "$id" in
    carry|pass|tag|bolts|delivery) ;;
    *) echo "Unknown shot $id"; exit 1;;
  esac
  script="s4$id"
  extra=()
  if [[ "$id" == delivery ]]; then extra=(delivery); script=s4carry; fi
  if [[ "$id" == bolts ]]; then extra=(action); fi
  dest="$root/$id-motion"
  mkdir -p "$dest"
  echo "$(date +%T) $id"
  blender -b -t 3 --python-exit-code 1 --python batch/four_stream.py -- "$dest" "$script" half ${extra[@]+"${extra[@]}"} > "$dest/log" 2>&1 || { tail -16 "$dest/log"; exit 1; }
  ffmpeg -y -v error -threads 1 -i "$dest/picture.mp4" -filter_threads 1 -vf "select='not(mod(n,2))',scale=144:81,tile=8x8:padding=1" -threads 1 -q:v 3 "$dest/sheet%d.jpg"
done
