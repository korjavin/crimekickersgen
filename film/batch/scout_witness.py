"""Small witness views for unusual hand, clothing and grip flags."""
from scout_run import *
for item in ['audience P 38','door D 102','rise W 23','rip W 34','promise D 104','exit R 84','mend R 45','realise W 6','point W 32','chair P 88','patch P 30','spectators P 45','leave F 29','gift R 5','soup F 42']:
    k,i,f=item.split()
    folder=PROD/'witness'/k
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/'test.log').open('w') as log:
        q=subprocess.run(['blender','-b','-t','2','--python-exit-code','1','--python','batch/scout_side.py','--',k,i,f],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        print(k,q.returncode,flush=True)
