"""Measure dialogue against decoded audio with Blender's bundled Python."""
import subprocess
import sys
import numpy as np
from encore_finish import captions, MOVIE
from audio_five import AT
from encore_finish import START,BOARD


# Keep high-frequency glints in the signal used for alignment.
RATE=24000

def pcm(path):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-vn','-ar',str(RATE),'-ac','1','-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4')


def measure(mix,frame,voice):
    at=round(frame*RATE/24)
    start=max(0,at-RATE)
    part=mix[start:at+len(voice)+RATE]
    n=1 << (len(part)-1).bit_length()
    corr=np.fft.irfft(np.fft.rfft(part,n)*np.fft.rfft(voice,n).conj(),n)
    i=corr[:len(part)-len(voice)+1].argmax()
    score=corr[i]/(np.linalg.norm(voice)*np.linalg.norm(part[i:i+len(voice)])+1e-12)
    return (start+i-at)*24/RATE,score


if __name__=='__main__':
    mix=pcm(sys.argv[1] if len(sys.argv)>1 else MOVIE)
    entries=captions()
    effects=[(START[k]+delay*24,BOARD/'fx'/f'{fx}.mp3','') for k,row in AT.items() for fx,delay in row]
    failures=[]
    for frame,path,line in entries+effects:
        delta,score=measure(mix,frame,pcm(path))
        print(f'{frame:7.1f} {path.stem:20} {delta:+.3f} {score:.3f}')
        if abs(delta)>.5 or score<(.35 if line else .05):
            failures.append(path.stem)
    print(len(entries),'lines',len(effects),'effects')
    if failures: sys.exit(f'Check: {failures}')
