#!/bin/bash
# Called from film/. Each argument is one part, e.g. 410_ride or 410b.
set -eu
if [[ "${FOUR_BACKGROUND:-}" != yes ]]; then
    export FOUR_BACKGROUND=yes
    exec /usr/bin/nice -n 15 /usr/sbin/taskpolicy -b -d throttle -g throttle /bin/bash "$0" "$@"
fi
for part in "$@"; do
    dir="../out/film4/render/$part"
    mkdir -p "$dir"
    args=( "s${part%%_*}" )
    if [[ $part == 17_card_* ]]; then args=( s17_card "${part#17_card_}" );
    elif [[ $part == *_* ]]; then args+=( "${part#*_}" ); fi
    echo "$(date +%T) $part"
    blender -b -t 3 --python-exit-code 1 --python batch/four_stream.py -- "$dir" "${args[@]}" >"$dir/render.log" 2>&1 || { status=$?; tail -18 "$dir/render.log"; exit "$status"; }
    ffprobe -v error -show_entries stream=width,height,nb_frames -of csv=p=0 "$dir/picture.mp4"
done
