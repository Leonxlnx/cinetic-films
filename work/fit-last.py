from pathlib import Path
import sys,json,time,statistics
sys.path[:0]=['projects','cinetic-studio/scripts']
import guard;guard.gentle()
import rhythm as r
import numpy as np
data=json.loads(Path('cinetic-studio/references/catalog.json').read_text(encoding="utf-8"))
for k in ["111","1191","558","729","551","566","620","160"]:
    name,artist,bpm,start,tags=data['music'][k]
    f=next(x for x in [Path('work/sound')/('music-'+k+'.mp3'),Path('work')/(k+'.mp3')] if x.is_file())
    y=r.decode(f)
    flux,bass,power=r.features(y)
    guesses=r.tempo(flux)
    def pulse(bpm):
        p,alt=r.pulse(flux,bpm)
        t=np.arange(p,len(y)/16000-.25,60/bpm)
        on=np.round(t*250).astype(int)
        later=np.rint(on+(.5*60/bpm)*250).astype(int)
        def rms(q):return np.round(10*np.log10(1e-10+np.mean([np.mean(bass[i:i+10]) for i in q])),2)
        def measure(q):return round(float(np.mean([np.max(flux[max(0,i-5):i+5]) for i in q])),3)
        print(k,bpm,'p',round(p,4),'alt',alt,'bass',rms(on),rms(later),'strength',measure(on),measure(later),flush=True)
    print(name,guesses)
    pulse(bpm)
    if k=='566':pulse(82.0)

