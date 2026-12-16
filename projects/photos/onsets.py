"""Read potential attack points from real camera and touch recordings."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import soundfile as sf
import numpy as np
import json
def peaks(k):
    path=ROOT/'audio'/f'{k:04}.wav'
    b=json.loads(path.with_suffix('.json').read_text('utf-8'))
    b['creator']=b['creator'].lstrip(': ').split(' Sound number')[0]
    path.with_suffix('.json').write_text(json.dumps(b,indent=2),'utf-8')
    data,sr=sf.read(path,dtype='float32')
    if data.ndim>1:data=data.mean(1)
    window=sr//1000
    data=data[:len(data)//window*window]
    fall=np.abs(data).reshape(-1,window).max(1)
    high=np.max(np.abs(np.diff(data,prepend=0)).reshape(-1,window),1)
    loud=np.sqrt(fall*high)
    candidates=[]
    for j in np.argsort(loud)[::-1]:
        if loud[j]<loud.max()*.115:break
        retain=36 if k==1428 else 15
        if not any(abs(j-x)<retain for x in candidates):
            candidates.append(j)
    out=[]
    for j in sorted(candidates):
        i=max(0,j-14)
        # Last almost-quiet ms before the steepest attack.
        quiet=np.where(loud[i:j]<loud[j]*.056)[0]
        if len(quiet):i+=int(quiet[-1])
        out.append((round(i*window/sr,5),round(j*window/sr,5),int(20*np.log10(fall[j])),int(20*np.log10(high[j]))))
    print(k,out[:60],flush=True)
    return out
def analyze():
    obj={k:peaks(k) for k in (11,307,308,1428,2818,3022)}
    (ROOT/'proof'/'attacks.json').write_text(json.dumps(obj,indent=2),'utf-8')
if __name__=='__main__':analyze()

