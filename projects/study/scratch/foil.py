"""A/B/C sound-design comparison on the final edit.

Each take uses one unchanged musical edit. Listen at equal programme
level and through the same mono high-pass when comparing the short reels.
"""
from pathlib import Path
import sys,time,json
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
sys.path.insert(0,str(WORK/'scratch'))
import guard
guard.gentle()
import tones
from score import *
from match_audio import level
from collections import Counter

class Versions(Studio):
    def __init__(self,version):
        super().__init__()
        self.version=version
    def note(self,t,k,name,spl=-29.,pan=0.,o=1):
        if self.version==0:return super().note(t,k,name,spl,pan,o)
        # Both tests preserve the measured 3:4:5 ratio. One aligns
        # the body of the note, the other the beginning of its attack.
        center=1428.375
        edge=.0077 if self.version==1 else .0011
        tail=(.003,.17) if self.version==1 else (.00082,.17)
        self.place(t,name,'bar',0.,.142,edge,spl,k*o*ROOT/center,pan,
                   passband=(72.,9000.),taper=tail)
    def place(self,t,action,key,before,after,attack,rms_db=-28,speed=1.,pan=0.,
              passband=(48.,17500.),taper=(.018,.085),reverse=False):
        if self.version:
            if action in ('Change of ink','The diagonal'):
                # Alternate treatments of the printed reversal. The
                # first sounds exactly at the centre, the second makes
                # room for the downbeat with a short advance.
                t+=INK_CENTER-10.457-(0. if self.version==1 else .018)
            if action.startswith('Prompt ') and action not in ("Prompt '3'","Prompt '4'","Prompt '?'"):
                rms_db-=.65 if self.version==1 else 2.25
            delta={
              'Read the engraving':(.85,-1.3),'First word':(.5,-1.),'Second word':(.5,-1.),
              'Three units across':(.28,.65),'Four units up':(.24,.62),
              'Choose Study':(1.45,-1.2),'Press':(-1.,1.4),
              'Send question':(.75,-.75),'Send arrow':(1.4,1.65),
              'Through the counter':(-.83,-2.),
              'First pair lands':(.49,.74),'Second pair lands':(.54,.91),
              'Lift a pair':(-.63,.18),'Enter':(.21,.5),
              'Two turns':(-2.2,-2.45),'Factor':(.26,.65),
              'The diagonal':(.28,.45),'The weight of a sentence':(-.83,-.96),
              'Length becomes text':(-.44,1.2),'Ink rolls off':(.5,-1.4),
              'Page':(.8,-.4),'Book':(.86,-.38),'ChatGPT':(.95,-.22),
            }
            if action in delta:rms_db+=delta[action][self.version-1]
            if action.startswith(('Row ','Column ')):rms_db-=1.1 if self.version==1 else .55
        super().place(t,action,key,before,after,attack,rms_db,speed,pan,passband,taper,reverse)
    def ask(self):
        super().ask()
        if self.version==1:
            # Leave the question open. With the phone's reduced low end
            # this short pitched reflection still distinguishes 3 from 4.
            self.note(.707,3,'Three across, octave',-36.5,.117,2)
            self.note(.969,4,'Four up, octave',-37.1,.29,2)
        elif self.version==2:
            for i,(frame,k) in enumerate([(366,3),(375,4),(420,5)]):
                self.note(frame/FPS+.009,k,'Typed length '+str(k),-38.25+.41*i,.04+i*.158,2)
    def central(self):
        super().central()
        if self.version:
            for j in range(5):
                t=ASSEMBLY+INK_TURN+j*INK_LAG+.5*INK_LENGTH
                if self.version==1:
                    self.key(t,'tick_002',-37.84+.51*j,.813+.114*j,-.226,'Axle '+str(j+1))
                else:
                    self.place(t,'Axle '+str(j+1),'chalk',.014,.102,.031,-36.95+.58*j,
                               1.071+.137*j,-.226,taper=(.004,.021))
    def response(self):
        super().response()
        if self.version==2:
            # A quiet lower voice on the final leaf, an octave below the
            # last note of the main sequence.
            self.note(41.283,5,'Low fifth',-34.6,-.057)
REELS=[
    [(0.,1.42),(5.92,7.169),(8.44,9.237),(16.842,17.582)],
    [(27.76,29.227),(30.75,31.947),(37.245,38.909)],
    [(39.398,44.3)],
    [(33.101,35.86),(2.6,3.54),(4.845,5.808)]]
def snippets(path,y,mono):
    if mono:
        y=(.5*(y[:,:1]+y[:,1:]))
        high=signal.butter(2,[340.,7600.],fs=RATE,btype='bandpass',output='sos')
        y=signal.sosfilt(high,y,axis=0)
    for k,reel in enumerate(REELS):
        pieces=[]
        for a,b in reel:
            if pieces:pieces.append(np.zeros((at(.074),y.shape[1]),'f'))
            q=y[at(a):at(b)]
            pieces.append(q*fade(len(q),.011,.036))
        z=np.concatenate(pieces,axis=0)
        if len(z)>5*RATE:raise ValueError(k)
        label='phone' if mono else 'reel'
        sf.write(path/(label+str(k)+'.wav'),z,RATE,subtype='PCM_16')
def compare(folder):
    folder.mkdir(exist_ok=True)
    stats=[]
    begin=time.monotonic()
    for i,slug in enumerate(['a','b','c']):
        guard.budget(WORK)
        loc=folder/slug;loc.mkdir(exist_ok=True)
        pcm=loc/'mix.wav';audio=loc/'mix.m4a'
        cues=loc/'cues.json'
        if not pcm.exists() or not cues.exists():
            studio=Versions(i).run()
            studio.export(pcm,cues)
            del studio
        if not audio.exists():
            sp.run(['ffmpeg','-hide_banner','-v','error','-n','-i',str(pcm),'-filter_threads','1',
                   '-c:a','aac','-b:a','320k','-threads:a','1','-movflags','+faststart',str(audio)],check=True)
        y=decode(audio)[:at(DURATION)]
        for mono in (False,True):snippets(loc,y,mono)
        r={'take':slug,'stereo':level(audio,False),'mono':level(audio,True),
           'cues':len(json.loads(cues.read_text())),'samples':len(y)}
        del y
        print('Reel',r,round(time.monotonic()-begin,3),flush=True)
        stats.append(r)
    (folder/'listen.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
if __name__=='__main__':compare(WORK/'scratch'/'audio-b')
