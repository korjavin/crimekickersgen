#!/bin/bash
set -eu
if [[ $# -gt 0 ]]; then
 while kill -0 "$1" 2>/dev/null; do sleep 3; done
fi
for k in cold dinner crate; do
 n=12
 if [[ "$k" == cold ]]; then n=15; fi
 if [[ "$k" == dinner ]]; then n=16; fi
 bash batch/dinner.sh "$k" "s4$k" '' $(seq 1 "$n")
done
bash batch/dinner.sh clock s411 clock 8 34 80
