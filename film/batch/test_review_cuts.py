import json,tempfile,unittest
from pathlib import Path
from review_cuts import check

class Review(unittest.TestCase):
    def test_map(self):
        with tempfile.TemporaryDirectory() as d:
            manifest=[]
            def shot(k,place,positions,hits=None):
                end={i:dict(xyz=[x,0,0],screen=[x,0,1]) for i,x in positions.items()}
                report=dict(shot=k,frames=24,ends=[end,end],hits=hits or {},coverage={i:['shirt'] for i in end})
                path=Path(d)/k
                path.write_text(json.dumps(report))
                manifest.append([k,len(manifest)*24,24,path,place])
            shot('a','stage',dict(P=.1,W=.9))
            shot('b','hall',dict(W=.1))
            shot('c','stage',dict(P=.1,W=.9))
            self.assertEqual(check(manifest),[])
            shot('d','stage',dict(P=.9,W=.1),{'body/W/fore.L':dict(peak=3)})
            shot('e','stage',dict(W=.1))
            shot('f','stage',dict(P=.2,W=.1))
            issues=check(manifest)
            self.assertEqual(issues[0]['global_peak'],74)
            self.assertTrue({'appearance','disappearance','position','screen side','reversal'}<={i['kind'] for i in issues})
            self.assertTrue(any(i.get('previous')=='d' and i['shot']=='f' for i in issues))
    def test_missing(self):
        self.assertEqual(check([['missing',0,24,None,'stage']])[0]['kind'],'missing report')

if __name__=='__main__': unittest.main()
