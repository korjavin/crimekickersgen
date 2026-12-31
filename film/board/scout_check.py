"""Look at the joined movie, including the cut after the credits."""
from scout import out,old,json,Path,subprocess,sys
from tries_mix import ff

def sheets():
    plan=json.loads((out/'scout-final.json').read_text())
    cuts=json.loads((out/'times.json').read_text())
    keys=['opening',*cuts]
    total=0
    frames=[]
    assert len(keys)==len(plan['picture'])
    for k,(src,a,n) in zip(keys,plan['picture']):
        assert a==total and n>0
        total+=n
        for offset in ([132,317] if k=='opening' else [n//2]):
            dest=out/f'proof-{len(frames):03}.jpg'
            ff('-ss',str(offset/24),'-i',src,'-frames:v','1','-vf','scale=330:186','-q:v','2',dest)
            frames.append(dest)
    for j in range(0,len(frames),12):
        subprocess.run(['magick','montage',*frames[j:j+12],'-tile','3x','-geometry','+1+1',out/f'page{j//12+1}.jpg'],check=True)
    print(total,'frames',len(frames),'samples')

def verify():
    dest=out/'The-Scout.mp4'
    expected=sum(n for _,_,n in json.loads((out/'scout-final.json').read_text())['picture'])
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',dest]))['streams']
    video,audio=streams
    assert int(video['nb_frames'])==expected and video['r_frame_rate']=='24/1'
    assert abs(float(audio['duration'])-expected/24)<.1
    assert audio['channels']==2
    ff('-xerror','-i',dest,'-vf','select=not(mod(n\\,36)),scale=240:134,tile=4x5:padding=2','-fps_mode','vfr',out/'joined-%02d.jpg')
    print(expected,video['duration'],audio['duration'])
if __name__=='__main__':
    if '--sheets' in sys.argv: sheets()
    else: verify()
