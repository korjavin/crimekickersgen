"""Compose YouTube covers from two shots of each local master and vector lettering."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from shorts import label, INK, PAPER

ROOT = Path(__file__).resolve().parents[1] / 'out'
DEST = ROOT / 'covers'


def cover(number, movie, shots, caption, color):
    with TemporaryDirectory() as tmp:
        overlay = Path(tmp) / 'type.png'
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080">
          <path fill="{INK}" d="M985 0H1050L850 870H785Z"/>
          <path fill="{color}" d="M1004 0H1034L834 870H804Z"/>
          <path fill="{INK}" d="M0 815L1920 765V1080H0Z"/>
          <path fill="{color}" d="M0 815L1920 765V784L0 834Z"/>
          {label(862,1014,188,caption,PAPER,-1.5)}
          <path fill="{INK}" d="M0 0H546L520 116H0Z"/>
          {label(226,81,65,'CRIME KICKERS',color)}
          {label(484,81,65,str(number))}
        </svg>'''
        run(['rsvg-convert','-o',str(overlay)], input=svg.encode(),check=True)
        args = ['ffmpeg','-y','-loglevel','error']
        filters = []
        for i,(time, size, x, y) in enumerate(shots):
            args += ['-ss',str(time),'-i',str(ROOT/movie)]
            filters.append(f'[{i}:v]crop={size}:{size}:{x}:{y},scale=1080:1080,setsar=1[p{i}]')
        filters += ['[p0]pad=1920:1080[l]',
                    r'[p1]format=yuva444p,geq=lum=lum(X\,Y):cb=cb(X\,Y):cr=cr(X\,Y):a=255*gt(X\,180-Y*0.23)[r]',
                    '[l][r]overlay=840:0[panels]','[panels][2:v]overlay[out]']
        DEST.mkdir(exist_ok=True)
        run(args+['-i',str(overlay),'-filter_complex',';'.join(filters),'-map','[out]',
                  '-frames:v','1','-q:v','2',str(DEST/f'part-{number}.jpg')],check=True)


if __name__ == '__main__':
    cover(1,'film/film.mp4',[(8,940,490,124),(445,812,570,0)],"THAT’S MY DAD!",'#ff802b')
    cover(2,'film2/film.mp4',[(6,800,364,0),(31,1080,620,0)],'BY BREAKFAST?!','#52d7e5')
    cover(3,'film3/render/out/film.mp4',[(13,1080,398,0),(146,1080,120,0)],'TWO HEROES. ONE BOT.','#d7adff')
