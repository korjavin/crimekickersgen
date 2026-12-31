"""Frame-addressed evidence for manual contact and continuity review."""
from scout_finish import *
from collections import Counter
import itertools
def collect():
    audit()
    data=json.loads((PROD/'issues.json').read_text())
    kinds=Counter()
    for hit in data:
        kind=hit['kind']
        key=hit['shot']
        fields=kind.split('/')
        if fields[0] in ('surface','prop'):
            actor,bone,item=fields[1:]
            item=item.split('.')[0]
            category='inspect'
            fingers=any(x in bone.lower() for x in ('finger','thumb','pinky','index','ring','middle','glove','hand','grip','joint','back','palm'))
            if fingers and item in ('moon','support','tape','fallen stars','night'): category='hand at '+item
            if fingers and item=='red seat' and key in ('carry','audience','returning','chair'): category='chair grip'
            hit['item']=item
        elif fields[0]=='body':
            category='inspect arm'
            if kind.startswith('body/D/fore.'): category='sleeve contains forearm'
        else: category='boundary'
        hit['group']=category
        kinds[category]+=1
    print(kinds)
    (PROD/'triage.json').write_text(json.dumps(data,indent=2))
    for k,g in itertools.groupby(data,key=lambda d:d['shot']):
        findings=[h for h in g if h['group'].startswith('inspect')]
        if findings: print(k,[(x['kind'],x['first'],x['last'],x['mm']) for x in sorted(findings,key=lambda x:-x['mm'])[:3]])
def edges():
    frames={a for a,n in SHOTS.values() if a}
    frames.update((SHOTS['ready'][0]+97,SHOTS['realise'][0]+85))
    marks=sorted(t+j for t in frames for j in (-12,-1,0,11))
    exp='+'.join(f'eq(n\\,{n})' for n in marks)
    items=exp.split('+')
    exp='+'.join('('+'+'.join(items[i:i+16])+')' for i in range(0,len(items),16))
    ff('-i',master,'-vf','select='+exp+',scale=256:144,tile=4x8:padding=2','-fps_mode','vfr',PROD/'cuts-%02d.jpg')
    (PROD/'boundaries.json').write_text(json.dumps(sorted(frames)))
if __name__=='__main__':
    collect()
    if 'edges' in sys.argv: edges()
