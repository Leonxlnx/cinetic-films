"""Short mono sketches to choose the shape of the paired note attacks.

This uses a local copy of the already mixed PCM as a listening sketch only.
Nominal tonal notes are removed to estimate masking. Noise, compression, and
any other sound stay in the local remainder. Always audition the exact mix
if implementing a change to the actual stems.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import duo as d
import pitch,motif
from space import *
from scipy import signal
from scipy.io import wavfile

BUS=10.**(4.62/20.)
NOTES=(246.94165,369.99442,493.8833)
RANGES=(
 ('leaves',29.08,30.88),('answer',41.325,42.894),('stems',54.396,55.972),
 ('question',.62,2.34),('cells',5.09,7.16))
def note(item):
    name,b,k,level,length,pan=item
    freq=NOTES[k]*(2.**(1./12.) if b>=48. else 1.)
    t=d.clock(length)
    p=d.phase(t-.003*np.exp(-124*t)+.0001*np.sin(24*t),freq)
    z=np.sin(p)
    if k==0:z+=.294*np.sin(2*p)*np.exp(-7*t)+.109*np.sin(2.98*p)*np.exp(-11*t)
    else:z+=.18*np.sin(2.043*p)*np.exp(-8*t)+.254*np.sin(3.017*p)*np.exp(-31*t)
    env=(1.-np.exp(-890*t))*np.exp(-5.4*t/length)*d.hull(t,length,length-.09)
    carrier=z*env
    add=motif.voiced(carrier,b,k)-carrier
    gain=BUS*level*.5*(math.sqrt(1.-pan)+math.sqrt(1.+pan))
    return gain*carrier,gain*add,freq
def reveal(pcm,tones):
    # A short bell of space around each note, calculated from the original
    # remainder and applied once per band even when the attacks overlap.
    t=np.arange(len(pcm))/RATE
    all_masks={}
    for i,freq in tones:
        u=t-i/RATE
        mask=d.smooth(u,-.049,-.003)*d.smooth(u,.161,.037)
        for k,amount in [(1,.428),(2,.188),(3,.13)]:
            f=round(k*freq,1)
            all_masks[f]=np.maximum(mask*amount,all_masks.get(f,0.))
    out=pcm.copy()
    for f,amount in all_masks.items():
        band=signal.butter(1,[f*.871,f*1.14],btype='bandpass',fs=RATE,output='sos')
        core=signal.sosfiltfilt(band,pcm)
        out-=core*amount
    return out
def render(file):
    rate,full=wavfile.read(file,mmap=True)
    assert rate==RATE
    bank=C/'voicings';bank.mkdir(exist_ok=True)
    all_cuts=[]
    guard.budget(C,10)
    for title,a,b in RANGES:
        start=round(d.sec(a)*RATE);stop=round(d.sec(b)*RATE)
        excerpt=full[start:stop].astype('d').mean(axis=1)
        n=len(excerpt);dry=np.zeros(n);louder=dry.copy();partials=dry.copy();targets=[]
        for item in pitch.KEYS:
            hit=item[1]
            if not a<=hit<b:continue
            sig,ping,freq=note(item)
            i=round(d.sec(hit)*RATE)-start
            size=min(len(sig),n-i)
            gain=10.**(motif.EXPOSE.get(hit,0.)/20.)
            dry[i:i+size]+=sig[:size]
            louder[i:i+size]+=gain*sig[:size]
            partials[i:i+size]+=gain*ping[:size]
            targets.append((i,freq))
        bed=excerpt-dry
        notch=reveal(bed,targets)
        sketches=(excerpt,bed+louder,notch+dry,notch+dry+(louder-dry)*.59+.87*partials)
        hard=signal.butter(2,[260.,6500.],fs=RATE,btype='bandpass',output='sos')
        files=[]
        for i,row in enumerate(sketches):
            x=signal.sosfilt(hard,row)
            if i==0:level=np.std(x)
            x*=level/np.std(x)
            ramp=np.linspace(0.,1.,960)
            x[:960]*=ramp;x[-960:]*=ramp[::-1]
            files.extend([x,np.zeros(round(.155*RATE))])
        all_cuts.append(files)
        d.save(bank/(title+'.wav'),np.concatenate(files))
        print(title,'loudest source',round(d.db(np.max(abs(full[start:stop]))),2),
              'phone changes',[round(d.db(np.std(x-excerpt)/(np.std(excerpt)+1e-8)),2) for x in sketches[1:]],flush=True)
if __name__=='__main__':render(C/'release'/'score.wav')
