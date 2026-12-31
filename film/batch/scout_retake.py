"""One job per worker after initial pass. Retain the prior clips until review."""
from scout_run import *
import time
from scout_finish import audit
jobs=['chair switch wish fan point two ready launch hole patch stop','hand gift spectators twoagain soup cloud relief leave']
part=int(sys.argv[1])
while not all((PROD/k/'sheet.jpg').exists() for k in SHOTS):
    time.sleep(20)
bad=[]
for k in jobs[part].split():
    try: build(k,'redo')
    except (subprocess.CalledProcessError,AssertionError): bad.append(k)
audit()
if bad: sys.exit(str(bad))
