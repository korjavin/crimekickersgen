"""Original instrumental cues for the school show. Silence after the end card."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from encore import FILM,SHOTS,timing

cues=[
 ('benefit','501a','501e','A cheerful Budapest school benefit. Little warm clarinet answers a plucked double bass, bouncy two beat, a tiny triumphant flourish at the end.'),
 ('dice','501f','502c','Two cocky petty thieves prepare a heist. Muted trumpet over a sly walking bass with brushed snare. End with a dry little chuckle from a bassoon.'),
 ('moon_show','503a','504c','Burst straight into a joyful school talent show at 152 bpm in bright major, swinging 2/4. Springy pizzicato strings and bouncing tuba bass, cheeky clarinet riffs answered by bright marimba, crisp snare rim taps. Increase the playful energy with fast ascending xylophone runs for the last nine seconds and a tight stop. No slow intro, no waltz, never sentimental.'),
 ('silk','505a','506b','A flamboyant stage illusionist, playful and faintly sinister. Patter of woodblocks and nimble plucked viola, theatrical drum roll in the middle.'),
 ('door','506c','508e','Urgent comic pursuit against a ticking clock. Light rim knocks, breathless staccato clarinets and growing small string ensemble. End abruptly.'),
 ('encore_show','509e','510z','A jubilant school stage encore, bright major key 152 bpm bouncy two-beat swing, dancing clarinet and marimba trade short funny phrases over an oom-pah tuba, pizzicato strings and handclap rhythm. Build into a sparkling brass and snare finale with a decisive last chord. Happy and nimble throughout.')]
def compose(item):
    key,first,last,prompt=item
    names=[s[0] for s in SHOTS]
    duration=sum(timing(k)[0] for k in names[names.index(first):names.index(last)+1])/24
    subprocess.run([sys.executable,FILM/'music.py',FILM/f'sound/board/music/five_{key}.mp3',str(round(duration,2)), 'Original instrumental animated comedy score. '+prompt+' No vocals or sound effects.'],check=True)

if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool: list(pool.map(compose,cues))
