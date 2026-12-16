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
    local=SRC/(key+'.ogg')
    return local if local.exists() else ROOT.parent/'assets/kenney-interface'/local.name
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
    def music(self,where):
        self.song=extract('EscapeVelocity.mp3',where,self.length,1.,False,None)[:self.n]
        self.song*=envelope(self.n,(.055,.33))[:,None]
        self.notes.append(dict(frame=0,time=0.,source='EscapeVelocity.mp3',trim=where,length=self.length,
                         action='Escape Velocity, continuous excerpt'))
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
        intro=env=self.song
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
def prism(m,t):
    def cue(key,when,*args,**kwargs):m.sound(key,t+when,*args,**kwargs)
    cue('park_ambience_wind.wav',.12,'Wind over the snowline',-17.8,trim=12.4,length=3.51,speed=.96,band=(95,8900),fade=(.44,.63),pin=.45)
    cue('switch_007',.094,'Release the sky mask',-8.8,speed=.74,pan=.15)
    cue('scratch_004',.40,'Silver print separates',-12.1,speed=.43,pan=-.30,band=(450,9600))
    cue('glass_003',.56,'First edge catches the sun',-16.5,speed=.71,pan=-.36)
    cue('toggle_004',.735,'Last upper corner opens',-13.7,speed=.78,pan=.39)
    cue('bong_001',1.004,'Plate seats behind the ridge',-11.65,speed=.385)
    cue('park_ambience_wind.wav',2.45,'Lift the exposure planes',-18.9,trim=36.87,length=2.14,speed=1.28,reverse=True,pan=.13,fade=(.47,.38),pin=.67)
    cue('switch_005',2.478,'Pivot the plates',-9.5,speed=.71,pan=.3)
    for k in range(4):
        cue(['click_003','click_002','click_003','click_005'][k],2.65+.043*k,'Sliding leaf '+str(k+1),-12.1-k*.42,speed=.61+k*.058,pan=-.53+.323*k)
    cue('photo.ogg',3.508,'Register the photograph',-9.15,speed=1.)
    cue('bong_001',3.533,'Shutter recoil',-14.4,speed=.43)
    cue('scratch_002',3.864,'Lever releases the light',-13.45,speed=.467,reverse=True)
    cue('switch_006',4.038,'Divide the channels',-14.1,speed=.5)
    for k in range(3):
        cue('select_002',4.109+.1236*k,['Red peak','Green peak','Blue peak'][k],-11.21+k*.1,speed=.78+.125*k,pan=-.69+.69*k)
    cue('park_ambience_river.wav',5.38,'The three currents converge',-19.4,trim=62.81,length=2.96,speed=1.75,fade=(.44,.49),pin=.78,band=(290,13000))
    cue('maximize_006',5.557,'Rotate the exposure samples',-14.43,speed=1.025,pan=.31)
    cue('scratch_005',5.902,'Draw the profile',-15.6,speed=.76,pan=-.18)
    cue('toggle_001',6.024,'Histogram locks',-10.995,speed=.754,pan=.04)
    cue('switch_002',7.035,'Mask control comes into focus',-11.25,speed=.859,pan=-.29)
    cue('click_001',7.497,'Sky selected',-10.02,speed=.663,pan=.18)
    cue('glass_003',5.239,'Break the photographic plane',-16.62,trim=.003,speed=1.146,pan=-.12,reverse=True)
    cue('glass_003',5.373,'Light reaches the display edge',-18.83,speed=.865,pan=.41)
    m.hold(t+.341,.39,-1.23,.118)
    m.hold(t+2.457,.351,-1.74,.117)
    m.hold(t+3.263,.328,-8.6,.119)
    m.hold(t+4.05,.389,-2.15,.095)
    m.hold(t+5.366,.687,-2.2,.146)
    m.hold(t+7.008,.105,-1.92,.109)
    m.hold(t+7.453,.141,-1.51,.121)
if __name__=='__main__':
    m=Mix(8.5);m.music(202.)
    prism(m,0.)
    print('sfx',meter(m.sfx),'mus',meter(m.song))
    m.write('prism-b')
