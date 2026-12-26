"""Build vertical promos and channel art from the local finished master. Requires ffmpeg and rsvg-convert."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "out" / "shorts"
INK, PAPER, ORANGE = "#10152d", "#fff4d8", "#ff802b"


def label(x, y, size, words, color=PAPER, angle=0):
    return (f'<text transform="translate({x} {y}) rotate({angle})" text-anchor="middle" '
            f'font-family="Impact, sans-serif" font-size="{size}" fill="{color}">{escape(words)}</text>')


def art(path, w, h, content):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">
    <defs><pattern id="dot" width="17" height="17" patternUnits="userSpaceOnUse">
    <circle cx="6" cy="6" r="3" fill="#262b4e"/></pattern></defs>
    <rect width="100%" height="100%" fill="{INK}"/><rect width="100%" height="100%" fill="url(#dot)"/>
    {content}</svg>'''
    run(["rsvg-convert", "-o", str(path)], input=svg.encode(), check=True)


def banner():
    art(OUT / "banner.png", 2560, 1440, f'''
    <path fill="{ORANGE}" d="M0 0H890L390 350 700 285 0 655ZM2560 1440H1670L2170 1090 1860 1155 2560 785Z"/>
    <path fill="#52d7e5" d="M0 725L640 335 0 820ZM2560 715L1920 1105 2560 620Z"/>
    <g transform="rotate(-4 1280 720)">
    {label(1130,770,195,'CRIME KICKERS', '#b73425')}
    {label(1120,756,195,'CRIME KICKERS')}
    {label(1120,843,60,'AN ORIGINAL ANIMATED SERIES','#52d7e5')}
    </g>
    <g transform="translate(1855 687) rotate(10)">
    <rect x="-139" y="-89" width="278" height="178" rx="12" fill="{ORANGE}"/>
    <rect x="-130" y="-80" width="260" height="160" fill="none" stroke="{INK}" stroke-dasharray="9 6" stroke-width="3"/>
    {label(0,39,106,'ITEM',INK)}</g>''')


def promo(name, headline, accent, cuts, captions):
    with TemporaryDirectory() as tmp:
        base = Path(tmp) / 'frame.png'
        art(base, 1080, 1920, f'''
        <path fill="{accent}" d="M0 0H520L0 128ZM1080 1920H560L1080 1792Z"/>
        {label(518,226,88,headline[0],PAPER,-3)}
        {label(518,352,123,headline[1],accent,-3)}
        <path stroke="{accent}" stroke-width="12" d="M0 404H1080M0 1484H1080"/>
        {label(510,1692,46,'CRIME KICKERS   /   PART ONE',accent)}''')
        args = ['ffmpeg','-loglevel','error','-y','-i',str(base)]
        filters = []
        streams = ''
        duration = 0
        for i,(start,end,x) in enumerate(cuts,1):
            t = end-start
            # Keep the daughter's voice continuous over her approach and her father's reaction.
            reaction = name == 'dad-v2' and i == len(cuts)
            seek = 474.25 if reaction else start
            args += ['-ss',str(seek),'-t',str(8.5 if reaction else t),'-i',str(OUT.parent/'film'/'film.mp4')]
            video = "select='lt(n,72)+gte(n,156)',setpts=N/24/TB," if reaction else ''
            audio = 'atrim=start=2.25:duration=5,asetpts=PTS-STARTPTS,' if reaction else ''
            # Keep the truck and Pho-boman in the same frame.
            framing = (f'crop=1440:1080:{x}:0,scale=1080:810,pad=1080:1080:0:134:0x10152d'
                       if name == 'truck' or (name == 'fridge' and i in (1, 4)) else f'crop=1080:1080:{x}:0')
            if name == 'fridge' and i == 3:
                framing = 'crop=628:628:744:124,scale=1080:1080'
            if name == 'gastro' and i == 1:
                framing = f'crop=1260:1080:{x}:0,scale=1080:926,pad=1080:1080:0:76:0x10152d'
                # Finish the slogan on the TV before cutting to the live demo.
                video = 'trim=end_frame=157,tpad=stop_mode=clone:stop=5,'
            filters += [f'[{i}:v]{video}{framing},setsar=1,setpts=PTS-STARTPTS[v{i}]',
                        f'[{i}:a]{audio}afade=in:d=0.025,afade=out:st={t-.05}:d=0.05,asetpts=PTS-STARTPTS[a{i}]']
            streams += f'[v{i}][a{i}]'
            duration += t
        filters += [streams+f'concat=n={len(cuts)}:v=1:a=1[m][audio]',
                    '[m]pad=1080:1920:0:404[p]',
                    r'[0:v]format=rgba,geq=r=r(X\,Y):g=g(X\,Y):b=b(X\,Y):a=255*not(between(Y\,404\,1483))[mask]',
                    '[p][mask]overlay[panel]']
        prev = 'panel'
        for j,(start,end,words) in enumerate(captions):
            sub = Path(tmp)/f'{j}.png'
            run(['rsvg-convert','-o',str(sub)],input=(f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="120">'+label(506,84,66,words)+'</svg>').encode(),check=True)
            args += ['-i',str(sub)]
            filters.append(f"[{prev}][{len(cuts)+1+j}:v]overlay=0:1488:enable='gte(t,{start})*lt(t,{end})'[s{j}]")
            prev = f's{j}'
        run(args+['-filter_complex',';'.join(filters),'-map',f'[{prev}]','-map','[audio]','-t',str(duration),
                  '-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
                  '-movflags','+faststart',str(OUT/f'{name}.mp4')],check=True)


if __name__ == '__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    banner()
    promo('dad-v2',('MY DAD IS A','PACKAGE?'),ORANGE,
          [(445.25,446,840),(446,450.5,330),(450.5,453.75,580),(467.5,469,345),
           (469,471.25,650),(471.25,473,740),(476.5,481.5,425)],
          [(0.75,2.5,'Whoever wears the sticker'),(2.5,3.8,'goes into the box!'),
           (3.8,5.25,'Always. No exceptions!'),(5.25,8.5,'Sticker. Item. Box.'),
           (8.5,10,'Ladies and gentlemen,'),(10,11,'a runaway item!'),(11,12.25,'Robot, collect it!'),
           (15.25,16.75,'He is not an item!'),(16.75,19,'He is my dad!')])
    promo('primm-v3',('HE WALKS THROUGH','WALLS. BUT...'),'#52d7e5',
          [(70,73,630),(73,73.625,48),(75.75,80.625,460)],
          [(0.375,2.7,'Primm walks through walls.'),(5.675,8.35,'Not through steel.')])
    promo('windman',('HE SEES WITH','THE WIND'),'#82e5ff',
          [(56.625,68,380)],
          [(0.25,1.55,'Windman is blind.'),(1.55,3.55,'The wind shows him everything.'),
           (6.375,8.25,'Except in steam.')])
    promo('pho-boman',('HIS ONE WEAKNESS?','ICE CREAM.'),'#ffb543',
          [(80.875,94.25,240)],
          [(0.375,2.5,'Pho-boman is always hot.'),(8.125,10,'Until he is not.')])

    # Round two: a different teammate makes the rescue possible.
    promo('keyhole',('WHO NEEDS','A KEY?'),ORANGE,
          [(170,179.75,472)],
          [(0.625,2.5,'Steel stopped Primm.'),(2.7,3.8,'Marcel went through'),(3.8,5.1,'the keyhole.')])
    promo('rescue',('A FROZEN HERO','TO GO'),'#ffb543',
          [(160.25,165,420),(165,168.75,390)],
          [(3.75,5.2,'Pho-boman froze.'),(5.2,6.85,'Primm carried him.')])
    promo('steam',('THE ROBOTS','CAN’T SEE!'),'#82e5ff',
          [(537.5,540.375,470),(540.375,546.75,380)],
          [(0.9,2.75,'Steam blinds a robot.'),(2.75,4.85,'It blinds Windman, too.'),
           (5,7,'That is what friends are for.')])
    promo('switch',('ONE WALL.','ONE SWITCH.'),'#bc9aff',
          [(553.75,555.5,80),(555.5,557,380),(557,562.5,488),(562.5,563.875,420)],
          [(6.125,8.125,'No steel. No problem.')])

    # Alternate Pho-boman cut: lunch becomes a hero with an appetite.
    promo('lunch',('WHEN YOUR LUNCH','GETS HUNGRY'),'#ffb543',
          [(36.875,40,758),(40,42.375,828),(47,50.625,495),(423.5,427.25,420)],
          [(1.125,2.4,'Lunch.'),(3.25,5.375,'Madame! Wrong floor!'),
           (6.75,7.875,'The soup became'),(7.875,9.125,'somebody, too.'),
           (9.625,10.5,'Hmm.'),(10.5,12,'Dinner.')])

    # Truck rescue
    promo('truck',('CAN SOUP STOP','A TRUCK?'),'#ffb543',
          [(201,205.875,285),(207,208.25,220),(214.875,217.375,48),(224.125,229.375,472)],
          [(0.2,1.8,'A truck without a driver.'),(1.8,2.7,'A bus with'),(2.7,4.1,'twenty-six children.'),
           (11.75,13.625,'It took four of them.')])

    # Fridge drawing and in-world TV spot
    promo('fridge',('SHE DREW','HER HEROES'),'#ffbd61',
          [(625,628,212),(628,631.25,422),(631.25,633,744),(633.125,636,200)],
          [(5.3,6.6,'That is you.')])
    promo('gastro',('GASTRODEFENSE','PRESENTS'),'#ff8138',
          [(0,6.75,242),(450.375,454.875,742)],
          [(0.2,1.3,'For twenty years,'),(1.3,2.7,'we have fed your children!'),
           (2.7,4.1,'Now, we protect them!'),(4.1,5.3,'GastroDefense.'),
           (5.3,6.75,'Hot meals, cold justice.'),(6.875,10.125,'Sticker. Item. Box.')])
