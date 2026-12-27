#!/bin/bash
set -eu
for scene in "${@:-}"; do
 case "$scene" in
  picnic) n=8;;
  hoist) n=12;;
  route) n=10;;
  bolts) n=20;;
  *) exit 2;;
 esac
 bash batch/dinner.sh "$scene" "s4$scene" '' $(seq 1 "$n")
done
