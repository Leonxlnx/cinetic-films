"""Locate short attacks inside the direct edited recordings.

Relative to the marked point inside the source. These are isolated
measurements before mixing. They are separate from decoded AAC matching.
"""
from pathlib import Path
import math,sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import numpy as np
from scipy.ndimage import uniform_filter1d
from foley import parts,prepare,SR

def check(c):
    dry,contact=prepare(c)
    mono=dry.mean(axis=1)
    window=round(.00198*SR)
    impulse=mono[1:]-.91*mono[:-1]
    central=uniform_filter1d(mono**2,window,mode='constant')
    bright=uniform_filter1d(impulse**2,window,mode='constant')
    strength=.49*central[:-1]/max(1e-10,float(central.max()))+.51*bright/max(1e-10,float(bright.max()))
    discrete=c.source in (1740,1731,1384)
    start=max(0,contact-round((.034 if discrete else .095)*SR))
    end=min(len(strength),contact+round((.037 if discrete else .095)*SR))
    block=strength[start:end]
    hot=int(block.argmax())
    center=round(.00016*SR)
    above=np.where(block>.12*block.max(),1,0).astype(np.float32)
    engaged=uniform_filter1d(above,center,mode='constant')>.74
    attack=int(np.argmax(engaged))
    ms=lambda x:round((start+x-contact)*1000/SR,3)
    return dict(frame=c.f,clip=c.source,sharp=discrete,
                attack_ms=ms(attack),strongest_local_ms=ms(hot),
                level_at_marker=float(round(10*math.log10(max(1.e-9,float(strength[contact]/block.max()))),3)))

def main():
    guard.budget(P,10)
    data=[check(c) for c in parts() if c.action and c.source in (1740,1731,1384)]
    (P/'review'/'dry-contacts.json').write_text(json.dumps(data,indent=2))
    print('Isolated measurements only. Milliseconds after each cut marker.')
    for d in data:
        if not d['sharp']:continue
        print(f"{d['frame']:4d}  {d['clip']}  attack {d['attack_ms']:7.2f}  local peak {d['strongest_local_ms']:7.2f} ms  marker {d['level_at_marker']:6.1f} dB")
if __name__=='__main__':main()
