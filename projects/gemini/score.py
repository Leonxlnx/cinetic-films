"""Concert mix. All offsets are measured against the 48 kHz source prints."""
from pathlib import Path
import math,sys,subprocess as sp, functools,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
import pyloudnorm as pyln
FPS=60
FS=48000
T=FS//FPS
def db(x):return np.power(10.,np.asarray(x)*.05)
def level(x):return 20*np.log10(np.maximum(1.e-10,x))
def samples(s):return round(s*FS)
def load(p):
    try:
        x,hz=sf.read(p,dtype='float32',always_2d=True)
        if x.shape[1]==1:x=np.repeat(x,2,axis=1)
        if hz!=FS:x=signal.resample_poly(x,FS,hz,axis=0)
        return x
    except sf.LibsndfileError:
        raw=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(p),'-map','0:a:0','-ar',str(FS),'-ac','2','-f','f32le','-'])
        return np.frombuffer(raw,'<f4').reshape(-1,2)
@functools.lru_cache(maxsize=12)
def asset(name):return load(D/'audio'/name)
def gain(x,target):
    n=min(len(x),samples(.047))
    power=ndimage.uniform_filter1d(np.mean(x*x,axis=-1),n,mode='constant')
    return target-float(level(np.sqrt(power.max())))
def shape(x,hz,kind):
    if hz<=0:return x
    f=signal.butter(2,hz,btype=kind,fs=FS,output='sos').astype('f4')
    return signal.sosfilt(f,x,axis=0)
def fade(x,fi=.002,fo=.022):
    for t,q in [(fi,x),(fo,x[::-1])]:
        n=min(samples(t),len(x))
        if n:q[:n]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f4'))[:,None]**2
    return x
def add(bus,piece,start,g=1.):
    left,right=max(start,0),min(start+len(piece),len(bus))
    if right>left:bus[left:right]+=piece[left-start:right-start]*g
def bed_piece(file,begin,duration):
    raw=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(begin),'-t',str(duration),'-i',str(D/'audio'/file),
            '-vn','-ar',str(FS),'-ac','2','-c:a','pcm_f32le','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).copy()
class Score:
    def __init__(self,length=45.2):
        self.n=samples(length)
        self.effects=np.zeros((self.n,2),dtype='f4')
        self.room=np.zeros_like(self.effects)
        self.music=np.zeros_like(self.effects)
        self.cues=[]
        self.seconds=length
        self.arrangement=[]
    def music_at(self,from_s,offset,duration,level_map,fi=.006,fo=.24,file='origami.mp3'):
        self.arrangement.append(dict(file=file,start=offset,duration=duration,
            source=from_s,fade_in=fi,fade_out=fo,gain=level_map))
        x=bed_piece(file,from_s,duration)
        t=np.arange(len(x),dtype='f4')/FS
        a,b=zip(*level_map)
        x*=db(np.interp(t,a,b).astype('f4'))[:,None]
        add(self.music,fade(x,fi,fo),samples(offset))
    def take(self,name,sec,action,target,hit=.001,start=0,end=None,rate=1.,pan=0,hp=60,lp=0,fi=.0002,fo=.017,reverse=False,room=-18.):
        file=name+'.ogg'
        x=asset(file)
        end=min(end if end is not None else len(x)/FS,len(x)/FS)
        assert start<=hit<=end,(file,sec,start,hit,end)
        y=x[samples(start):samples(end)].copy()
        if reverse:y=y[::-1].copy()
        rate=round(rate,3)
        if rate!=1.:y=signal.resample_poly(y,1000,round(rate*1000),axis=0)
        y=shape(shape(y,hp,'highpass'),lp,'lowpass')
        fade(y,fi,fo)
        y*=np.sqrt(np.asarray([1.-pan,1.+pan],dtype='f4'))
        adjust=gain(y,target)
        y*=float(db(adjust))
        frame=round(sec*FPS)
        offset=samples((end-hit if reverse else hit-start)/rate)
        index=frame*T-offset
        add(self.effects,y,index)
        if room>-60.:
            add(self.room,y[:,::-1],index,float(db(room)))
        self.cues.append(dict(action=action,frame=frame,seconds=round(frame/FPS,6),file=file,
              source_trim_s=[start,round(end,6)],source_sync_s=hit,rate=rate,pan=pan,highpass_hz=hp,lowpass_hz=lp,reverse=reverse,
              attack_s=fi,release_s=fo,target_rms_db=target,gain_db=round(adjust,4),room_db=room))
    def finish(self):
        # Short stereo returns and a fourth, fainter answer across the stage.
        r=shape(self.room,7170,'lowpass')
        for d,g in [(.018,.73),(.051,.56),(.082,.42),(.136,.17)]:
            add(self.effects,r,samples(d),g)
        y=self.effects+self.music
        fade(y,.018,.21)
        meter=pyln.Meter(FS)
        initial=meter.integrated_loudness(y)
        y*=float(db(-14.18-initial))
        peak=ndimage.maximum_filter1d(np.max(np.abs(y),axis=1),samples(.013),mode='nearest')
        # Leave room for intersample peaks after either AAC encode.
        draw=np.maximum(0.,level(peak)+2.37)
        h=ndimage.uniform_filter1d(draw,samples(.004),mode='nearest')
        decay=signal.lfilter(np.array([.00031],dtype='f4'),np.array([1.,-.99969],dtype='f4'),h)
        y*=db(-np.maximum(h,decay))[:,None]
        print('LUFS',round(float(meter.integrated_loudness(y)),2),'reduction',round(float(np.max(h)),3),len(self.cues),'contacts',flush=True)
        self.cues.sort(key=lambda c:c['frame'])
        return y

