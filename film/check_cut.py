"""Show both sides of one edit from a constant-frame-rate master in reading order.

python3 film/check_cut.py movie.mp4 3378 review.jpg
The cut is the zero-based index of the first frame AFTER the change.
"""
import argparse
import json
from fractions import Fraction
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movie', type=Path)
    parser.add_argument('cut', type=int)
    parser.add_argument('sheet', type=Path)
    args = parser.parse_args()
    stream = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=avg_frame_rate,nb_frames', '-of', 'json', args.movie
    ], text=True))['streams'][0]
    fps = Fraction(stream['avg_frame_rate'])
    half = round(fps / 2)
    if half < 2 or args.cut < 2 * half:
        parser.error('need at least one second before the cut and >=4 fps')
    before = [args.cut - n for n in (2 * half, half, 2, 1)]
    after = [args.cut + n for n in (0, 1, half, 2 * half)]
    if 'nb_frames' not in stream or after[-1] >= int(stream['nb_frames']):
        parser.error('need a frame count and one second of video after the cut')
    # Select by decoded frame number. Input seeking can land on the wrong side.
    select = '+'.join(f'eq(n,{i})' for i in before + after)
    filters = (f"select='{select}',scale=384:-2,tile=4x2:padding=3:nb_frames=8")
    result = subprocess.run([
        'ffmpeg', '-v', 'error', '-threads', '2', '-i', args.movie,
        '-map', '0:v:0', '-filter_threads', '1', '-vf', filters,
        '-frames:v', '1', '-q:v', '2', '-f', 'image2pipe', '-c:v', 'mjpeg', '-'
    ], check=True, stdout=subprocess.PIPE)
    if not result.stdout:
        parser.error('no frames at this cut')
    with args.sheet.open('xb') as output:
        output.write(result.stdout)
    print(f'{args.cut / float(fps):.3f}s', before, after)


if __name__ == '__main__':
    main()
