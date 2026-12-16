"""A single sounding line for the source program.
The string's excitation is the short room envelope of the same four wood takes
we use for the letters. Delayed arrivals and reflections meet along a ruled line.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from ink import *
import numpy as np
import positions


@lru_cache(1)
def room():
    import soundfile as sf
    with sf.SoundFile(str(ROOT/"audio"/"sticks.mp3")) as f:
        sr=f.samplerate
        x=f.read(dtype="float32",always_2d=True).mean(axis=1)
    out=[]
    for j in range(4):
        n=round(j*.5*sr)
        raw=x[n:n+round(sr*.301)]
        edge=int(np.nonzero(abs(raw)>.12)[0][0])
        p=raw[edge:]
        ms=np.array([(z.dot(z)/len(z))**.5 for z in np.array_split(p,96)])
        y=(ms/(1e-8+ms.max()))**.33
        y=np.convolve(np.pad(y,(3,3),mode="edge"),[.04,.10,.19,.34,.19,.10,.04],"valid")
        y/=y.max()
        # Smooth attack at the head avoids a moving discontinuity.
        pulse=np.r_[0,.18,.43,.70,.90,y,np.zeros(23)]
        filt=np.exp(-((np.arange(-6,7)/3.65)**2))
        amp=np.convolve(pulse,filt/filt.sum(),"same")
        out.append(amp/amp.max())
    return out


def propagate(u,t,second):
    motion=np.zeros_like(u)
    energy=np.zeros_like(u)
    for j in range(6):
        f,key,source,speed=positions.stroke(int(second),j)
        if t<f or t>f+82:continue
        mood=room()[source]
        for x,g in ((key,1),(-key,-.48),(2-key,-.48)):
            age=(t-f)-np.abs(u-x)*19.5
            onset=np.interp(age*2.52*speed,np.arange(len(mood)),mood,left=0,right=0)
            sustain=np.exp(-np.maximum(age,0)/23)
            strength=onset*.6+sustain*np.minimum(1,np.maximum(0,age/7))*.40
            sign=1 if (j//3+j)%2==0 else -1
            shape=sign*np.sin(.195*age)*strength
            motion+=g*shape
            energy+=abs(g)*strength**2
    gate=np.sin(PI*u)**.67
    return np.tanh(motion*.92)*gate,(1-np.exp(-energy*1.52))*gate


def tone(c,x,y,u,t,second=False,option="fresh"):
    if u<.01 or c.quickReject(skia.Rect.MakeLTRB(x-4,y-185,x+782,y+185)):return
    q=np.linspace(0,1,276)
    m,e=propagate(q,t,second)
    m*=u
    e*=u
    if option in ("vellum","enamel","wire","lake","fresh","print","cloth","satin"):
        from wirelight import surface
        return surface(c,x,y,u,t,second,option,q,m,e)
    if option=="line":
        center=y-153*m
        height=2.1+49*e
    elif option=="chord":
        center=y-235*m
        height=2.3+12*e+3.5*np.abs(m)
    elif option=="fold":
        center=y-95*m
        height=2.3+113*e
    else:raise ValueError(option)
    axial=x+777*q
    top=tuple(zip(axial,center-height))
    bottom=tuple(zip(axial[::-1],(center+height)[::-1]))
    curve=path(top+bottom)
    c.save()
    if u<.999:clip(c,x,0,x+u*779,H)
    paint=linear((0,y-140),(0,y+128),[(0,0xFF9690),(.46,RED),(.95,0xE12F33),(1,0xBB292D)])
    c.drawPath(curve,paint)
    if option=="fold":
        creases=tuple(zip(axial[::-1],(center+.28*height*np.sin(q*7+t*.036))[::-1]))
        c.drawPath(path(top+creases),linear((x,y),(x+772,y),[(0,0xFF564D),(.35,0xFF8F89),(.7,0xFF5757),(1,0xF5494A)]))
    c.restore()
