"""Musical edit. Original, unretimed phrases aligned to their measured note grid."""
from base import *
from audition import capture
from scoremap import SRC,BAR,BEAT
from scipy import signal
import soundfile as sf
import numpy as np
RATE=48000
LEN=45*RATE
START=.5*BEAT
def beat(n):return START+n*BEAT
def frame(n):return round(60*beat(n))
def bar(n):return beat(n*4)
def ramp(t,l,r):return np.clip((t-l)/(r-l),0.,1.)
def ease(t,l,r):
    a=ramp(t,l,r)
    return a*a*(3.-2.*a)
def duck(t,l,r,before=.26,after=.42):return ease(t,l-before,l)*(1.-ease(t,r,r+after))
def grid(listing):
    t=np.arange(LEN)/RATE
    o=np.zeros((LEN,2),'f4')
    start0,span0=listing[0][0],listing[0][1]
    here=START
    receipts=[]
    for i,(start,span,volume,fade,ring)in enumerate(listing):
        start2=here+span*BEAT if i+1<len(listing)else 45.
        # All overlap and release times are in destination seconds.
        a=round(RATE*(here-fade))if i else 0
        b=round(RATE*(start2+ring))if i+1<len(listing)else LEN
        offset=round((start*BAR-here)*RATE)
        first=(a+offset)/RATE
        samples=capture(SRC,first,(b-a)/RATE+.003,RATE)[:b-a]
        if len(samples)<b-a:samples=np.pad(samples,((0,b-a-len(samples)),(0,0)))
        v=t[a:b]
        shape=np.ones(len(samples),'f4')
        if i:shape*=ease(v,here-fade,here-.006)
        if i+1<len(listing):
            incoming=listing[i+1][3]
            # Clear low transients of a branch just ahead of a different beat.
            shape*=1.-ease(v,start2-max(.024,incoming*.7),start2+ring)
            if ring>.044:
                clear=1.-ease(v,start2-.053,start2-.007)
                shape*=.25+.75*clear
        gain=float(10**(volume/20.))
        o[a:b]+=samples*(gain*shape[:,None])
        receipts.append(dict(index=i,in_bar=start,out_beat=start*4+span,source=first,output=a/RATE,duration=(b-a)/RATE,offset_samples=offset,destination=here,trim_db=volume,in_sec=fade,ring_sec=ring))
        here=start2
    o*=ease(t,.0,.012)[:,None]
    o*=ease(t,44.82,44.39)[:,None]
    return o,receipts

ARRANGEMENTS={
    'a':[(24,48,-.4,.0,.036),(102,8,-.4,.042,.07),(130,28,.0,.067,.0)],
    'b':[(24,32,-.4,.0,.029),(96,24,-.63,.028,.14),(130,28,.0,.1,.0)],
    'c':[(24,44,-.4,.0,.024),(102,12,-.6,.037,.14),(130,28,.0,.119,.0)]
}
def listens(key,spans,out):
    for i,(start,end)in enumerate(spans):
        y=out[round(RATE*start):round(RATE*end)].copy()
        n=200
        y[:n]*=np.linspace(.0,1.,n)[:,None]
        y[-n:]*=np.linspace(1.,.0,n)[:,None]
        y=signal.resample_poly(y.mean(axis=1),1,3)
        sf.write(SEE/(key+str(i)+'.wav'),y,16000)
def make(label):
    output,receipts=grid(ARRANGEMENTS[label])
    sf.write(CACHE/('music-'+label+'.wav'),output,RATE,subtype='FLOAT')
    save(CACHE/('music-'+label+'.json'),receipts)
    return output
if __name__=='__main__':
    for label in ('a','b','c'):
        room()
        output=make(label)
        print(label,np.max(abs(output)),np.mean(output**2)**.5,flush=True)
        spans=[(17.42,24.78),(24.14,34.65),(35.,45.)]
        listens('cut'+label,spans,output)
