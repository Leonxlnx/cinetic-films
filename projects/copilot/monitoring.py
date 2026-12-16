"""Identify the loudest short tonal effects and compare key motion in mono."""
from score import *
from audit_mix import recover
import argparse

def rms(x):
    return float(10.*np.log10(max(1.e-14,float(np.mean(x*x)))))
def small(x):
    # A phone-sized bandwidth is a repeatable comparison, not a device model.
    filt=signal.butter(3,(235.,7250.),btype='bandpass',fs=SR,output='sos')
    return signal.sosfilt(filt,x.mean(1)).astype('f4')

def focus(mix,gain):
    bed=small(mix.song*gain[:,None])
    touch=small(mix.sfx*gain[:,None])
    total=bed+touch
    events=[('Select',375),('Digit 1',397),('Digit 2',408),('Gutter',763),
            ('First Tab',1006),('Second Tab',1548),('Rib',1599),
            ('Count',1650),('Seat',1700),('Final seam',2477)]
    data=[]
    for label,q in events:
        pos=q*TICK
        for ms in (8,28,72):
            radius=round(ms*.0005*SR)
            b=slice(pos-radius,pos+radius)
            source=rms(bed[b]);impact=rms(touch[b])
            data.append(dict(label=label,frame=q,duration_ms=ms,
                             total_db=round(rms(total[b]),3),bed_db=round(source,3),
                             tap_db=round(impact,3),tap_over_bed=round(impact-source,3)))
    return data

def narrow(mix,gain,notes):
    def window(x):
        f,t,z=signal.stft(small(x*gain[:,None]),SR,nperseg=1536,noverlap=1296,boundary='zeros')
        keep=(f>=1900.)&(f<7400.)
        return f[keep],t,np.abs(z[keep])
    hz,t,foreground=window(mix.sfx)
    _,_,music=window(mix.song)
    bright=np.floor(np.minimum(300.,hz*.025)/(SR/1536.)).astype(int)
    # Isolate a stable high tone against its surrounding bands, its musical
    # masking and a local level threshold. Keep the peaks at least .23 s apart.
    level=20.*np.log10(np.maximum(1.e-7,foreground))
    song=20.*np.log10(np.maximum(1.e-7,music))
    cluster=ndimage.maximum_filter1d(song,11,axis=0)
    sustain=ndimage.uniform_filter1d(level,9,axis=1)
    delta=ndimage.uniform_filter1d(level-cluster,7,axis=1)
    local=level-ndimage.uniform_filter1d(level,27,axis=0)
    score=sustain+.22*np.clip(delta,-12.,24.)+.3*np.clip(local,-8.,18.)
    positions=signal.find_peaks(score.max(0),distance=46)[0]
    hits=[]
    for j in sorted(positions,key=lambda p:-score[:,p].max())[:16]:
        slot=int(score[:,j].argmax())
        n=float(t[j])
        candidates=[q for q in notes if abs(q['time']-n)<.13 and q['frame']>0]
        hits.append(dict(seconds=round(n,3),hertz=int(hz[slot]),frame=round(n*60.),
            magnitude_db=round(float(level[slot,j]),3),relative_music_db=round(float(delta[slot,j]),3),
            salience=round(float(score[slot,j]),3),nearby=[q['action'] for q in candidates]))
    return hits

def profile(tag):
    mix,notes,gain,error=recover(tag)
    points=focus(mix,gain)
    tones=narrow(mix,gain,notes)
    data=dict(mono_band_hz=[235,7250],points=points,upper_tones=tones,monitor_residual_dbfs=error)
    name=tag or 'final'
    (ROOT/'research'/(name+'-phones.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
    for row in points:
        if row['duration_ms']==28:print(row['frame'],row['label'],row['tap_over_bed'],flush=True)
    for row in tones[:6]:print(row['frame'],row['hertz'],row['relative_music_db'],row['nearby'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='')
    profile(p.parse_args().tag)
