"""Small-speaker audition of the three overlapping note pairs.

All candidates share the exact D arrangement, musical tempo, random seed
and 62 shutter attacks. Changes to gain and partials only affect the specific
events in the tables. These tests are separate from the signed master.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import duo as d
from space import *
from scipy.io import wavfile

EXPOSE={
    2.410:-1.45,6.50:1.04,
    29.813:2.28,29.840:2.19,29.952:1.83,29.979:2.65,30.091:1.84,30.118:2.61,
    42.272:.87,55.367:1.06,
}
PITCH={
    1.25:0,1.75:1,5.50:0,6.50:1,
    29.813:0,29.840:1,29.952:1,29.979:2,30.091:2,30.118:0,
    41.719:0,42.272:1,54.895:0,55.367:1,
}
def voiced(x,b,k):
    t=np.arange(len(x),dtype='f')/RATE
    freq=(246.94165,369.99442,493.8833)[k]
    if b>=48.:freq*=2.**(1./12.)
    p=2.*np.pi*t*freq
    # Red is rounded, green has a narrow high partial and blue is short.
    if k==0:ring=.247*np.sin(3.*p+.817)+.085*np.sin(6.7*p+.428)
    elif k==1:ring=.229*np.sin(4.022*p+.78)+.17*np.sin(3.*p+.203)
    else:ring=.161*np.sin(2.98*p+.914)+.152*np.sin(5.36*p+.211)
    return x+ring*(1.-np.exp(-1126.*t))*np.exp(-(26.+12.*k)*t)
class Study(d.Chorus):
    leaf_accent=False  # These sketches begin with the original 540p score.
    def __init__(self,n,mode):
        super().__init__(n,48.)
        self.choice=mode
    def put(self,b,x,level,pan=0.,what=None,offset=0):
        k=round(b,3)
        if self.choice>0:
            level*=10.**(EXPOSE.get(k,0.)/20.)
            if self.choice==2 and k in PITCH:x=voiced(x,b,PITCH[k])
        return super().put(b,x,level,pan,what,offset)
def render(folder):
    n=2730*800
    bed=d.bed(n,'D')*d.volume(n,'D')[:,None]
    pieces=[(.35,2.77),(3.74,5.14),(20.38,21.98),(29.12,30.62),(38.4,39.67)]
    candidates=[]
    for take in (0,1,2):
        fx=Study(n,take).cut()
        if take==0:timing=fx.tally
        assert fx.tally==timing
        mix,ride=d.master(bed+fx.x,d.MASTER_GAIN,n)
        wavfile.write(folder/f'mix-{take}.wav',RATE,mix.astype('f'))
        # A repeatable band-limited mono selection for quick comparison.
        sos=d.signal.butter(2,[186.,7100.],fs=RATE,btype='bandpass',output='sos')
        mobile=d.signal.sosfilt(sos,mix.mean(axis=1))
        clips=[]
        for a,b in pieces:
            x=mobile[round(a*RATE):round(b*RATE)].copy()
            ramp=np.linspace(0.,1.,480)
            x[:480]*=ramp;x[-480:]*=ramp[::-1]
            clips.append(x);clips.append(np.zeros(round(.133*RATE)))
        candidates.append(clips)
        mobile=np.concatenate(clips)
        d.save(folder/f'phone-{take}.wav',mobile)
    interleaved=[]
    for j in range(len(pieces)):
        for row in candidates:interleaved.extend(row[2*j:2*j+2])
        interleaved.append(np.zeros(round(.55*RATE)))
    d.save(folder/'comparison.wav',np.concatenate(interleaved))
if __name__=='__main__':
    folder=C/'motif'
    folder.mkdir(exist_ok=True)
    guard.budget(folder,10)
    render(folder)
