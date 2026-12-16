"""First light. Two touch textures, one authentic aerial event, and a continuous music edit."""
from score import *
from score_cues import *
import json, math, functools
import soundfile as sf
from scipy import signal,ndimage
from fractions import Fraction
import pyloudnorm as pyln

HOP=SR//60
LOUDEST=-1.98
GOAL=-14.54
TAKE_ROOT=ROOT/'audio'
MIX=ROOT/'build'/'mix.wav'

def db(a):return 20*np.log10(max(1.e-10,float(a)))
def gain(z):return 10**(z/20)
def metric(samples):return float(pyln.Meter(SR).integrated_loudness(samples))

@functools.lru_cache(maxsize=32)
def piece(name,speed):
    k,at_src,length,leadms,high=TAKES[name]
    path=TAKE_ROOT/(f'{k:04}.wav' if k!=778358 else '778358.mp3')
    with sf.SoundFile(path) as take:
        sr=take.samplerate
        lead=round(leadms*sr/1000)
        start=round(at_src*sr)-lead
        take.seek(start)
        x=take.read(lead+round(length*sr),always_2d=True,dtype='float64').mean(1)
    if name=='flame':
        # The opening hiss and the trailing falloff come from the same take.
        # Bring its actual fall onto the bright cut through the mouth of 109.
        with sf.SoundFile(path) as take:
            take.seek(round(16.91*sr))
            tail=take.read(round(.70*sr),always_2d=True,dtype='float64').mean(1)
        n=round(.888*sr)+lead
        blend=round(.122*sr)
        a=np.linspace(0,np.pi/2,blend)
        x[n:n+blend]=x[n:n+blend]*np.cos(a)+tail[:blend]*np.sin(a)
        x[n+blend:]=tail[blend:len(x)-n]
        # The ignition stays in context until we are looking into the envelope.
        x*=np.interp(np.arange(len(x))/sr,[0,.09,.75,1.08,1.33,1.51],[.38,.67,.59,.95,1,.04])
    low=8200 if k==778358 else 14800 if k in (11,2818) else 11900
    y=signal.sosfilt(signal.butter(2,[high,low],btype='bandpass',fs=sr,output='sos'),x)
    r=Fraction(SR/(sr*speed)).limit_denominator(650)
    y=signal.resample_poly(y,r.numerator,r.denominator,window=('kaiser',7.4))
    lead=round(lead*float(r))
    fade=min(round(.002*SR),max(1,lead-6))
    t=np.arange(len(y))
    off=min(round(.045*SR),max(round(.014*SR),len(y)//3))
    y*=np.sin(np.clip(np.minimum(t/fade,(len(y)-1-t)/off),0,1)*np.pi/2)**2
    return y/max(1.e-8,np.max(np.abs(y))),lead

def event_audio(evt):
    s,lead=piece(evt.take,evt.speed)
    az=(1+evt.pan)*np.pi/4
    lr=np.array((math.cos(az),math.sin(az)))*np.sqrt(2.)
    data=(s[:,None]*lr[None,:]*gain(evt.level)).astype(np.float32)
    return data,evt.frame*HOP-lead+round(evt.offset*.001*SR),lead

def true_peak_milliseconds(x):
    # Four times oversampled, with overlap at each boundary. No sample holds.
    assert len(x)%48==0
    values=[]
    for start in range(0,len(x),SR):
        left=max(0,start-144)
        end=min(len(x),start+SR)
        b=signal.resample_poly(x[left:end+144],4,1,axis=0,window=('kaiser',8.4))
        s=b[(start-left)*4:(end-left)*4]
        values.append(np.max(np.abs(s.reshape(-1,4*48*2)),1))
    return np.concatenate(values)
def limit(master):
    # Stereo-linked gain at short isolated peaks. Hold the full transient,
    # then recover smoothly before the next percussive subdivision.
    tp=true_peak_milliseconds(master)
    below=np.minimum(1,gain(LOUDEST)/np.maximum(.001,tp))
    before=ndimage.minimum_filter1d(below,11,origin=-5,mode='nearest')
    after=ndimage.minimum_filter1d(before,32,origin=15,mode='nearest')
    env=np.minimum(before,ndimage.gaussian_filter1d(after,3.,mode='nearest'))
    v=np.interp(np.arange(len(master))/48,np.arange(len(env)),env)
    return (master*v[:,None]).astype(np.float32),db(below.min())
def compose():
    guard.budget(ROOT)
    music_track=music()
    foley=np.zeros_like(music_track)
    ducks=np.zeros(len(music_track))
    ledger=[]
    for cue in events():
        row={'frame':cue.frame,'action':cue.action}
        if cue.take:
            s,start,lead=event_audio(cue)
            foley[start:start+len(s)]+=s
            row.update(take=cue.take,onset_sample=start+lead,offset_ms=cue.offset)
            if cue.take not in ('flame','wind') and not cue.take.startswith('key'):
                pre=start+lead-round(SR*.017)
                span=round(SR*.087)
                v=np.linspace(-.017,.070,span)
                envelope=np.exp(-np.abs(v)/np.where(v<0,.008,.036))
                ducks[pre:pre+span]=np.maximum(ducks[pre:pre+span],envelope*.59)
        elif cue.music_beat:
            row.update(beat=cue.music_beat,source_beat=cue.music_beat+(REMOVE if cue.music_beat>=OUT_BEAT else 0))
        ledger.append(row)
    assembled=music_track*gain(-ducks)[:,None]+foley
    del music_track,ducks
    raw=metric(assembled)
    pump=GOAL-raw
    for _ in range(2):
        result,lim=limit(assembled.astype(np.float32)*gain(pump))
        level=metric(result)
        if abs(level-GOAL)<.055:break
        pump+=GOAL-level
    peaks=true_peak_milliseconds(result)
    summary={
        'input_LUFS':round(raw,3),'gain_db':round(pump,3),'limiter_maximum_reduction_db':round(-lim,3),
        'integrated_LUFS':round(level,3),'true_peak_dbTP':round(db(np.max(peaks)),3),
        'sample_peak_dbfs':round(db(np.max(np.abs(result))),3),
        'mono_fold_db':round(db(np.sqrt(np.mean(result.mean(1)**2)/np.mean(result**2))),3),
        'correlation':round(float(np.corrcoef(result.T)[0,1]),5),'sample_rate':SR,
        'frames':len(result)//HOP,'events':len(ledger),'fx':sum('take' in c for c in ledger)}
    assert len(result)==45*SR and np.isfinite(result).all() and np.max(np.abs(result))<1
    print(summary,flush=True)
    (ROOT/'build').mkdir(exist_ok=True)
    (ROOT/'cues.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False),'utf-8')
    sf.write(MIX,result,SR,subtype='PCM_24')
    sf.write(ROOT/'build'/'contact-stem.wav',foley,SR,subtype='PCM_24')
    (ROOT/'proof'/'mix.json').write_text(json.dumps(summary,indent=2),'utf-8')
    return result
if __name__=='__main__':compose()

