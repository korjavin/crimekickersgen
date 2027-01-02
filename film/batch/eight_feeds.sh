#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for key in exit carry threshold tap; do
    out="../out/film8/feeds/$key"
    mkdir -p "$out"
    blender -b --python-exit-code 1 --python scenes/eight_feeds.py -- "$out" "$key" "$@" > "$out/log" 2>&1 || { tail -20 "$out/log"; exit 1; }
done
