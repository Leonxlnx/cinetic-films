"""KV short film edit. Version A uses the four-bar Rise demonstration at 26.25s.

This performs an offline audiovisual edit of licensed recordings. The waveform
envelopes, playhead and beat marks in the film use these same windows. Nothing
is imported from or exported to the music service.
"""
from common import *
import soundfile as sf
from scipy import signal
from dataclasses import dataclass
import subprocess as sp
SR=48000
TEMPO=128
BAR=4*60/TEMPO
UNIT=round(BAR*SR)
FILM=45*SR
OFFSET=.05
BPM=(129,128)
TRACK=('Pool','Arena')
DURATION=(135,108)
KEY=('8A','9A')
XFADE=14
OVERLAP=4
RECORDS=(68,4)
FRAME_A=XFADE*112.5
FRAME_B=(XFADE+OVERLAP)*112.5
TIME_A=XFADE*BAR
TIME_B=(XFADE+OVERLAP)*BAR

def clip01(t):return np.clip(t,0.,1.)
def ss(t,a,b):
    v=clip01((t-a)/(b-a))
    return v*v*(3.-2.*v)
def gain(db):return 10.**(db*.05)
def db(amplitude):return 20*np.log10(1.e-14+amplitude)
def loud(a):
    x=sp.run(['ffmpeg','-hide_banner','-nostats','-loglevel','info','-threads','1','-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0','-af','loudnorm=I=-14.5:TP=-1.7:LRA=14:print_format=json','-f','null','-'],input=np.ascontiguousarray(a,dtype='float32').tobytes(),capture_output=True,check=True)
    stats=json.loads('{'+x.stderr.decode('utf-8',errors='ignore').rsplit('{',1)[-1].split('}',1)[0]+'}')
    return {k:float(v) for k,v in stats.items() if k.startswith('input_')}
def printlevels(a):
    print("0.94s bins -dBFS",(-db(np.mean(a.reshape(-1,45000,2)**2,axis=(1,2))**.5)).round().astype(int).tolist())
    print('stereo corr',round(np.corrcoef(a.T)[0,1],3))
    print("peak",db(np.max(abs(a))), "rms",db((a**2).mean()**.5))
def section(song,start_bar,bars,preroll=.035,overrun=.035):
    sr=44100
    rate=BPM[song]
    t0=OFFSET+start_bar*240/rate-preroll*TEMPO/rate
    count=round(bars*UNIT+(preroll+overrun)*SR)
    srcp=H/'recordings'/f'kv-{TRACK[song].lower()}.mp3'
    meta=json.loads(srcp.with_suffix('.json').read_text())
    assert hashlib.sha256(srcp.read_bytes()).hexdigest()==meta['sha256']
    b,sr=sf.read(srcp,start=round(t0*sr),frames=ceil(count/SR*sr*TEMPO/rate)+8,dtype='float32')
    return signal.resample_poly(b,SR*rate,sr*TEMPO,axis=0)[:count].astype('float32')
def filtered(x,freq,order=2):
    sos=signal.butter(order,freq,'lowpass',fs=SR,output='sos')
    return signal.sosfiltfilt(sos,x,axis=0).astype('float32')
def sweep(x,cutoff):
    """Approximate a slow non-resonant LPF by interpolating log-frequency taps."""
    nodes=[36,75,140,270,500,1100,2300,4900,9400,15400,22000]
    f=np.log(np.asarray(nodes,dtype=np.float32))
    w=np.interp(np.log(np.clip(cutoff,36,22e3)),f,np.arange(len(nodes))).astype('float32')[:,None]
    res=np.zeros_like(x)
    for i,c in enumerate(nodes):
        lam=np.maximum(0.,1.-abs(w-i))
        if np.max(lam)>.0:
            res+=(filtered(x,c) if c<22000 else x)*lam
    return res

def endpoints(a,idx=0):
    return float(np.mean(a[:,idx]**2))**.5
def transition(pool,arena):
    """Offline approximation of the documented Overlap / End bass swap / LPF Rise preset."""
    n=OVERLAP*UNIT
    q=np.arange(n,dtype=np.float32)/n
    # Incoming bass is held back until the last eighth of the phrase.
    low1=filtered(pool,194)
    low2=filtered(arena,194)
    mids1=pool-low1
    mids2=arena-low2
    new=sweep(mids2,150+21700*(q**3.78))
    # Retain the outgoing rhythm and peel off the top at the blend.
    old=sweep(mids1,145+21800*(1.-q**7.8))
    # Headroom and the last half beat are tuned for this pair of recordings.
    gather=ss(q,.74,.98)[:,None]
    transfer=ss(q,.927,.995)[:,None]
    v1=(1.-.3*ss(q,.39,.91))[:,None]*(1.-transfer)
    v2=ss(q,0.,.065)[:,None]
    return (v1*old+v2*new*(.84+.16*gather)+low1*(1.-transfer)+transfer*low2)
def strike(dst,x,bar,inpoint=.012,end=.014):
    """Short equal-gain phase joins outside the visual transition."""
    start=round(bar*UNIT);n=round(.035*SR)
    win=np.arange(-n,n,dtype=np.float32)/SR
    cut=slice(start-n,start+n)
    lam=ss(win,-inpoint,end)[:,None]
    dst[cut]=dst[cut]*(1.-lam)+x[:2*n]*lam
    dst[start+n:start-n+len(x)]=x[2*n:]
def waveform_data():
    bars=OVERLAP+2.
    analysis={"bars":OVERLAP,"tempo":TEMPO}
    for idx,track in enumerate(TRACK):
        # One bar of context on each side of the edit, clipped at track end.
        start=RECORDS[idx]-1
        path=H/'recordings'/f'kv-{track.lower()}.mp3'
        x,sr=sf.read(path,dtype='float32')
        length=len(x)/sr
        ns=6144
        points=np.linspace(-1.,OVERLAP+1.,ns,endpoint=False)
        idxs=np.round((points*240/BPM[idx]+OFFSET+RECORDS[idx]*240/BPM[idx])*sr).astype('int64')
        nsamples=round((OVERLAP+2)*240/BPM[idx]*sr/ns)
        y=np.pad(x.mean(axis=1),(0,sr))
        sel=idxs[:,None]+np.arange(nsamples)[None,:]
        s=y[np.clip(sel,0,len(y)-1)]
        amp=np.sqrt(np.mean(s*s,axis=1))
        peaks=np.max(abs(s),axis=1)
        amp=np.minimum(1,amp*.94+peaks*.36)
        amp=np.maximum(amp,.002)**.67
        amp=signal.resample_poly(amp,1,2).clip(0,1)
        analysis[track]=dict(amp=amp.round(4).tolist(),start=OFFSET+RECORDS[idx]*240/BPM[idx],bpm=BPM[idx],duration=length)
    (H/'media/waves.json').write_text(json.dumps(analysis,separators=(',',':')))

def score(variant=0):
    # Bars 0–2 are the filtered instrumental lead in. Bars 2–14 carry the full mix.
    # Bars 14–18 are the preview. Bars 18–22 hear Arena with the full rhythm section.
    # The last two bars include the artist's actual release and natural decaying room.
    pad=round(SR*.035)
    buf=np.zeros((FILM+2*pad,2),np.float32)
    intro=section(0,54,2)*gain(1.)
    buf[:len(intro)-pad]=intro[pad:]
    song1=section(0,56,16)
    strike(buf,song1,2,.0027,.0011)
    song2=section(1,4,8)*gain(1.)
    offset=XFADE*UNIT
    cut=slice(offset,offset+OVERLAP*UNIT)
    if variant==0:
        buf[cut]=transition(buf[cut],song2[pad:pad+4*UNIT])
    else:
        u=np.linspace(0,1,OVERLAP*UNIT,dtype=np.float32)[:,None]
        buf[cut]=buf[cut]*np.cos(u*pi*.5)+song2[pad:pad+4*UNIT]*np.sin(u*pi*.5)
    buf[cut.stop:offset-pad+len(song2)]=song2[pad+4*UNIT:]
    end=section(1,55,2)*gain(1.7)
    strike(buf,end,22,.020,.008)
    out=buf[:FILM]
    # The initial edge is already moving in the original bridge.
    attack=round(SR*.016)
    out[:attack]*=np.sin(np.linspace(0,pi/2,attack))[:,None]**1.5
    out[-SR//4:]*=np.cos(np.linspace(0,pi/2,SR//4))[:,None]
    return out
def store_score(x,name='score-a',target=-14.9,full=False):
    st=loud(x); print(st,flush=True)
    sc=gain(min(target-st['input_i'],-1.7-st['input_tp']))
    dst=H/'review'/f'{name}.wav'
    sf.write(dst,x*sc,SR,subtype='PCM_24')
    printlevels(x*sc)
    print(dst,dst.stat().st_size)
if __name__=='__main__':
    guard.budget(H)
    waveform_data()
    a=score(0)
    store_score(a)
    if '--compare' in sys.argv:
        b=score(1)
        store_score(b,'score-b')
