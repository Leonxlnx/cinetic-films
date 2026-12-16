"""Check stereo fold-down, dynamic range and the highest peaks against the picture."""
import reels as r
from pathlib import Path
import math,sys
import numpy as np
import soundfile as sf
from timing import N,FPS
def db(x):
    return 20.*np.log10(np.maximum(1.e-9,x))
def stats(x):
    # Compare mono after summation against the power in the two channels.
    x=np.asarray(x,'f4')
    rms=np.sqrt(np.mean(np.square(x),axis=0))
    left,right=x.T
    mono=np.sqrt(np.mean(np.square((left+right)*.5)))
    stereo=np.sqrt(np.mean(rms*rms))
    return dict(rms_db=round(float(db(stereo)),3),balance_db=round(float(db(rms[0])-db(rms[1])),3),
       mono_loss_db=round(float(db(stereo)-db(mono)),3),crest_db=round(float(db(np.abs(x).max())-db(stereo)),3))
def adjacent(cues,f):
    return [c['action'] for c in cues if abs(c['frame']-f)<=2]
def report(log):
    y,hz=sf.read(r.D/'out'/log['file'],dtype='float32')
    if hz!=r.RATE or len(y)!=N*r.SAMPLES:raise ValueError('Production clock mismatch.')
    cues=r.read(r.D/'out'/log['cues'])
    # Use short peak pairs to find percussion that may tax the mobile range.
    amplitude=np.abs(y.reshape(N,-1)).max(axis=1)
    hot=[f for f in np.flatnonzero(amplitude>.73) if amplitude[f]>=amplitude[max(0,f-14):f+15].max()]
    points=[]
    for f in hot:
        s=stats(y[max(0,f-2)*r.SAMPLES:(f+3)*r.SAMPLES])
        points.append(dict(frame=int(f),peak_db=round(float(db(amplitude[f])),4),
                  actions=adjacent(cues,f),**s))
    parts={}
    for title,l,h in zip(r.NAMES,r.TAKES,r.TAKES[1:]):
        p=y[l*r.SAMPLES:h*r.SAMPLES]
        parts[title]=stats(p)
    return dict(sha256=log['sha256'],overall=stats(y),sections=parts,peaks=points)
def inspect():
    log=r.validate_mix()
    q=report(log)
    dst=r.D/'cache'/(Path(log['file']).stem+'-balance.json')
    r.dump(dst,q)
    print(q['overall'],flush=True)
    for k,item in q['sections'].items():print(k,item)
    for p in sorted(q['peaks'],key=lambda x:-x['crest_db'])[:8]:
        print(p['frame'],p['peak_db'],p['crest_db'],p['actions'])
if __name__=='__main__':inspect()
