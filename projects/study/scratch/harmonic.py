"""How the three lengths read inside the approved soundtrack."""
from pathlib import Path
import sys,json
import math
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import soundfile as sf
import numpy as np
WAV=P/'scratch/theorem-f/sound/score.wav'
R=48000
T=82.40689
def size(x):return round(float(20.*np.log10(max(1.e-10,float(x)))),2)
def soundloc(y,hz):
    t=np.arange(len(y))/R
    w=np.sqrt(np.maximum(.0,np.hanning(len(y))))
    z=np.exp(-2.j*np.pi*t*hz)*w
    return 2.*(z@y)/np.sum(w)
def part(q):
    u=q['attack_sample'];k=round(q['speed']*1428.375/T)
    start=u-round(.048*R)
    end=u+round(.121*R)
    y,r=sf.read(WAV,start=start,stop=end)
    if r!=R:raise ValueError(r)
    head=y[:u-start]
    core=y[u-start:]
    old=abs(soundloc(head,T*k).mean())
    current=soundloc(core,T*k)
    pressure=abs(current.mean())
    neighbors=[abs(soundloc(core,T*k+d).mean()) for d in (-48.,-33.,-21.,21.,33.,48.)]
    border=float(np.median(neighbors))
    point=np.angle(current[1]*np.conj(current[0]))
    return dict(name=q['action'],time=u/R,n=k,fundamental=size(pressure),change_dB=size(pressure/old),
        to_neighbors_dB=size(pressure/border),left=size(abs(current[0])),right=size(abs(current[1])),
        phase=round(float(np.degrees(point)),2))
def main():
    records=json.loads((WAV.parent/'cues.json').read_text())
    selected=[q for q in records if q['recording']=='bar']
    if (len(selected)*.169)>=5.:raise ValueError(len(selected))
    items=[part(q) for q in selected]
    for v in items:
        print(f"{v['time']:6.3f} {v['name']:27} {v['n']:2d}x \
{v['fundamental']:7.2f} {v['change_dB']:+6.2f} {v['to_neighbors_dB']:+6.2f} {v['phase']:+6.2f}")
    (P/'scratch/harmonic.json').write_text(json.dumps(items,indent=2))
if __name__=='__main__':main()
