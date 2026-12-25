#!/bin/bash
# batch/run.sh <work folder>: one render worker. Takes names out of <work>/ready/ (empty files: 205, or 205_dark for one script), oldest first. Start two, in the background; more get slower. End: touch <work>/stop
S=$1; B=$(cd "$(dirname "$0")" && pwd); mkdir -p $S/ready $S/taken; cd $B/..
while [ ! -e $S/stop ]; do
  n=$(ls -tr $S/ready | head -1); [ -z "$n" ] && { sleep 5; continue; }
  mv $S/ready/$n $S/taken/$n 2>/dev/null || continue
  echo "$(date +%H:%M) start $n"; python3 $B/one.py $S $n 2>&1 | tail -4; echo "$(date +%H:%M) end $n"
done
