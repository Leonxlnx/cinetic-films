"""Production edit. All audible material starts with the credited recordings."""
from device import *
from scipy import signal,ndimage
from fractions import Fraction
import soundfile as sf
import subprocess as sp
SR=48000
TICK=800
def at(seconds):return round(SR*seconds)
def linear(db):return 10.**(db*.05)
def dbfs(y):return 20.*log10(max(float(np.max(abs(y))),1.e-9))
def meter(x):
    cmd=['ffmpeg','-nostdin','-v','info','-threads','1','-filter_threads','1','-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    s=sp.run(cmd,check=True,input=np.ascontiguousarray(x,'f4').tobytes(),capture_output=True).stderr.decode('utf8','replace')
    return float(re.findall(r'I:\s+(-?[.0-9]+) LUFS',s)[-1]),float(re.findall(r'Peak:\s+(-?[.0-9]+) dBFS',s)[-1])
def src(key):
    if '.' in key:return SRC/key
    return ROOT.parent/'assets/kenney-interface'/(key+'.ogg')
def extract(key,trim,length,speed,reverse,band):
    with sf.SoundFile(src(key)) as f:
        rate=f.samplerate
        f.seek(round(trim*rate))
        x=f.read(-1 if length is None else round(length*rate),always_2d=True,dtype='float32')
    if x.shape[1]==1:x=np.repeat(x,2,axis=1)
    if rate!=SR or speed!=1.:
        fac=Fraction(SR/float(rate*speed)).limit_denominator(600)
        x=signal.resample_poly(x,fac.numerator,fac.denominator,axis=0).astype('f4')
    if reverse:x=x[::-1].copy()
    if band:
        lo,hi=band
        if lo:
            x=signal.sosfilt(signal.butter(2,lo,'highpass',fs=SR,output='sos'),x,axis=0).astype('f4')
        if hi:
            x=signal.sosfilt(signal.butter(3,hi,'lowpass',fs=SR,output='sos'),x,axis=0).astype('f4')
    return x
def envelope(n,fade):
    y=np.ones(n,'f4')
    for reverse,dur in enumerate(fade):
        m=min(at(dur),n)
        if not m:continue
        slope=np.sin(np.linspace(0,pi/2,m,dtype='f4'))**2
        if reverse:y[-m:]*=slope[::-1]
        else:y[:m]*=slope
    return y
def limit(x,target=-2.24):
    top=linear(target)
    peak=np.max(abs(x),1)
    window=ndimage.maximum_filter1d(peak,421)
    g=np.minimum(top/np.maximum(window,.00001),1.)
    # Instant attenuation, a 65 ms release and a symmetric 3 ms shoulder.
    # A monotonic exponential tail follows every demand for headroom.
    delayed=np.zeros_like(g)
    v=1.
    for j in range(0,len(g),64):
        w=float(np.min(g[j:j+64]))
        v=min(w,1.-(1.-v)*.9797)
        delayed[j:j+64]=v
    delayed=ndimage.uniform_filter1d(ndimage.uniform_filter1d(delayed,89),75)
    return x*delayed[:,None],delayed
class Mix:
    def __init__(self,length):
        self.length=length
        self.n=at(length)
        self.sfx=np.zeros((self.n,2),'f4')
        self.notes=[]
        self.song=None
    def music(self,where=165.16,key='Wallpaper.mp3',fade=(.018,.33)):
        self.song=extract(key,where,self.length,1.,False,None)[:self.n]
        self.song*=envelope(self.n,fade)[:,None]
        self.notes.append(dict(frame=0,time=0.,source=key,trim=where,length=self.length,
                         action=Path(key).stem+' musical excerpt'))
    def sound(self,key,event,description,level,trim=0.,length=None,speed=1.,pan=0.,reverse=False,band=None,fade=(.0003,.012),pin=None):
        x=extract(key,trim,length,speed,reverse,band)
        x*=envelope(len(x),fade)[:,None]
        if pin is None:pin=float(np.argmax(np.max(abs(x),1)))/SR
        start=at(event)-at(pin)
        x*=np.sqrt(np.array([[1.-pan,1.+pan]],'f4'))
        shift=level-dbfs(x)
        x*=linear(shift)
        i=max(-start,0);j=min(len(x),self.n-start)
        if j<=i:return
        self.sfx[start+i:start+j]+=x[i:j]
        self.notes.append(dict(frame=round(event*60.),time=event,action=description,source=key,trim=trim,
              length=length,speed=speed,pan=pan,reverse=reverse,band=band,fade=fade,pin=pin,
              start_sample=start,source_gain_db=round(shift,5)))
    def hold(self,start,duration,amount,feather=.03):
        a=max(0,at(start-feather));b=min(self.n,at(start+duration+feather))
        if b<=a:return
        y=envelope(b-a,(feather,feather))
        self.song[a:b]*=(1.-y[:,None]*(1.-linear(amount)))
    def write(self,tag):
        # The score's musical changes and original speed remain intact.
        raw=self.song+self.sfx
        loud,peak=meter(raw)
        gain=-14.4-loud
        out,g=limit(raw*linear(gain))
        loud,peak=meter(out)
        if abs(loud+14.4)>.32:
            gain+=-14.4-loud
            out,g=limit(raw*linear(gain))
            loud,peak=meter(out)
        print(tag,'at',loud,'LUFS;',peak,'dBTP, limiter min',round(float(g.min()),3),flush=True)
        sf.write(str(ROOT/(tag+'.wav')),out,SR,subtype='PCM_24')
        self.notes.sort(key=lambda d:d['frame'])
        (ROOT/(tag+'-cues.json')).write_text(json.dumps(self.notes,indent=2),'utf8')
        (ROOT/(tag+'-levels.json')).write_text(json.dumps(dict(gain=gain,loud=loud,peak=peak,minimum_gain=float(g.min())),indent=2),'utf8')
        return out
