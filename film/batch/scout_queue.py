"""Run once alongside each initial block. Resume safely if interrupted."""
import time
from scout_run import *
from scout_finish import audit
tag=sys.argv[1]
assert tag in ('last','wish')
while not (PROD/tag/'sheet.jpg').exists():
    time.sleep(20)
shots=[k for k,(a,n) in SHOTS.items() if 2048<=a<7523]
if tag=='wish': shots.reverse()
bad=[]
for k in shots:
    try: build(k,'render')
    except (subprocess.CalledProcessError,AssertionError):
        print('FAILED',k,flush=True)
        bad.append(k)
audit()
if bad: sys.exit(str(bad))
