"""Approved Part Six cut, named by shot and, for reprises, by start second."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'out/film6'
PROD=OUT/'v2'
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

RETAKES=set("""612a 612d 612e 605f 612g_270 614a 612b 603d 604h 604i 604j 612b_161 613b 613c 613d
614c 614c_290 614e 605a 605b 605d 605e 605g 606a 606b 606c 606e 607c 607d
615a 615b 615c 607e 607f 608a 608b 608d 608e 608f 608g 609a 609b""".split())
MEMORIES={'304b','304d','306cb','306d','603d_375'}
def location(k):
    if k.startswith(('612','604','603d','614a','614b','606d','606f','607b')): return 'corridor'
    if k.startswith(('611','616')): return 'outside'
    if k in ('601a','601b','601f','602e','603a'): return 'auditorium'
    if k=='614d': return 'workshop'
    if k.startswith('609'): return 'school entrance'
    if k=='605f': return 'auditorium'
    if k.startswith(('614','608a','608b','608f','608g')): return 'auditorium'
    if k.startswith('613'): return 'workshop'
    return 'stage'
