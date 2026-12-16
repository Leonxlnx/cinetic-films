"""Calibrate the real edited sources against a shifted and an unrelated capture."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import matches as m,numpy as np,json
path=D/'prev/cord4.mp4'
capture=m.decoded(path)
other=m.decoded(D/'prev/vault4.mp4')
cue=next(c for c in json.loads((D/'cues.json').read_text('utf8')) if c['frame']==2581)
rows=[]
for n in (-800,400,0,800):
    if n:shift=np.pad(capture,((800+n,800-n),(0,0)))[800:-800]
    else:shift=capture
    row,detail=m.find(shift,2534,cue)
    print(n,detail['delay_samples'],detail['correlation'],detail['evidence'])
    rows.append(dict(test=f'offset {n}',**detail))
    assert abs(detail['delay_samples']-n)<=1
row,detail=m.find(other,2534,cue)
rows.append(dict(test='unrelated clip',**detail))
print('Other',detail['delay_samples'],detail['correlation'],detail['evidence'])
(D/'prev/match-cord/control.json').write_text(json.dumps(rows,indent=2),'utf8')
