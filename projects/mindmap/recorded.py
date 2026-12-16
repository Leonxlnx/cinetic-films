"""The contact of the four real pointer actions, after the signed synthesis.

Kenney's CC0 Tick 002 is the downstroke. Click 001 is the release. Both
sit on the original contact and rebound frames, recorded after the
synthesizer and dynamics pass so they cannot move any neighboring note.
"""
from pathlib import Path
from functools import lru_cache
import hashlib,math
from space import PROJECTS,FIRST,BEAT,RATE
import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

ROOT=PROJECTS/'assets'/'kenney-interface'
TITLE='Interface Sounds 1.0'
SOURCE='https://opengameart.org/content/interface-sounds'
CREDIT='Kenney, Interface Sounds 1.0 (CC0 1.0) · Tick 002 and Click 001. Resampled, mixed and panned.'
HITS=(
    ('generate Mind Map',16.74,.94,-.02),
    ('open map',20.497,.89,.1),
    ('expand Mixing light',27.476,1.08,.24),
    ('choose Yellow',32.672,1.13,.225),
)
LAYER=(
    ('press','tick_002.ogg',0.,.132),
    ('release','click_001.ogg',.042,.084),
)
FILES={ROOT/name for kind,name,offset,gain in LAYER}
@lru_cache(maxsize=12)
def prepare(name,speed):
    raw,r=sf.read(ROOT/name,always_2d=True)
    hz=round(r*speed)
    common=math.gcd(RATE,hz)
    z=resample_poly(raw.mean(axis=1),RATE//common,hz//common)[:round(.08*RATE)]
    z[:5]*=.5-.5*np.cos(np.linspace(0,np.pi,5))
    z[-84:]*=.5+.5*np.cos(np.linspace(0,np.pi,84))
    return z/max(1.e-9,abs(z).max())
def taps():
    for action,b,speed,direction in HITS:
        at=round((FIRST+b*BEAT)*RATE)
        for kind,name,offset,gain in LAYER:
            x=prepare(name,speed)
            pan=direction if kind=='press' else -.43*direction
            y=gain*x[:,None]*np.sqrt([1.-pan,1.+pan])
            n=at+round(offset*RATE)
            info=dict(action=action,gesture=kind,recording=name,artist='Kenney',
              collection=TITLE,license='CC0 1.0',source=SOURCE,
              sha256=hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),
              sample=n,frame=round(n/800),peak_sample=n+int(np.argmax(np.abs(x))),
              beat=round((n/RATE-FIRST)/BEAT,6),duration_samples=len(y),
              rate=RATE,speed=speed,gain=gain,pan=round(pan,5))
            yield info,y
def apply(data,events):
    contacts={row['name']:row['sample'] for row in events}
    report=[]
    for info,y in taps():
        n=info['sample']
        if n>=len(data):continue
        if info['gesture']=='press' and contacts.get(info['action'])!=n:
            raise ValueError(f"Pointer timing changed for {info['action']}")
        stop=min(len(data),n+len(y))
        data[n:stop]+=y[:stop-n]
        if abs(data[n:stop]).max()>=.80:
            raise ValueError('Check interface recording level')
        report.append(info)
    return report

