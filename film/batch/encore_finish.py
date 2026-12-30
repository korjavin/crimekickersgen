"""Film Five conform, mix and captions. Run after batch/encore_score.py.
python3 batch/encore_finish.py [sound|join|both]. Requires local Part Four master.
"""
import json
import re
import subprocess
import sys
import textwrap
from encore import OUT, PROD, FILM, SHOTS, timing, length
from encore_score import cues
from audio_five import AT

MOVIE=OUT/'Crime-Kickers-Part-Five-Encore-v6.mp4'
SRT=OUT/'Encore-v6-en.srt'
SOURCE=OUT.parent/'film4/dinner/Crime-Kickers-Part-Four-Choice.mp4'
BOARD=FILM/'sound/board'
START={}
total=0
for k,*_ in SHOTS:
    START[k]=total
    total+=timing(k)[0]


def run(*cmd):
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y',*map(str,cmd)],check=True)


def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def captions():
    from dinner_lines import lines
    from tag4_cues import beats
    entries=[]
    f=0
    for voice,n,_ in beats:
        if voice:
            entries.append((f+7,BOARD/'dinner'/f'{voice}.mp3',lines[voice][1]))
        f+=n
    assert f==START['501a']
    for k in START:
        for at,path,text in timing(k)[1]:
            entries.append((START[k]+at-1,path,text))
    blocks=[]
    for i,(frame,path,text) in enumerate(entries):
        letters=json.loads(path.with_suffix('.json').read_text())['letters']
        duration=letters[-1][-1]
        a=frame/24
        b=min(a+max(duration+.12,1),entries[i+1][0]/24-.05 if i+1<len(entries) else total/24)
        assert a<b
        if path.stem=='501d_0':
            # Keep the answer off screen until the narrator says it.
            cut=text.index('?')+2
            reveal=a+letters[cut][1]
            blocks.extend([(a,reveal-.02,text[:cut].rstrip()),(reveal,b,text[cut:])])
        else:
            blocks.append((a,b,text))
    for k,d,words in [('504f',.3,'[Girl sneezes]'),('510c',1.25,'[Primm sneezes]'),('511b',.85,'[three slow claps]')]:
        a=START[k]/24+d
        blocks.append((a,a+(3.1 if k=='511b' else 1),words))
    blocks.sort()
    assert all(x[1]<y[0] for x,y in zip(blocks,blocks[1:]))
    SRT.write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{textwrap.fill(s,40)}\n\n' for i,(a,b,s) in enumerate(blocks,1)))
    return entries


def mix():
    # Keep the published opening at its own level. Use each new take once.
    inputs=[]
    filters=[]
    def add(src,t,chain):
        i=len(filters)
        inputs.extend(['-i',src])
        filters.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{chain},adelay={round(t*48000)}S:all=1[a{i}]')
    add(OUT/'invitation.wav',0,'volume=1')
    for f,src,_ in captions():
        if f>=332:
            v='lowpass=f=1800,' if src.stem=='506c_1' else ''
            add(src,f/24,v+'loudnorm=I=-17:TP=-2:LRA=9,aresample=48000')
    for k,fx in AT.items():
        for effect,delay in fx:
            level=-23 if effect in ('five_three','five_achoo','five_sneeze','five_bell','five_slam') else (-39 if effect=='five_room' else -28)
            add(BOARD/'fx'/f'{effect}.mp3',START[k]/24+delay,
                'volume=2.2' if effect=='five_key' else f'loudnorm=I={level}:TP=-4:LRA=9,aresample=48000')
    for key,first,last,_ in cues:
        d=(START[last]+timing(last)[0]-START[first])/24
        # Hit the first movement of each act, after the narration and
        # applause. Fit the full recordings without pitching them up.
        start=START[{'moon_show':'503b','encore_show':'510a'}.get(key,first)]/24
        seconds=(START[last]+timing(last)[0])/24-start
        fade_in,fade_out=(.15,.45) if key.endswith('_show') else (.25,1)
        level=-24 if key.endswith('_show') else -30
        tempo=f'atempo={d/seconds},' if key.endswith('_show') else ''
        if key=='dice':
            # Leave space for the plan, then hit the original costume reveal.
            start += (timing('501f')[0]-120)/24
            seconds = d = (START[last]+timing(last)[0])/24-start
        duck=''
        if key=='encore_show':
            t=START['510c']/24-start
            duck=f"volume='1-0.98*clip((t-{t+.81})/0.18,0,1)+0.98*clip((t-{t+3.38})/0.22,0,1)':eval=frame,"
        add(BOARD/f'music/five_{key}.mp3',start,
            f'atrim=end={d},{tempo}loudnorm=I={level}:TP=-5:LRA=9,aresample=48000,{duck}afade=in:d={fade_in},afade=out:st={seconds-fade_out}:d={fade_out},atrim=end={seconds}')
    chain=';'.join(filters)+';'+''.join(f'[a{i}]' for i in range(len(filters)))
    chain+=f'amix=inputs={len(filters)}:normalize=0:duration=longest,alimiter=limit=0.94:level=0:latency=1,apad,atrim=end_sample={total*2000}[out]'
    run('-filter_complex_threads',2,*inputs,'-filter_complex',chain,'-map','[out]','-ar',48000,'-c:a','pcm_s16le',OUT/'mix.wav')


def join():
    # Conform the actual 1080p invitation independently of the 720p animatic.
    intro=OUT/'opening.mp4'
    opts=['-an','-c:v','libx264','-preset','veryfast','-crf',16,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    if not intro.exists():
        run('-ss',5719/24,'-i',SOURCE,'-frames:v',332,*opts,intro)
    paths=[]
    for k in START:
        path=intro if k=='500a' else PROD/k/'picture.mp4'
        assert length(path)==timing(k)[0],k
        paths.append(f"file '{path.relative_to(OUT)}'")
    playlist=OUT/'sequence.txt'
    playlist.write_text('\n'.join(paths)+'\n')
    run('-f','concat','-safe',0,'-i',playlist,'-i',OUT/'mix.wav','-map','0:v','-map','1:a',
        '-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',MOVIE)
    assert length(MOVIE)==total
    print(MOVIE.name,total,'frames')


if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'both'
    if mode in ('sound','both'): mix()
    if mode in ('join','both'): join()
