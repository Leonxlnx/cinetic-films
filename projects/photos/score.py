"""Edit points in LiQWYD's So Good. Times are evaluated from the recording's 110 BPM pulse."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import numpy as np
B=60/110
SR=48000
FIRST=115
PRE=8/60
OUT_BEAT=184
REMOVE=40
def at(i):
    return PRE+B*(i-FIRST)
def F(i):
    return round(60*at(i))
def music():
    import soundfile as sf
    from scipy import signal
    q,sr=sf.read(ROOT/'audio'/'liqwyd-so-good.mp3',dtype='float32')
    q=signal.resample_poly(q,160,147,axis=0)
    assert sr==44100
    t=np.arange(45*SR,dtype='float64')/SR
    def segment(offset):
        s=round((B*(FIRST+offset)-PRE)*SR)
        return q[s:s+len(t)]
    old=segment(0)
    new=segment(REMOVE)
    assert len(new)==len(old)==len(t)
    # Match the leading silence on the final snare to the quiet pre-roll before its counterpart.
    fade=np.sin(np.clip((t-at(OUT_BEAT)+.042)/.036,0,1)*np.pi/2)**2
    master=old+(new-old)*fade[:,None]
    env=np.sin(np.minimum(np.clip(t/.060,0,1),np.clip((45-t)/.44,0,1))*np.pi/2)**2
    # Carry the opening detail over the first gesture, leave headroom on the drop.
    db=np.interp(t,[0,at(134),at(136),at(150),at(152),at(166),at(168),at(191),at(192),45],[1,1,1.3,1.3,-.25,-.25,-1,-1,.0,.0])
    return (master*(env*10**((db-4.1)/20))[:,None]).astype('float32')
if __name__=='__main__':
    import soundfile as sf
    m=music(); p=ROOT/'proof'/'score-first.wav';sf.write(p,m,SR,subtype='PCM_24')
    print(p,m.max(),m.shape)
    for i in [115,116,120,124,128,132,136,140,144,148,152,156,160,164,166,168,172,176,180,184,188,192]:
        print(i, F(i),round(at(i),3))
