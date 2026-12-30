"""Audit per-frame reports in edit order. Standalone input is a JSON array
of [shot, first frame, duration in frames, report path or null, location]."""
import sys,json,math
from pathlib import Path

def check(manifest):
    findings=[]
    prev={}
    last={}
    for k,start,n,file,place in manifest:
        def issue(kind,**evidence):
            findings.append(dict(shot=k,frame=start,kind=kind,**evidence))
        if not file or not Path(file).is_file():
            issue('missing report')
            continue
        r=json.loads(Path(file).read_text())
        if r['shot']!=k or r['frames']!=n or len(r['ends'])!=2:
            issue('incomplete report')
            continue
        for actor,meshes in r['coverage'].items():
            if not meshes: issue('missing torso',actor=actor)
        for label,hit in r['hits'].items():
            issue(label,**hit,global_peak=start+hit['peak']-1)
        first,end=r['ends']
        if place in prev:
            old,cast=prev[place]
            for i in sorted(set(first)^set(cast)):
                issue('appearance' if i in first else 'disappearance',actor=i,previous=old)
            for i in first:
                if (place,i) not in last: continue
                old_id,a=last[place,i]
                b=first[i]
                d=math.dist(a['xyz'],b['xyz'])
                if d>.45: issue('position',actor=i,previous=old_id,metres=round(d,3))
                if (a['screen'][0]-.5)*(b['screen'][0]-.5)<-.02:
                    issue('screen side',actor=i,previous=old_id)
            for i in first.keys() & cast.keys():
                for j in first.keys() & cast.keys():
                    if i<j and (first[i]['screen'][0]-first[j]['screen'][0])*(cast[i]['screen'][0]-cast[j]['screen'][0])<0:
                        issue('reversal',pair=[i,j],previous=old)
        prev[place]=k,end
        for i,state in end.items(): last[place,i]=k,state
    return findings

if __name__=='__main__':
    issues=check(json.loads(Path(sys.argv[1]).read_text()))
    print(json.dumps(issues,indent=2))
    sys.exit(bool(issues))
