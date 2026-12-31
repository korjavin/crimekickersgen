"""Approved scout board timing, shared by Blender and the final cut."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'out/film6'
BOARD=OUT/'scout'
PROD=OUT/'scout-film'
PLAN=json.loads((BOARD/'scout-final.json').read_text())
SHOTS={'opening':[0,432],**json.loads((BOARD/'times.json').read_text())}
assert list(SHOTS.values())==[p[1:] for p in PLAN['picture']]
def lines(k):
    start,n=SHOTS[k]
    for track in ('Narrator','Voices'):
        for f,i,_ in PLAN['sound'][track]['clips']:
            if start<=i<start+n:
                path=Path(f).with_suffix('.json')
                if path.stem.endswith('-low'): continue
                data=json.loads(path.read_text())
                yield i-start+1,*data['said'],data['letters']
