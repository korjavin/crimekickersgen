#!/bin/bash
# Called from the film folder. Independent scenes, one Metal worker per invocation.
set -e
cd "$(dirname "$0")/.."
for job in "$@"; do
    unit=${job%%:*}
    part=${job#*:}
    if [[ "$part" == "$unit" ]]; then args=(); else args=("$part"); fi
    folder=$part
    case "$part" in
      operator) folder=signal ;;
      trip) folder=journey ;;
      revenge) folder=rise ;;
    esac
    target="../out/film8/v4/render/$folder"
    mkdir -p "$target"
    if test -f "$target/done"; then continue; fi
    echo "start $job"
    blender -b --python-exit-code 1 --python "scenes/eight_$unit.py" -- "$target" "${args[@]}" > "$target/render.log" 2>&1 || { tail -25 "$target/render.log"; exit 1; }
    python3 -c 'from pathlib import Path;import json,sys; folder=Path(sys.argv[1]); n=json.loads((folder/"sound.json").read_text())["frames"]; assert all((folder/f"f_{i:04d}.png").stat().st_size>10000 for i in range(1,n+1)); print("verified",folder,n)' "$target"
    touch "$target/done"
done
