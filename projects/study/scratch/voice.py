"""Measure the sound of one length. No score, timing or compression here."""
from pathlib import Path
import math,json,sys
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from tones import *
def loudness(hz,y):
    # Local quadrature around the sounding harmonic. Four periods of
    # zero padding would already allow a stable three-point fit.
    duration=len(y)/RATE
    step=RATE/2**18
    start=round(hz*.65/step)
    end=round(hz*1.35/step)
    gain=np.abs(np.fft.rfft(np.hanning(len(y))*y,n=2**18))
    idx=start+gain[start:end].argmax()
    a,b,c=np.log(np.maximum(1e-8,gain[idx-1:idx+2]))
    peak=idx+.5*(a-c)/(a-2.*b+c)
    return (peak*step).item(),float(gain[idx]/gain[5:].max())
def envelope(x,nominal):
    # The first sample louder than 15 percent of the loudest 1 ms
    # block is a conservative proxy for audible attack onset.
    y=np.abs(x.mean(axis=1))
    u=ndimage.uniform_filter1d(y,size=at(.001))
    active=np.where(u>u.max()*.15)[0]
    idx=int(y.argmax())
    j=int(np.sum(y*y)*.0)
    front=int(active.min()) if len(active) else 0
    peak=int(u.argmax())
    med=int(np.searchsorted(np.cumsum(y*y),(y*y).sum()*.5))
    return dict(onset_ms=round((front-nominal)*1e3/RATE,3),
            peak_ms=round((idx-nominal)*1e3/RATE,3),body_ms=round((peak-nominal)*1e3/RATE,3),
            median_ms=round((med-nominal)*1e3/RATE,3))
def proof():
    hits={}
    pitches=[]
    for octave in [1,2]:
        for k in [3,4,5]:
            guard.budget(PROJECT)
            target=k*octave*ROOT
            speed=target/HIT
            x,nominal=sample('bar',[0.,.142],.0077,speed,-29.,.02,(72.,9000.),(.003,.17),False)
            y=x.mean(axis=1)
            first=nominal+round(at(.007)/speed)
            stop=min(len(y),nominal+round(at(.095)/speed))
            hz,strength=loudness(target,y[first:stop])
            lower,ratio=loudness(target,y[nominal:nominal+round(at(.037)/speed)])
            temper=1200*math.log2(hz/target)
            data={'units':k,'octave':octave,'target':round(target,3),'measured':round(hz,3),
                  'early':round(lower,3),'relative':round(strength,3),'cents':round(temper,3),
                  **envelope(x,nominal)}
            pitches.append(data)
            print(data,flush=True)
    for label,key,trim,attack,speed,taper in [
         ('Ink','block',(.117,.488),.163,.75,(.007,.17)),
         ('Landing','block',(.129,.358),.162,.789,(.01,.108)),
         ('Diagonal','block',(.118,.515),.161,.624,(.018,.151)),
         ('Read','chalk',(.012,.133),.031,1.22,(.004,.036)),
         ('Rule','ui/tick_002',(0.,.0231),.00059,.82,(.00014,.006)),
         ('Choose','ui/select_002',(0.,.0429),.0022,.781,(.00014,.009)),
         ('Send','ui/click_001',(0.,.096),.00093,1.31,(.00014,.019)),
         ('Short key','ui/click_004',(0.,.0099),.00032,1.05,(.00014,.00268))]:
        guard.budget(PROJECT)
        x,nominal=sample(key,trim,attack,speed,-29.,.02,(72.,9000.),taper,False)
        hits[label]=envelope(x,nominal)
        print(label,hits[label],flush=True)
    values={'bar':pitches,'hits':hits,
            'ink':{'time':ASSEMBLY+INK_CENTER,'frame':(ASSEMBLY+INK_CENTER)*FPS}}
    (HERE/'scratch'/'bar-tuning.json').write_text(json.dumps(values,indent=2))
    print(values['ink'])
if __name__=='__main__':proof()
