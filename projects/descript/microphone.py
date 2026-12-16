"""Inspect the actual recordings. All times in integer 48 kHz sample frames."""
from common import *
import cut,score
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d,maximum_filter1d

def physical(name,start=0,end=None):
    """Read the required physical recording and return its absolute timebase."""
    with sf.SoundFile(SOURCE/(name+'.mp3')) as f:
        sr=f.samplerate
        # Land on a whole second at the source rate to avoid a hidden phase.
        head=max(0,math.floor(start-.05))
        stop=min(f.frames,math.ceil((end+.06)*sr)) if end else f.frames
        f.seek(head*sr)
        d=f.read(stop-head*sr,dtype='float32',always_2d=True)
    if sr!=SR:
        k=math.gcd(sr,SR)
        d=signal.resample_poly(d,SR//k,sr//k,axis=0).astype('f')
    a=round(start*SR)
    b=round(end*SR) if end else None
    d=d[a-head*SR:b-head*SR if b else None]
    return a,d

def timed(name,start,end):
    return physical(name,start,end)[1]

def attacks(v,sample0,step=.038,dr=29):
    mono=v.mean(axis=1)
    d=np.diff(mono,prepend=mono[0])
    # Energy in one millisecond, emphasizing attack and rejection of room tone.
    n=len(mono)//48
    sn=np.sqrt(np.mean(mono[:n*48].reshape(n,48)**2,axis=1))
    top=np.sqrt(np.mean(d[:n*48].reshape(n,48)**2,axis=1))
    env=np.hypot(sn,1.52*top)
    m=np.max(env)
    peaks=signal.find_peaks(env,distance=round(step*1000),height=m*gain(-dr),
                             prominence=m*gain(-dr-2))[0]
    hits=[]
    for p in peaks:
        l=max(0,p*48-36*48);r=min(len(mono),(p+48)*48)
        where=max(0,p-24)
        bg=np.maximum(.000001,np.quantile(env[where:p+1],.17))
        th=max(bg*2.7,env[p]*gain(-18.5))
        lo=p
        while lo>where and env[lo]>th:lo-=1
        onset=(lo+1)*48 if lo<p else p*48
        pos=onset+sample0
        peak=int(l+np.argmax(abs(mono[l:r]))+sample0)
        power=abs(np.fft.rfft(mono[l:r]*np.hanning(r-l)))
        freq=np.fft.rfftfreq(r-l,1/SR)
        center=np.average(freq,weights=power**1.41)
        hits.append((round(float(pos/SR),4),int(pos),round(float(db(env[p])),2),
                    round(float(center)),round(float(db(env[p]/bg)),1),peak))
    return hits

def profile():
    cuts=[('keyboard',52,60),('keyboard',81,86.70),('catch',0,8.76),
          ('paper',0,1),('audience',1.9,5.25)]
    data={}
    auditions=[]
    for n,a,b in cuts:
        guard.budget(ROOT,10)
        s,x=physical(n,a,b)
        events=attacks(x,s,.065 if n!='paper' else .032,21)
        print(n,a,'max rms',round(db(rms(x)),2),'onset dB Hz contrast',flush=True)
        for t,ms,pk,hz,ctr,peak in events:
            if ctr<39 or n=='keyboard':continue
            print(f'{t:6.3f} {pk:5.1f} {hz:4} {ctr:4.1f}')
        data[n+'-'+str(a)]=events
        z=x.mean(axis=1)
        z=z*(.72/np.max(np.abs(z)))
        auditions.extend((z,np.zeros(round(.4*SR),'f')))
    sf.write(RESEARCH/'fx-wide.wav',np.concatenate(auditions),SR,subtype='PCM_16')
    dump(RESEARCH/'foley-onsets.json',data)

def measure(x):
    import pyloudnorm as pyln
    energy=pyln.Meter(SR).integrated_loudness(x)
    tp=0.
    for i in range(0,len(x),SR*4):
        high=signal.resample_poly(x[max(0,i-1024):i+SR*4+1024],4,1,axis=0,
                                  window=('kaiser',9.2))
        tp=max(tp,np.max(abs(high)))
    return dict(integrated=round(float(energy),3),peak=round(float(db(abs(x).max())),3),
                dBTP=round(float(db(tp)),3),rms=round(float(db(rms(x))),3))

def probe_music():
    m,sr=sf.read(BUILD/'music.wav',dtype='float32',always_2d=True)
    assert sr==SR
    initial,sr=sf.read(BUILD/'score.wav',dtype='float32',always_2d=True)
    assert sr==SR
    print('prelim',measure(initial),'music',measure(m),flush=True)
    for t,order in score.PLAY:
        y=initial[t*SPF:(t+cut.duration(order))*SPF]
        print(t,'voice',measure(y),flush=True)
    mono=m.mean(axis=1)
    slope=np.diff(mono,prepend=mono[0])
    def flux(z):
        count=round(.001*SR)
        bins=z.reshape(-1,count)
        envelope=np.sqrt(np.mean((bins.astype('f'))**2,axis=1)+1e-12)
        avg=uniform_filter1d(envelope,7)
        before=np.r_[np.zeros(13),avg[:-13]]
        return (np.maximum(avg-before,0))**.61
    bright=flux(slope)
    body=flux(mono)
    total=bright/rms(bright)+body/rms(body)
    times=signal.find_peaks(total,distance=54)[0]
    events=np.c_[times/1000*60,total[times],bright[times]/rms(bright),body[times]/rms(body)]
    dump(RESEARCH/'mix-pulses.json',events.tolist())
    selected=events[events[:,1]>3.7]
    print('musical attacks down to the frame')
    for sec in range(0,45,5):
        e=selected[(selected[:,0]>=sec*60)&(selected[:,0]<(sec+5)*60)]
        print(sec,'s',','.join(str(round(float(x[0]),1)) for x in e))
    v=cut.source()
    print('first 24 ms envelopes')
    for key,c in cut.TAKES.items():
        s=c.a*SPF;x=v[s:s+4800]
        bins=x.reshape(-1,240)
        print(key,c.a,'max in 5ms',db(np.max(np.abs(bins),axis=1)).round().astype(int).tolist())
    dump(RESEARCH/'score-level.json',measure(initial))

if __name__=='__main__':
    profile()
    probe_music()
