"""Run from film with python3 board/six.py. Preserve the final Part Five tag."""
from pathlib import Path
import subprocess
import sys

out = Path('../out/film6')
out.mkdir(parents=True, exist_ok=True)
master = out.parent/'film5/Crime-Kickers-Part-Five-Encore-v5.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(5660/24),'-i',master,
                '-an','-vf','scale=1280:720','board/pics/600a.mp4',
                '-vn','-ar','48000',out/'tag.wav'],check=True)
# The isolated first knock peaks at 638 ms. Match the three peaks of five_three.
fx = Path('sound/board/fx')
subprocess.run(['ffmpeg','-v','error','-y','-i',fx/'six_knock.mp3',
                '-af','atrim=start=0.224:end=1.22,asetpts=PTS-STARTPTS,'
                'afade=t=out:st=0.8:d=0.18,aecho=1:1:1222|2652:0.93|0.88',
                fx/'six_three.mp3'],check=True)
subprocess.run([sys.executable,'board/make.py','six',*sys.argv[1:]],check=True)
