"""Original instrumental cues for the school show. Silence after the end card."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from encore import FILM,SHOTS,timing

cues=[
 ('benefit','501a','501e','A cheerful Budapest school benefit. Little warm clarinet answers a plucked double bass, bouncy two beat, a tiny triumphant flourish at the end.'),
 ('dice','501f','502c','Two cocky petty thieves prepare a heist. Muted trumpet over a sly walking bass with brushed snare. End with a dry little chuckle from a bassoon.'),
 ('moon','503a','504c','A shy enchanted moon gradually rises in a school play. Intimate celesta and soft brushed cymbal, restrained warm pizzicato cello and tender lilting waltz.'),
 ('silk','505a','506b','A flamboyant stage illusionist, playful and faintly sinister. Patter of woodblocks and nimble plucked viola, theatrical drum roll in the middle.'),
 ('door','506c','508e','Urgent comic pursuit against a ticking clock. Light rim knocks, breathless staccato clarinets and growing small string ensemble. End abruptly.'),
 ('bow','509e','510z','A gentle celesta waltz and plucked cello with a warm swell from the whole school orchestra. A little false stop and a bright final chord.')]
def compose(item):
    key,first,last,prompt=item
    names=[s[0] for s in SHOTS]
    duration=sum(timing(k)[0] for k in names[names.index(first):names.index(last)+1])/24
    subprocess.run([sys.executable,FILM/'music.py',FILM/f'sound/board/music/five_{key}.mp3',str(round(duration,2)), 'Original instrumental animated comedy score. '+prompt+' No vocals or sound effects.'],check=True)

if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool: list(pool.map(compose,cues))
