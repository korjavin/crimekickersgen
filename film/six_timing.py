"""Approved Part Six cut, named by shot and, for reprises, by start second."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'out/film6'
PROD=OUT/'master'
PLAN=json.loads((OUT/'return/return.json').read_text())
SHOTS={}
for file,start,n in PLAN['picture']:
    k=Path(file).stem.split('-')[0]
    if k=='picture': k='601c'
    if k in SHOTS: k+=f'_{start//24}'
    SHOTS[k]=(start,n)
assert len(SHOTS)==81 and sum(n for _,n in SHOTS.values())==11280
def lines(k):
    start,n=SHOTS[k]
    for track in ('Narrator','Voices'):
        for f,i,_ in PLAN['sound'][track]['clips']:
            if start<=i<start+n:
                path=Path(f).with_suffix('.json')
                if i==145*24: path=ROOT/'sound/board/return_other.json'
                data=json.loads(path.read_text())
                yield i-start+1,data['said'][0],data['said'][1],data['letters']
