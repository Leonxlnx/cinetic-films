"""An audible onset is a local increase, independent of tape alignment.

The output of this test helps choose motion accents. It is intentionally
separate from the original recording match, which tests edit accuracy.
"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
from meter import C, write_json, db, rms, np, sf, signal
from contacts import CUES
from timing import R, SPF, f, sm

def envelope(x,at=0):
    if at:
        sig=signal.butter(2,at,fs=R,btype='highpass',output='sos')
        x=signal.sosfilt(sig,x,axis=0)
    return np.mean(np.square(x.reshape(-1,24,2)),axis=(1,2),dtype=np.float64)

def contact(x,marker):
    # Read half-millisecond cells and measure the next 3 ms against
    # the previous 11 ms. Exclude one transition cell on either side.
    w=x[marker-48*66:marker+48*66]
    indices=np.arange(132-60,132+61)
    all_events=[]
    at_zero=[]
    for tag,hz in [('pressure',0),('consonant',340),('air',4100)]:
        env=envelope(w,hz)
        def integrate(delta,n):
            return 10*np.log10(1e-14+np.mean(env[(indices+delta)[:,None]+np.arange(n)[None,:]],1))
        before=integrate(-23,22)
        attack=integrate(0,6)
        evidence=np.clip(attack-before,-75,75)
        # Refrain from classifying a faint high pass tail as an attack.
        # Rank nearby crests by their measured rise and absolute strength.
        score=evidence+np.minimum(0,.61*(attack+36))
        at_zero.append((tag,round(float(attack[60]),2),round(float(evidence[60]),2)))
        where=signal.find_peaks(score,height=3,distance=11)[0]
        for j in where:
            if attack[j]<-47:continue
            distance=.5*float(indices[j]-132)
            all_events.append(dict(band=tag,rms_db=round(float(attack[j]),2),
                increase_db=round(float(evidence[j]),2),before_db=round(float(before[j]),2),
                priority=round(float(score[j])-.34*abs(distance),3),event_ms=distance))
    all_events.sort(key=lambda x:x['priority'],reverse=True)
    return dict(feature=all_events[0] if all_events else None, at_zero=at_zero)

def measure(x,save,show=True):
    rows=[]
    for cue in CUES:
        q=cue[0]
        k=f(q)
        y=contact(x,sm(q))
        a=y['feature']
        line=dict(beat=q,frame=k,action=cue[1],**y)
        if a is not None:
            value=a['event_ms']+(sm(q)-k*SPF)/48.
            line['frame_difference_ms']=round(value,3)
            if show:print(f"{k:4d} {q:6.2f} {a['band']:10s} {a['increase_db']:5.1f} dB {a['rms_db']:5.1f} dBFS {a['event_ms']:5.1f} ms  {value:5.1f} ms")
        elif show:print(f'{k:4d} {q:6.2f} no independent hit',y['at_zero'])
        rows.append(line)
    if save:
        write_json(P/'proof'/f'{save}-attacks.json',dict(
            method='Positive changes from 11 ms to 3 ms RMS in the full signal and two higher bands. '
                'At least 3 dB of increase and -47 dBFS are required. Favor stronger changes near '
                'the musical landmark within a 30 ms window. A null feature means a sustained musical '
                'position without a distinct nearby attack in these bands. Frame difference is the '
                'best nearby rise relative to the marked image in milliseconds, positive when late.',
            results=rows))
    strong=[k for k in rows if k['feature'] is not None]
    near=[k for k in strong if abs(k['frame_difference_ms'])<=1000/60]
    return dict(total=len(rows),with_attack=len(strong),within_frame=len(near),
                other_frames=[k['frame']for k in rows if k not in near])
if __name__=='__main__':
    guard.budget(P,10)
    name=sys.argv[1] if len(sys.argv)>1 else 'program'
    print('frame beat band    rise level     beat dx   picture dx')
    x=sf.read(C/f'{name}.wav',dtype='float32')[0]
    print(measure(x,name))
