"""Music and two recorded touch/water families. Build and verify 48 kHz stereo."""
from common import *
from dataclasses import dataclass
import soundfile as sf
from scipy import signal
from music import SR,score,gain,loud,printlevels,FILM,section,UNIT,waveform_data
import subprocess as sp
sys.path.insert(0,str(H.parents[1]/'cinetic-studio/scripts'))
from stage import find_hit
SPF=800
@dataclass(frozen=True)
class Field:
    n:int
    frame:int
    src:float
    lead:float
    duration:float
    db:float
    action:str
    pan:float=0.
    speed:float=1.
    cutoff:float=9100
    highpass:float=91.
    reverse:bool=False
    def isolated(self):
        before=self.lead
        start=round((self.src-before)*SR)
        count=round(self.duration*SR)
        data,rate=sf.read(H/'recordings'/f'{self.n}.wav',start=start,frames=count,dtype='float32',always_2d=True)
        assert rate==SR
        center=round(before*rate)
        # Re-aim each phone contact to the peak in its independently measured millisecond.
        if self.n==2650:
            s=center-round(.0015*rate);e=center+round(.0025*rate)
            center=s+int(np.argmax(abs(data[s:e,0])))
        if data.shape[1]==1:data=np.repeat(data,2,axis=1)
        if self.reverse:
            data=data[::-1].copy()
            center=len(data)-center-1
        if self.speed!=1:
            data=signal.resample_poly(data,1000,round(self.speed*1000),axis=0)
            center=round(center/self.speed)
        b=signal.butter(2,[self.highpass,self.cutoff],btype='bandpass',fs=SR,output='sos')
        a=signal.sosfiltfilt(b,data,axis=0).astype('float32')
        if self.n==2650:
            k0=center-55
            center=k0+int(np.argmax(abs(a[k0:center+65,0])))
        attack=min(round((.005 if self.n==2650 else .19)*SR),int(center*.82))
        tail=min(round((.024 if self.n==2650 else .28)*SR),int((len(data)-center)*.85))
        round_edge(a,attack,tail)
        a*=gain(self.db)/(abs(a).max()+1e-8)
        a*=np.array([sqrt(1.-self.pan),sqrt(1.+self.pan)],np.float32)
        return a,center
def round_edge(x,a,b):
    if a>0:x[:a]*=np.sin(np.linspace(0,pi/2,a,dtype='float32')[:,None])**2
    if b>0:x[-b:]*=np.cos(np.linspace(0,pi/2,b,dtype='float32')[:,None])**2
def finger(frame,sec,db,action,pan=0.,speed=1.):
    return Field(2650,frame,sec,.012,.096,db,action,pan,speed,11400.,124.)
CUES=(
    finger(28,21.892,-16.2,'Open Search',-.15,1.016),
    finger(42,5.915,-19.2,'Enter K',-.08,1.12),
    finger(56,28.509,-18.6,'Enter V',.07,1.062),
    finger(84,13.040,-16.7,'Filter for songs',-.19,1.),
    finger(225,6.631,-12.3,'Play Pool',-.16,.906),
    finger(253,4.976,-15.8,'Open the player',-.09,.948),
    Field(1446,318,37.137,.43,1.54,-26.5,'Fill Now Playing with the pool',-.08,1.186,6600.,360.),
    finger(422,6.207,-12.8,'Keep Pool in Liked Songs',.18,1.079),
    finger(506,6.631,-14.5,'Open Add to playlist',.16,1.037),
    finger(591,7.354,-13.6,'Check Night Swim',.18,1.036),
    finger(619,1.945,-15.4,'Confirm the selection',0.,.991),
    finger(675,12.059,-14.7,'Open Your Library',.055,1.),
    finger(731,25.473,-14.1,'Open Night Swim',-.15,.952),
    Field(3428,747,.42702,.152,.429,-21.8,'Light rolls across the Night Swim artwork',-.054,1.303,7100.,280.),
    finger(872,21.892,-11.8,'Turn on Mix',-.084,.905),
    Field(2650,928,7.966,.009,.078,-13.75,'The two keys settle beside the durations',.118,1.186,11300.,332.),
    finger(984,4.976,-14.6,'Edit the mixed playlist',.05,1.071),
    finger(1041,6.207,-14.1,'Take the Pool drag handle',.18,.875),
    finger(1125,6.631,-10.9,'Settle Pool before Arena',-.09,.849),
    finger(1153,13.040,-14.1,'Save the new order',.18,1.022),
    finger(1209,5.915,-13.6,'Open the transition row',-.16,.985),
    finger(1294,7.966,-17.4,'Move the incoming waveform',.095,1.105),
    finger(1350,28.509,-13.9,'Snap Arena into alignment',-.045,.902),
    finger(1434,5.915,-14.,'Choose the Rise preset',.11,.947),
    finger(1575,6.631,-12.1,'Preview the transition',0.,.935),
    Field(1446,1884,37.137,.57,1.58,-24.6,'Open the two recordings into one waterline',.07,.884,6200.,260.),
    Field(3428,1913,.42702,.257,.77,-23.6,'A drop disturbs the stadium reflection',.18,.909,6900.,130.),
    Field(1529,2025,.0814375,.066,1.57,-24.3,'Arrive at Arena on the bass swap',-.07,.82,6700.,200.,True),
    finger(2110,13.040,-13.6,'Save the transition',.18,.936),
    finger(2194,25.473,-13.7,'Play Arena in the finished mix',-.09,.963),
    finger(2250,21.892,-14.6,'Open Now Playing',-.14,.912),
)
def bus(cues=CUES,source=None):
    if source is not None:
        bed,sr=sf.read(source,dtype='float32')
        assert sr==SR and bed.shape==(FILM,2)
    else:
        bed=score(0)*gain(-6.68)
    effects=np.zeros_like(bed)
    for cue in cues:
        a,k=cue.isolated()
        at=cue.frame*SPF
        x=at-k
        s=max(x,0);e=min(x+len(a),len(effects))
        effects[s:e]+=a[s-x:e-x]
    return bed,effects
def output(name='mix-preview',quick=True,cues=CUES):
    guard.budget(H)
    bed,fx=bus(cues,source=H/'review/score-a.wav' if quick else None)
    a=bed+fx
    assert np.isfinite(a).all()
    if not quick:
        st=loud(a)
        print(st,flush=True)
        sc=gain(min(-14.55-st['input_i'],-1.9-st['input_tp']))
        a*=sc
        print('master gain',float(sc))
        sf.write(H/'review/effects.wav',fx*sc,SR,subtype='PCM_24')
    printlevels(a)
    assert np.max(abs(a))<.998
    sf.write(H/'review'/f'{name}.wav',a,SR,subtype='PCM_24')
    return a
def read_audio(path):
    data=sp.check_output(['ffmpeg','-hide_banner','-v','error','-threads','1','-i',str(path),'-map','0:a:0','-ar',str(SR),'-ac','2','-f','f32le','pipe:1'])
    return np.frombuffer(data,dtype='float32').reshape(-1,2)
def compare(path,origin=0,write_to=None,cues=CUES):
    prog=read_audio(path)
    events=[]
    for cue in sorted(cues,key=lambda x:x.frame):
        if not (origin<=cue.frame<origin+len(prog)//SPF):continue
        take,k=cue.isolated()
        m=find_hit(prog,take,(cue.frame-origin)/60.,k/SR)
        events.append(dict(frame=cue.frame,action=cue.action,**m))
    if write_to:
        Path(write_to).write_text(json.dumps(events,indent=2,ensure_ascii=False),encoding='utf-8')
    return events
if __name__=='__main__':
    quick='--quick' in sys.argv
    if not quick:waveform_data()
    output('mix-preview' if quick else 'mix',quick)
