"""From film, run under taskpolicy -b nice -n 19. One Blender, two threads."""
from pathlib import Path
import json
import subprocess
import sys
import shutil

root = Path(__file__).resolve().parents[1]
out = root.parent/'out/film6/pilot'
out.mkdir(parents=True,exist_ok=True)
version = 'pilot'
revision = 1
while any((out/f'{version}.{ext}').exists() for ext in ('fcproj','mp4','json')):
    revision += 1
    version = f'pilot-{revision}'
if shutil.disk_usage(out).free < 2*1024**3:
    sys.exit('Less than 2 GiB free')
if '--mix-only' not in sys.argv:
    with (out/'render.log').open('w') as log:
        subprocess.run(['blender','-b','-t','2','--python-exit-code','1','--python',
                        'batch/four_stream.py','--',out,'s601','601'],cwd=root,
                       stdout=log,stderr=subprocess.STDOUT,check=True)
video=out/'picture.mp4'
frames=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                                'stream=nb_frames','-of','csv=p=0',video])
assert int(frames)==360
def ff(*args):
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1',*args],check=True)
ff('-i',video,'-vf','select=not(mod(n\\,9)),scale=256:144,tile=5x8','-frames:v','1',out/'sheet.jpg')
audio=root/'sound/board'
ff('-ss','10','-i',audio/'music/six_a.mp3','-t','15','-af','afade=t=in:d=0.25,afade=t=out:st=14:d=1',out/'bed.wav')
def line(file,at):
    return [str(audio/file),at,None]
plan={'name':'Behind the curtain','size':[1920,1080],'picture':[[str(video),0,360]],
      'sound':{'Narrator':{'type':'dialogue','clips':[line('6story_chairs.mp3',48)]},
               'Voices':{'type':'dialogue','clips':[line('601c_0.mp3',10),line('601e_0.mp3',250)]},
               'Velvet':{'type':'sfx','db':-11,'clips':[line('fx/five_silk.mp3',5)]},
               'Music':{'type':'music','db':-5,'clips':[[str(out/'bed.wav'),0,360]]}}}
timeline=out/f'{version}.json'
timeline.write_text(json.dumps(plan))
subprocess.run([sys.executable,root/'cut.py',timeline,out/f'{version}.mp4'],check=True)
