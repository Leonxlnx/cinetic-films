"""Listen for losses under mono summing, restricted bandwidth and low playback gain."""
from sound import *
from receipt import jsonread,save
from argparse import ArgumentParser

def rms(x):
    return float(np.sqrt(np.mean(np.square(x),dtype='float64')))
def at(x,s,e):
    return x[max(0,round(s*R)):min(len(x),round(e*R))]
def loud(x):
    return dbfs(rms(x))
def line(x):
    return [loud(x[:,j]) for j in range(2)]

def audit(key):
    source=C/(key+'-mix.wav')
    y,sr=sf.read(source,dtype='float32',always_2d=True)
    assert sr==R and y.shape==(2610*800,2) and np.isfinite(y).all()
    assert digest(source)==jsonread(source.with_suffix('.json'))['sha256']
    mono=.5*(y[:,0]+y[:,1])
    side=.5*(y[:,0]-y[:,1])
    # A listening challenge. These bandwidth limits do not model a particular device.
    small=rolloff(rolloff(mono,185,7100),185,7100)
    checks=[]
    for start in range(0,len(y)-round(.4*R),round(.1*R)):
        end=start+round(.4*R)
        full=loud(y[start:end])
        if full<-50.:continue
        samples=y[start:end]
        u=mono[start:end]
        corr=float(np.corrcoef(samples.T)[0,1])
        checks.append(dict(start=start/R,rms_stereo=full,mono_change_db=loud(u)-full,
                           correlation=corr,restricted_change_db=loud(small[start:end])-full))
    mid=loud(mono)
    worst=min(checks,key=lambda t:t['mono_change_db'])
    events=[]
    for cue in jsonread(V/(key+'-cues.json')):
        name=cue['source']
        if not (name.startswith('dot') or name in ('triplet.wav','mouse.mp3','cap.mp3')):continue
        t=cue['frame']/60.
        pre=at(small,t-.186,t-.061)
        center=at(small,t-.018,t+.109)
        whole=at(y,t-.018,t+.109)
        events.append(dict(action=cue['action'],time=t,before=loud(pre),at=loud(center),stereo=loud(whole),
                           narrow_peak=dbfs(np.max(abs(center))),balance_lr_db=line(whole)))
    report=dict(method='Stereo and averaged mono. Active 400 ms windows excluding RMS below -50 dBFS. Separate 185–7100 Hz test at -12 dB gain for listening.',
                mix_sha256=digest(source),global_stereo=loud(y),global_mono=mid,side=loud(side),crest=dbfs(np.max(abs(y)))-loud(y),
                global_lr=line(y),worst_mono=worst,windows=checks,events=events)
    save(V/(key+'-translation.json'),report)
    for name,start,end in [('open',0.,6.72),('key',12.46,18.64),('words',19.96,26.83),('bullets',27.1,33.2),('close',35.52,43.5)]:
        out=at(small,start,end).copy()
        trim(out[:,None],.008 if start else .0,.043)
        sf.write(C/(key+'-ear-'+name+'.wav'),out*db(-12.),R,subtype='PCM_24')
    print('Stereo',line(y),'mono',mid,'side',loud(side),'crest',report['crest'])
    print('Least coherent',worst)
    for e in events:
        print(f"{e['time']:6.3f} {e['action']:30} {e['at']:6.1f} delta {e['at']-e['before']:+5.1f}")

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--key',default='a3')
    audit(p.parse_args().key)

