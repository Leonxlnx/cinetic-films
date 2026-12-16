"""The two music movements and the cut into the solo, in source samples."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import json, hashlib, subprocess
import numpy as np
import soundfile as sf
from scipy import signal
from functools import lru_cache

FPS=60
SR=48000
COUNT=45*SR
SONG=D/'sound'/'boulevard-1.mp3'
MUSIC_HASH='8290cfeb2ef49b35286897ff8a397c0be97f2fe596242241ed5a92719028288b'
BEAT=60./108.
# Horn phrase begins on a real transient at 133.8246. Land it on 25.0 s.
RETURN=133.8246
OUT=25.
SKIP=196*BEAT
SKEW=OUT-RETURN+SKIP
SAMPLE_SKEW=round(SR*SKEW)
SAMPLE_TAIL=round(SR*(RETURN-OUT))

def fade(a,b):
    return np.linspace(a,b,abs(round((b-a)*SR))+1)
def gate(x):
    z=np.clip(x,0.,1.)
    return z*z*(3.-2*z)
def smooth(t,a,b):return gate((t-a)/(b-a))
def db(d):return 10.**(d/20.)
def db_amp(x):return 20*np.log10(np.maximum(np.abs(x),1e-9))
def knots(events,n=COUNT):
    out=np.empty(n,'f')
    at=0;old=events[0][1]
    for seconds,d in events:
        pos=max(0,min(n,round(seconds*SR)))
        if pos>at:
            out[at:pos]=old+(d-old)*gate(np.arange(pos-at,dtype='f')/(pos-at))
        old=d;at=pos
    if at<n:out[at:]=old
    return out

@lru_cache(maxsize=1)
def original():
    assert hashlib.sha256(SONG.read_bytes()).hexdigest()==MUSIC_HASH
    b=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i',str(SONG),
        '-ar',str(SR),'-ac','2','-f','f32le','-'])
    return np.frombuffer(b,dtype='f4').reshape(-1,2)

def track(take=0):
    y=original()
    head=np.zeros((COUNT,2),'f')
    head[SAMPLE_SKEW:]=y[:COUNT-SAMPLE_SKEW]
    tail=y[SAMPLE_TAIL:SAMPLE_TAIL+COUNT]
    # Compare three musical splices at the same horn and last note positions.
    joint=(OUT-(12,16,8)[take]*BEAT)
    span=(.096,.158,.068)[take]
    middle=joint-.039
    b=round(SR*(middle+span*.40))
    a=round(b-SR*span)
    u=gate(np.arange(b-a,dtype='f')[:,None]/(b-a))
    head[a:b]=head[a:b]*np.cos(u*np.pi*.5)+tail[a:b]*np.sin(u*np.pi*.5)
    head[b:]=tail[b:]
    head[:3000]*=np.linspace(0,1,3000)[:,None]
    head[-8160:]*=np.cos(np.linspace(0,np.pi/2,8160))[:,None]**2
    return head,joint

def previews():
    guard.budget(D,10)
    cues=[]
    for i in [0,1,2]:
        y,t=track(i)
        start=round((t-2.90)*SR)
        out=y[start:start+round(6.3*SR)]*.47
        out[:600]*=np.linspace(0,1,600)[:,None]
        out[-1660:]*=np.linspace(1,0,1660)[:,None]
        sf.write(D/'cache'/f'passage-{i}.wav',out,SR)
        cues.append(dict(take=i,at_s=t,recording_in_s=(t-SKEW),recording_out_s=(t+RETURN-OUT),
                         source_at_horn=RETURN,shift_head=SAMPLE_SKEW,shift_tail=SAMPLE_TAIL))
    print(cues,flush=True)
    (D/'cache'/'joints.json').write_text(json.dumps(cues,indent=2))
if __name__=='__main__':previews()
