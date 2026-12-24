#!/bin/sh
# rtv02/compare.sh <dir of check.py pictures>: reference on top, model below -> rtv02/compare_body.png, compare_head.png
cd "$(dirname "$0")" && R="$1" && T=$(mktemp -d)
magick views/1_body.png -crop 800x1152+10+0 +repage $T/a.png; magick views/1_body.png -crop 460x1152+790+0 +repage $T/b.png; magick views/1_body.png -crop 800x1152+1237+0 +repage $T/c.png
magick "$R/side.png" -gravity center -crop 460x1152+8+0 +repage $T/s.png
magick \( $T/a.png $T/b.png $T/c.png +append \) \( "$R/front.png" $T/s.png "$R/back.png" +append \) -append compare_body.png
magick \( views/2_head.png -crop 2048x460+0+340 +repage \) \( "$R/h_front.png" "$R/h_three.png" "$R/h_side.png" +append -resize 2048x \) -append compare_head.png
