"""Compare the receding paper shadow with the initial path at the last five frames."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
POP=(D/'theatre.py').read_text('utf8')
revision=POP.replace('            leaf(s,print_art(s,False),turn,x=400.,z=27.+clearance,lit=light)',"""            # The broad shadow trails the departing sheet. Carry both out of view.
            drift=351.*ramp(turn,.666,.958)
            leaf(s,print_art(s,False),turn,x=400.-drift,z=27.+clearance,lit=light)""")
assert POP!=revision
if '--candidate' in sys.argv:
    (D/'cache/clear_theatre.py').write_text(revision,'utf8')
    sys.exit(0)
from cut import *
ns={};exec(compile(revision,'theatre','exec'),ns)
s=Press(480)
parts=[[],[]]
for n in [1436,1446,1456,1464,1465,1466,1467,1468]:
    b=beat(n/60.)
    for j,f in enumerate((change_time,ns['change_time'])):
        guard.budget(D);s.start();f(s,b);s.expose()
        g=s.read()[:,:,::-1].copy()
        if parts[j]:print(n,j,np.abs(g.astype('f4')-parts[j][-1]).mean(),g[:,0:20].mean(),flush=True)
        parts[j].append(g)
rows=[]
for j in range(len(parts[0])):
    row=np.hstack([g[j][:,:250] for g in parts])
    rows.append(cv.resize(row,(360,194),interpolation=cv.INTER_AREA))
cv.imwrite(str(D/'prev/clear-shadow.png'),np.vstack(rows));s.release()
