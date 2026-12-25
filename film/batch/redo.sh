# batch/redo.sh <work folder> <scene> <part> [first last]: puts the frames of a packed scene back, deletes the bad ones and queues the scene
S=$1; n=$2; p=$3
for d in $S/work/$n/*/; do [ -e $d/all.mkv ] && { ffmpeg -v error -y -i $d/all.mkv -start_number 1 -compression_level 1 $d/f_%04d.png && rm $d/all.mkv; }; done
if [ -n "$4" ]; then for i in $(seq $4 $5); do rm -f $S/work/$n/$p/f_$(printf %04d $i).png; done; else rm -rf $S/work/$n/$p; fi
mkdir -p $S/ready; touch $S/ready/$n
