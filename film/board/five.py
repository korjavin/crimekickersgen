"""Build the Part Five storyboard including the original invitation and soundtrack.
Run python3 board/five.py [--cards-only] in film/. Requires the local Choice master.
"""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PICS = HERE / 'pics'
OUT = HERE.parents[1] / 'out'
START, STOP = 5719, 6051


def ffmpeg(*args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, args)], check=True)


def cards():
    master = OUT / 'film4/dinner/Crime-Kickers-Part-Four-Choice.mp4'
    PICS.mkdir(exist_ok=True)
    (OUT / 'film5').mkdir(parents=True, exist_ok=True)
    ffmpeg('-ss', START/24, '-i', master, '-t', (STOP-START)/24,
           '-an', '-vf', 'scale=1280:720', '-c:v', 'libx264', '-crf', 16, PICS/'500a.mp4',
           '-vn', '-t', (STOP-START)/24, '-ar', 48000, OUT/'film5/invitation.wav')
    title = OUT/'film5/title.png'
    subprocess.run(['magick', '-size', '1280x720', 'xc:#101324', '-gravity', 'center',
                    '-font', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '-pointsize', '48', '-fill', 'white', '-annotate',
                    '0', 'CRIME KICKERS    /    ENCORE!', title], check=True)
    ffmpeg('-loop', 1, '-framerate', 24, '-i', title, '-pix_fmt', 'yuv420p',
           '-t', 3, PICS/'510z.mp4')


if __name__ == '__main__':
    cards()
    if '--cards-only' not in sys.argv:
        # Keep the first, third and fifth transients from the recorded take.
        fx = HERE.parent/'sound/board/fx'
        ffmpeg('-i', fx/'five_claps.mp3', '-af',
               "volume=0:enable='between(t,0.78,1.21)+between(t,2.19,2.72)'",
               fx/'five_three.mp3')
        subprocess.run([sys.executable, HERE/'make.py', 'five'], check=True)
