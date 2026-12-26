# Checking a partial render

Preserve the previous review cut. Work on a separate copy of the scene you change. `redo.sh` unpacks **all** its parts and removes the packed copies. A symlink to the original work directory would change the original. Frame numbers are local to the part, starting at 1. If a cut changes length, rebuild the affected part and check later sound cues against the new timing.

## At the join

Restored PNGs can be RGB while fresh Blender frames are RGBA. A format change can reset an FFmpeg filter graph. During the second cut of part three this replayed audio even though both tracks reported the correct duration. Keep the video filters in `-vf` and the audio mix in a separate `-filter_complex` as in `film/mix.py`. In `join.py` offset both ends of a timed fade by the preceding parts' frame count.

Check the scene clip before joining the whole film. Run this from the code repository root with the clip path as the argument. It counts decoded mono samples and compares them with the picture length. The tolerance allows one AAC packet at 48 kHz and rounding.

```sh
python3 - out/film3/cut2/out/s303_full.mp4 <<'PY'
import subprocess as sp
import sys

clip = sys.argv[1]
video = float(sp.check_output([
    "ffprobe", "-v", "error", "-select_streams", "v:0",
    "-show_entries", "stream=duration", "-of", "csv=p=0", clip
]))
pcm = sp.check_output([
    "ffmpeg", "-v", "error", "-i", clip, "-map", "0:a:0",
    "-af", "asetpts=N/SR/TB", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"
])
audio = len(pcm) / (2 * 48000)
print(f"picture {video:.3f}s, decoded audio {audio:.3f}s")
if abs(video - audio) > .025:
    sys.exit("Check the mix at the restored frame boundary before joining.")
PY
```

Equal lengths can still hide a displaced line. After joining, run `sound_places.py` and regenerate the SRT with `subtitles.py` using Blender's Python. Check the first cue after each edit and the last cue in the scene. When a sheet starts partway through the action, extract the missing interval from the encoded clip. A format change can also reset the tile filter.

## Checking a grip or a cut

For a 24 fps scene, this example extracts one second of consecutive frames around the cup transfer at frame 413. Choose a fresh directory for each check.

```sh
frames=$(mktemp -d)
ffmpeg -v error -ss 16.666667 -i out/film3/cut2/out/s310_full.mp4 \
  -frames:v 24 -start_number 401 "$frames/%04d.png"
echo "$frames"
```

Check the last contact before release, both hands at the transfer and the next grip. For a scene boundary use the joined film so the outgoing and incoming poses appear in the same sequence.
