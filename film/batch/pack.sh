# batch/pack.sh <work folder> <scene> ...: frames of a good scene into nearly lossless clips (work/<scene>/<part>/all.mkv); unpack: ffmpeg -i all.mkv f_%04d.png
S=$1; shift
for n in "$@"; do for d in $S/work/$n/*/; do ls $d | grep -q '^f_' || continue; [ -e $S/out/s${n}_full.mp4 ] || { echo "$n is not joined"; continue; }
c=$(ls $d | grep -c '^f_'); ffmpeg -v error -y -framerate 24 -start_number 1 -i $d/f_%04d.png -c:v libx264 -preset fast -crf 6 -pix_fmt yuv444p $d/all.mkv && [ "$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $d/all.mkv | tr -d ',')" = $c ] && rm $d/f_*.png; ls -la $d/all.mkv; done; done
