"""Measure dialogue alignment against the actual Choice audio, including split takes.
Run with Blender's Python. Pass a master MP4 or use the retained mix by default.
"""
from pathlib import Path
import sys
import numpy as np
from dinner_choice import OUT, NAME, CUT, EXTRA, TOTAL, pcm

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'board'))
target = Path(sys.argv[1]) if len(sys.argv)>1 else OUT/(NAME+'-mix.m4a')
sys.argv.append('--escape')
import dinner
from tag4_cues import beats


def cues():
    frame = 0
    rows = [(key,round(length*24) if pics!='picnic6 picnic7 picnic8' else 67)
            for pics,key,length,*_ in dinner.cut]
    for key,count in rows + [(key,n) for key,n,_ in beats]:
        if frame == CUT:
            frame += EXTRA
        if key:
            voice,_ = dinner.read(key)
            count = max(count,round(len(voice)/dinner.unit)+19)
            yield frame+7,key,voice.mean(axis=1)[::3]
        frame += count
    assert frame == TOTAL,frame


def measure(mix,frame,voice):
    # Both signals are at 8 kHz. Keep ±1 s around each expected start.
    at = round(frame*8000/24)
    start = max(0,at-8000)
    part = mix[start:at+len(voice)+8000]
    n = 1 << (len(part)-1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(part,n)*np.fft.rfft(voice,n).conj(),n)
    i = corr[:len(part)-len(voice)+1].argmax()
    score = corr[i]/(np.linalg.norm(voice)*np.linalg.norm(part[i:i+len(voice)])+1e-12)
    return (start+i-at)*24/8000,score


if __name__ == '__main__':
    mix = pcm(target).mean(axis=1)[::6]
    failures = []
    for frame,key,voice in cues():
        delta,score = measure(mix,frame,voice)
        print(f'{frame:4d} {key:12s} {delta:+.3f} frames  match {score:.3f}')
        if abs(delta)>.5 or score<.35:
            failures.append(key)
    if failures:
        sys.exit(f'Check dialogue: {failures}')
