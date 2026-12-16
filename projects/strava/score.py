"""Stem mix and cue sheet for the Stelvio film. Source offsets are in seconds.
Music and effect recordings stay local in audio/. Assembly is reproducible at 48 kHz.
"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from math import *
import numpy as np
import soundfile as sf
from scipy import ndimage,signal
import subprocess as sp
import json,re
import argparse
from functools import lru_cache
R=48000
FPS=60
BPM=132
B=60./BPM
COUNT=98
FRAMES=round(COUNT*FPS*B)
SAMPLES=FRAMES*800
A=ROOT/'audio'
C=ROOT/'cache'
def db(db):return 10.**(db*.05)
def dbfs(x):return round(float(20*np.log10(1e-10+abs(x))),3)
def frames(t):return int(round(t*FPS))
def sec(n):return round(n/R,6)
def env(points,n):
    x,y=zip(*points)
    return np.interp(np.arange(n,dtype='float32')/R,x,y).astype('float32')
def read(src,offset,duration):
    with sf.SoundFile(str(A/src)) as f:
        rate=f.samplerate
        start=max(0,round(offset*rate))
        f.seek(start)
        x=f.read(round(min(duration,120.)*rate),dtype='float32',always_2d=True)
    if x.shape[1]==1:x=np.repeat(x,2,axis=1)
    return x[:,:2],rate
def rateShift(x,original,play=1.):
    if original==R and play==1.:return x
    # Rational resampling. Stopband-set guard avoids foldover on bright spokes.
    ratio=R/(original*play)
    from fractions import Fraction
    s=Fraction(ratio).limit_denominator(600)
    return signal.resample_poly(x,s.numerator,s.denominator,axis=0).astype('float32')
def edges(x,head=.015,tail=.04):
    for d,sign in ((head,1),(tail,-1)):
        n=min(len(x)//2,max(0,round(d*R)))
        if n:x[::sign][:n]*=np.sin(np.linspace(0,pi*.5,n,dtype='float32'))[:,None]**2.
    return x
def tone(x,hp,lp):
    if hp:x=signal.sosfilt(signal.butter(2,hp,btype='highpass',fs=R,output='sos'),x,axis=0)
    if lp:x=signal.sosfilt(signal.butter(2,lp,btype='lowpass',fs=R,output='sos'),x,axis=0)
    return x.astype('float32')
def loudness(path):
    cmd=['ffmpeg','-nostdin','-hide_banner','-v','info','-threads','2','-i',str(path),'-vn','-filter_threads','1','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-']
    raw=sp.run(cmd,stdout=sp.DEVNULL,stderr=sp.PIPE,check=True)
    d=json.loads(re.search(r'\{\s*"input_i".*?\}',raw.stderr.decode('utf8','ignore'),re.S)[0])
    return {k:float(v) for k,v in d.items() if k.startswith('input_')}
class Edit:
    def __init__(self):
        self.stems={n:np.zeros((SAMPLES,2),'float32') for n in ('music','wheel','air','contact','breath','motion')}
        self.cues=[]
        self.ducks=[]
    def place(self,bus,time,x):
        start=round(time*R)
        lo=max(0,start)
        hi=min(SAMPLES,start+len(x))
        if hi>lo:self.stems[bus][lo:hi]+=x[lo-start:hi-start]
    def cue(self,beat,action,bus,clip,start,length,peak,trim=0.,speed=1.,hp=43,lp=14500,fade=(.015,.057),pan=0.,reverse=False,duck=0.,gainshape=None):
        fn=f'fx-{clip}.wav' if isinstance(clip,int) else clip
        x,fs=read(fn,start,length)
        if len(x)==0:raise ValueError((fn,start))
        if reverse:x=x[::-1].copy()
        x=rateShift(x,fs,speed)
        x=tone(x,hp,lp)
        edges(x,*fade)
        x*=db(peak)/max(1e-8,np.abs(x).max())
        if gainshape:x*=env(gainshape,len(x))[:,None]
        if isinstance(pan,tuple):
            v=np.linspace(*pan,len(x),dtype='float32')
        else:v=pan
        x[:,0]*=np.sqrt(1.-v)
        x[:,1]*=np.sqrt(1.+v)
        event=round(beat*B*FPS)/FPS
        at=event-trim/speed
        self.place(bus,at,x)
        if duck:self.ducks.append((event,duck,.07,.17))
        self.cues.append(dict(frame=frames(event),beat=beat,action=action,bus=bus,source=fn,source_s=start,
                          source_duration=length,source_sync_s=trim,source_reverse=reverse,rate=speed,
                          timeline_s=round(at,6),peak_dB=peak,hp_hz=hp,lp_hz=lp,fade_s=fade,pan=pan,duck_dB=duck,
                          gainshape=gainshape))
    def music(self):
        for beat,source_beat,beats,action in [
            (2.,0.,68.,'Music enters under the tyre'),
            (70.,436.,28.,'Final phrase at the summit')]:
            offset=source_beat*B+.002663
            x,fs=read('music-620.mp3',offset,B*beats)
            x=rateShift(x,fs)
            if beat==2.:
                edges(x,.065,.285)
            else:edges(x,.004,.046)
            self.place('music',beat*B,x)
            self.cues.append(dict(frame=frames(beat*B),beat=beat,action=action,bus='music',source='music-620.mp3',
                              source_s=round(offset,6),source_duration=round(beats*B,6),timeline_s=round(beat*B,6)))
        points=[(0,-2.8),(2,-2.8),(4,-1.7),(8,.15),(12,-.75),(16,-1.62),(20,-1.31),(26,-1.8),
            (31,-1.4),(36,-2.6),(39,-2.4),(44,-2.63),(47,-2.8),(49.92,-4.58),(50,-5.24),
            (54,-4.42),(63,-4.35),(66,-4.63),(68,-4.45),(69.7,-4.8),(70,-5.3),(73,-4.13),
            (78,-4.3),(80.5,-4.72),(81.5,-6.8),(82.12,-7.42),(83.44,-5.24),
            (84.33,-4.31),(88,-4.46),(90,-4.1),(98,-4.1)]
        curve=env([(k*B,v) for k,v in points],SAMPLES)
        for t,depth,left,right in self.ducks:
            lo=int(max(0,(t-3.*left)*R))
            hi=int(min(SAMPLES,(t+3.*right)*R))
            d=np.arange(lo,hi)/R-t
            curve[lo:hi]-=depth*np.exp(-(d/np.where(d>=0,right,left))**2)
        self.stems['music']*=db(curve)[:,None]
    def build(self):
        c=self.cue
        # A tyre, a ratchet and two breaths motivate the first nine seconds.
        c(0.,'Distant valley bells','air','wind.wav',3.3,9.3,-25.5,hp=125,lp=6000,fade=(.38,.75),pan=-.16)
        c(.04,'Rear hub winds up','wheel','freewheel.mp3',2.45,1.22,-14.5,speed=.84,hp=680,lp=14600,fade=(.045,.26),pan=(-.26,.11))
        c(.83,'Ratchet catches','contact',2857,0.,.26,-9.6,.0143,speed=.87,hp=180,lp=10200,fade=(.001,.036),pan=.1)
        c(.84,'Cadence downstroke','contact',563,.078,.69,-16.3,.082,speed=1.11,hp=55,lp=320,fade=(.018,.26))
        c(1.13,'Steel links under load','wheel','pedal.mp3',3.61,.91,-15.8,.107,speed=.97,hp=360,lp=11900,fade=(.035,.2),pan=.04)
        c(1.89,'Road under the wheel','wheel','road.wav',8.4,1.31,-19.05,hp=182,lp=1850,fade=(.11,.25),pan=(.22,-.23))
        c(2.06,'Tyre sweeps across lens','motion',166,.04,.62,-19.35,.29,speed=.90,hp=145,lp=6200,fade=(.04,.25),pan=(-.3,.3))
        c(3.21,'Short intake of breath','breath','breath.mp3',2.81,.61,-17.9,.215,speed=.91,hp=134,lp=7000,fade=(.045,.16),pan=.07)
        c(4.,'The first ridge','motion',1482,.19,2.06,-14.1,.77,speed=1.19,hp=80,lp=8200,fade=(.17,.48),pan=(-.17,.15),duck=1.15)
        c(5.25,'Open air','air','wind.wav',31.7,3.54,-23.1,hp=96,lp=6100,fade=(.36,.71))
        c(7.96,'Shifting under load','wheel','pedal.mp3',13.99,1.79,-13.6,.294,speed=.78,hp=306,lp=10500,fade=(.18,.24),pan=(.15,-.21),duck=1.35)
        c(8.14,'Freehub pawl','contact',2857,0,.24,-14.9,.0143,speed=1.37,hp=390,lp=13700,fade=(.002,.048),pan=-.17)
        c(9.84,'Breath at the crank','breath','breath.mp3',3.28,.96,-17.2,.37,speed=.86,hp=105,lp=5500,fade=(.12,.32))
        c(10.49,'Crank rolls past','motion',166,0,.66,-17.2,.33,speed=1.38,hp=99,lp=7100,pan=(.35,-.3))
        c(11.9,'Switchback wide','motion',1471,.07,1.48,-17.,.36,speed=1.31,hp=83,lp=5300,pan=(-.2,.21))
        c(12.13,'Forty-eight','contact',563,.005,1.82,-14.35,.155,speed=.99,hp=52,lp=1220,fade=(.06,.56),duck=1.32)
        c(13.45,'Resting wind','air','wind.wav',58.8,7.88,-27.9,hp=105,lp=5700,fade=(.25,1.38))
        # The recorded effort now becomes an interface action. A quieter stereo field.
        c(16.,'The ride appears','motion',1486,.09,2.37,-19.65,.95,speed=1.28,hp=114,lp=7150,fade=(.24,.49),pan=(.33,-.18),duck=1.1)
        c(18.26,'Distance comes into focus','contact',1830,.021,.276,-19.2,.0876,speed=.89,hp=230,lp=3400,fade=(.029,.11),pan=-.16)
        c(19.67,'Pan through the ride','motion',166,.03,.61,-17.65,.30,speed=1.53,hp=123,lp=7600,fade=(.034,.095),pan=(-.42,.37))
        c(20.37,'Elevation lands','contact',563,.012,1.2,-19.3,.148,speed=1.34,hp=65,lp=480,fade=(.038,.33),pan=.13)
        c(22.94,'Pull back to the route','motion',1482,.027,1.59,-19.33,.933,speed=1.54,hp=176,lp=8800,fade=(.094,.25),pan=(.19,-.24))
        c(25.97,'Touch the activity map','contact',1830,.027,.29,-12.9,.0816,speed=1.24,hp=120,lp=5900,fade=(.013,.064),duck=1.6)
        c(26.87,'Map unfolds','motion',166,0,.76,-17.65,.33,speed=.82,hp=132,lp=6100,fade=(.047,.18),pan=(-.18,.14))
        c(32.27,'Find Play','motion',1471,.11,1.21,-21.,.32,speed=.92,hp=132,lp=4700,fade=(.14,.42),pan=(.15,-.19))
        c(35.98,'Play Flyover','contact',1830,.015,.345,-11.33,.0936,speed=.94,hp=130,lp=7430,fade=(.033,.1),duck=2.35)
        c(36.03,'Glass contact','contact',2857,0.,.17,-17.95,.0143,speed=1.6,hp=990,lp=12700,fade=(.002,.06))
        c(37.32,'Screen opens','motion',1486,0.,2.46,-18.45,1.04,speed=.95,hp=101,lp=9000,fade=(.18,.64),pan=(-.35,.3))
        c(39.62,'Flyover title','contact',563,.04,1.3,-18.8,.12,speed=1.24,hp=45,lp=665,fade=(.03,.39))
        c(42.15,'Air returns','air','wind.wav',31.,9.26,-22.67,hp=175,lp=7100,fade=(1.74,1.36),pan=.15)
        c(48.5,'Cross the glass','motion',1482,.035,2.08,-14.1,.925,speed=1.22,hp=94,lp=12100,fade=(.17,.41),pan=(-.31,.26),duck=1.25)
        c(50.,'Full frame flight','contact',563,0.,2.5,-15.5,.16,speed=.88,hp=37,lp=1440,fade=(.065,.81))
        c(56.96,'Hairpin reverse','motion',1471,0.,1.62,-17.2,.43,speed=1.05,hp=136,lp=7900,pan=(.33,-.34))
        c(59.3,'Close chain memory','wheel','wheel.wav',15.84,2.84,-20.4,speed=1.12,hp=310,lp=11500,fade=(.34,.53),pan=(.09,-.13))
        c(61.89,'The face of the mountain','motion',166,.07,.63,-16.45,.26,speed=.8,hp=135,lp=6200,pan=(-.35,.18))
        # The arrangement drops out. The physical ride occupies the gap.
        c(64.42,'Ease off','air','wind.wav',9.4,4.35,-21.6,hp=67,lp=5700,fade=(.62,.72),pan=.13)
        c(66.,'Road again','wheel','road.wav',20.3,1.2,-16.7,hp=118,lp=2460,fade=(.048,.36),pan=-.18)
        c(67.04,'The last breath','breath','breath.mp3',4.61,1.72,-11.2,.40,speed=.951,hp=137,lp=6500,fade=(.12,.31),duck=1.48)
        c(68.12,'Wheel unloads','wheel','freewheel.mp3',3.34,1.12,-17.45,.138,speed=1.13,hp=370,lp=10600,fade=(.09,.24),pan=(-.19,.25))
        c(69.60,'Sun clears the rim','motion',1482,.2,1.84,-16.95,.68,speed=1.38,hp=105,lp=7900,fade=(.23,.31),pan=(-.21,.2))
        c(70.,'Lift into the final turns','contact',563,.00,2.58,-12.7,.16,speed=.82,hp=39,lp=1750,fade=(.035,.7),duck=1.4)
        c(70.24,'Summit light','motion',1486,0.,2.42,-18.48,1.04,speed=.79,hp=150,lp=7500,fade=(.23,.65))
        c(72.,'Open valley stereo','air','wind.wav',76.25,9.14,-23.72,hp=84,lp=8200,fade=(.63,1.31))
        c(76.75,'Widening valley','motion',1471,.01,1.76,-21.,.42,speed=.80,hp=91,lp=6000,fade=(.14,.67),pan=(-.31,.17))
        c(80.7,'Lift into the light','motion',1482,.104,2.11,-19.86,.856,speed=1.15,hp=110,lp=6910,fade=(.28,.65),pan=(.19,-.18))
        c(81.56,'Last few metres','wheel','freewheel.mp3',10.87,2.04,-17.61,.17,speed=.94,hp=520,lp=10600,fade=(.13,.47),pan=.09)
        c(81.74,'Breath at the pass','breath','breath.mp3',7.29,1.03,-17.12,.41,speed=.77,hp=115,lp=5300,fade=(.14,.46),pan=-.065)
        c(82.14,'Pass marker','contact',1830,.014,.327,-13.32,.0946,speed=1.11,hp=140,lp=6920,fade=(.036,.11),duck=1.86)
        c(83.62,'The road opens out','motion',1471,.10,1.43,-19.81,.33,speed=1.32,hp=164,lp=7560,fade=(.15,.38),pan=(-.22,.19))
        c(84.31,'Ride it','contact',563,.02,1.12,-16.78,.14,speed=1.28,hp=58,lp=490,fade=(.016,.26),duck=.98)
        c(85.63,'Air under the mark','air','wind.wav',46.1,6.35,-27.1,hp=136,lp=6500,fade=(.88,.75))
        c(89.67,'Orange floods the frame','motion',166,0.,.74,-15.4,.33,speed=1.13,hp=168,lp=6290,pan=(.29,-.16))
        c(90.,'Strava','contact',2857,0.,.26,-14.82,.0143,speed=.78,hp=173,lp=11240,fade=(.002,.06))
        c(90.03,'Logo with natural score tail','contact',563,.02,2.37,-16.2,.14,speed=.97,hp=45,lp=971,fade=(.06,.68))
        self.music()
        self.cues.sort(key=lambda t:t['frame'])
        (ROOT/'cues.json').write_text(json.dumps(self.cues,indent=2,ensure_ascii=False),'utf8')
    def mix(self,dest):
        bus=sum(self.stems.values())
        edges(bus,.012,.39)
        sf.write(str(C/'premix.wav'),bus,R,'FLOAT')
        before=loudness(C/'premix.wav')
        print('pre',before,flush=True)
        desired=-14.08
        trim=desired-before['input_i']
        for k in range(3):
            mixed=bus*db(trim)
            # Peak detector across both channels, 7 ms lookahead and 115 ms return.
            peaks=np.max(abs(mixed),axis=1)
            future=ndimage.maximum_filter1d(peaks,round(.012*R),mode='nearest',origin=-round(.004*R))
            gain=np.minimum(1.,db(-1.82)/(future+1e-8))
            gain=ndimage.minimum_filter1d(gain,round(.036*R),mode='nearest',origin=round(.016*R))
            gain=signal.lfilter([1.-exp(-1./(.032*R))],[1.,-exp(-1./(.032*R))],gain-1.)+1.
            gain=np.minimum(gain,np.minimum(1.,db(-1.87)/(future+1e-8)))
            gain=ndimage.uniform_filter1d(gain,round(.0025*R))
            mixed*=gain[:,None]
            sf.write(str(dest),mixed,R,'PCM_24')
            after=loudness(dest)
            print('post',k,after,'max reduction',dbfs(gain.min()),flush=True)
            if abs(after['input_i']-desired)<.16:break
            trim+=desired-after['input_i']
        (C/'levels.json').write_text(json.dumps({'pre':before,'post':after,'gain':trim},indent=2),'utf8')
if __name__=='__main__':
    budget(ROOT)
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='cache/mix.wav')
    o=p.parse_args()
    mix=Edit()
    mix.build()
    mix.mix(ROOT/o.out)
