"""The three optical contacts are 98 ms apart. Test six paired voices.

The same count and spacing of random samples is kept in every candidate.
Match the first candidate bit for bit with the accepted digital proof. The
full test is independent of the later flute edit and trims off the fade.
"""
from pathlib import Path
import math,sys,time
sys.path.insert(0,str(Path(__file__).parents[1]))
import duo as d
from space import *
from scipy import signal
from scipy.io import wavfile

KEYS={29.813:(0,0),29.840:(1,1),29.952:(1,0),29.979:(2,1),30.091:(2,0),30.118:(0,1)}
def tone(x,b,mode):
    k,alt=KEYS[round(b,3)]
    gain=1. if mode==0 else (1.262 if not alt else 1.301)
    if mode<2:return x*gain
    t=np.arange(len(x),dtype='d')/RATE
    freq=(246.94165,369.99442,493.8833)[k]
    p=d.phase(t-.003*np.exp(-124*t)+.0001*np.sin(24*t),freq)
    attack=.5-.5*np.cos(np.minimum(1.,t/.00131)*np.pi)
    # Each note gets one higher, quick-decaying partial. The octave pair
    # should stay distinguishable through the guitar even in a mono fold.
    gloss=(np.sin(p*(3.92,4.76,3.54)[k]+.197)+.52*np.sin(p*(7.11,7.63,6.37)[k]+.377))
    pulse=attack*gloss*np.exp(-68.*t)
    if mode==2:return 1.58*x*np.exp(-10.8*t)+.424*pulse
    if mode==3:return 1.416*x*np.exp(-4.83*t)+.27*pulse
    if mode==4:
        # A harder first 12 ms for the ear to separate consecutive pairings.
        return gain*x+.322*pulse
    raise ValueError(mode)
class Articulation(d.Chorus):
    leaf_accent=False  # These sketches begin with the original 540p score.
    def __init__(self,n,mode):
        super().__init__(n,48.)
        self.mode=mode
    def put(self,b,x,level,pan=0.,what=None,offset=0):
        if round(b,3) in KEYS:x=tone(x,b,self.mode)
        return super().put(b,x,level,pan,what,offset)
def run():
    t0=time.process_time()
    root=C/'voicings';root.mkdir(exist_ok=True)
    guard.budget(root,10)
    path=C/'release'/'score.wav'
    sr,proof=wavfile.read(path,mmap=True)
    assert sr==RATE
    n=frame(32.78)*800
    bed=d.bed(n,'D')*d.volume(n,'D')[:,None]
    l=round(d.sec(28.46)*RATE);r=round(d.sec(31.52)*RATE)
    left=round(d.sec(29.15)*RATE)-l;right=round(d.sec(30.93)*RATE)-l
    mono=[];total=[]
    for mode in range(5):
        fx=Articulation(n,mode).cut()
        if mode==0:
            timing=fx.tally
            anchors=[e[0] for e in fx.events]
        assert timing==fx.tally and anchors==[e[0] for e in fx.events]
        # Include the 733-sample limiting aperture plus both fades outside
        # the selected material, then remove the monitoring padding.
        s=bed[l-3072:r+24576]+fx.x[l-3072:r+24576]
        out,_=d.master(s,d.MASTER_GAIN,len(s))
        clip=out[3072:3072+r-l]
        if mode==0:
            err=np.max(abs(clip-proof[l:r]))
            print('Reference absolute error',err,flush=True)
            assert err<1.e-6
        else:assert np.max(abs(clip[:left]-proof[l:l+left]))<1.e-6
        truepeak=20.*math.log10(np.max(abs(signal.resample_poly(clip,4,1,axis=0))))
        mobile=signal.sosfilt(signal.butter(2,[245.,6350.],fs=RATE,btype='bandpass',output='sos'),clip.mean(axis=1))
        mobile=mobile[left:right].copy()
        if mode==0:level=mobile.std()
        mobile*=level/mobile.std()
        fade=np.linspace(0.,1.,960)
        mobile[:960]*=fade;mobile[-960:]*=fade[::-1]
        mono.extend([mobile,np.zeros(round(.133*RATE))])
        stereo=clip[left:right].copy()
        stereo[:960]*=fade[:,None];stereo[-960:]*=fade[::-1,None]
        total.append(stereo)
        d.save(root/f'leaf-{mode}.wav',clip)
        print(mode,'fourfold peak',round(truepeak,3),'dB',flush=True)
    d.save(root/'leaf-phone.wav',np.concatenate(mono))
    d.save(root/'leaf-stereo.wav',np.concatenate(total))
    print('CPU seconds',round(time.process_time()-t0,3))
if __name__=='__main__':run()
