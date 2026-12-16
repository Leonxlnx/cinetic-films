"""Record-specific timing, bass and pitch-class evidence for this study."""
from common import *
import soundfile as sf
from scipy import signal,fft
NOTES="C Db D Eb E F Gb G Ab A Bb B".split()
CAMELOT=["8B","3B","10B","5B","12B","7B","2B","9B","4B","11B","6B","1B","5A","12A","7A","2A","9A","4A","11A","6A","1A","8A","3A","10A"]
PROFILES=np.array([
    [6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88],
    [6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17],
])
def ranks(mag,names):
    order=np.argsort(mag)[::-1]
    return ', '.join(f'{names[j]} {mag[j]:.2f}' for j in order[:5])
def powers(d):
    return 10*np.log10(1e-14+d)
def chroma(x,sr,n=16384):
    z=x[:len(x)//n*n].reshape(-1,n)
    freq=fft.rfftfreq(n,1/sr)
    valid=(freq>36)&(freq<2000)
    amp=abs(fft.rfft(z*np.hanning(n).astype('float32')[None,:],axis=1,workers=1))[:,valid]
    midi=69+12*np.log2(freq[valid]/440)
    peak=(amp>np.roll(amp,1,1))&(amp>=np.roll(amp,-1,1))
    v=np.exp(-((midi-np.rint(midi))/.33)**2)
    bands=np.round(midi).astype(int)%12
    vec=np.stack([((amp*peak)**.84)[:,bands==j] @ v[bands==j] for j in range(12)],axis=1)
    pitch=vec.mean(0)
    profiles=np.stack([np.roll(z,i) for z in PROFILES for i in range(12)])
    corr=[np.corrcoef(pitch,z)[0,1] for z in profiles]
    print(ranks(pitch/pitch.max(),NOTES))
    print(ranks(corr,[f"{NOTES[i%12]}{'m' if i>=12 else ''}/{CAMELOT[i]}" for i in range(24)]))
    spec=amp.mean(0)
    print('Strong', [(round(freq[valid][i],1),NOTES[bands[i]]) for i in np.argsort(spec)[-12:]])
    return vec
def inspect(track,bpm):
    x,sr=sf.read(H/'recordings'/f'kv-{track}.mp3',dtype='float32')
    x=x.mean(axis=1)
    print(track,sr,len(x)/sr,'first ms',np.nonzero(abs(x)>.01)[0][0]/sr*1000)
    ch=chroma(x,sr)
    hop=round(sr*.003)
    frames=len(x)//hop
    bands=[]
    for f0,f1 in [(25,125),(130,400),(5000,15000)]:
        y=signal.sosfilt(signal.butter(3,[f0,f1],btype='bandpass',fs=sr,output='sos'),x)
        bands.append(np.sqrt(np.mean(np.square(y[:hop*frames].reshape(-1,hop)),axis=1)))
    mag=np.stack(bands,axis=1)
    hopsec=hop/sr
    bass=mag[:,0]
    kick=signal.find_peaks(bass,distance=int(.35/hopsec),prominence=np.percentile(bass,80)*.89)[0]*hopsec
    tick=60/bpm
    print('bass peaks', np.round(kick[:16],4),np.round((kick%tick)[:16],4))
    t=np.arange(len(mag))*hopsec
    for i in [0,8,16,24,32,40,48,56,64]:
        a=4*i*tick
        if a>=len(x)/sr:continue
        row=np.linspace(a,min(t[-1],a+32*tick),1500)
        ph=np.linspace(-.025,.075,101)
        hp=np.arange(0,32*tick,tick)[:,None]+ph[None,:]+a
        idx=(hp/hopsec).astype(int).clip(0,frames-1)
        vals=mag[idx]
        y=vals.mean(axis=0)
        print(f'{i:2},t={a:.3f}  mean db',{k:round(powers(np.mean(v**2)),1) for k,v in zip('BLH',mag.clip(0,1)[round(a/hopsec):round((a+32*tick)/hopsec)].T)},'high slope',round(ph[np.argmax(np.diff(y[:,2],n=1))],4),'peak',round(ph[np.argmax(y[:,2])],4),'bass peak',round(ph[np.argmax(y[:,0])],4))
    db=np.log10(1e-5+mag)
    for i in range(0,int(t[-1]/tick/4)+1):
        a=4*i*tick
        stop=min(a+4*tick,t[-1])
        b=mag[round(a/hopsec):round(stop/hopsec)]
        v=ch[round(a*sr/16384):max(round(a*sr/16384)+1,round(stop*sr/16384))]
        bins=np.sqrt(np.mean(b**2,axis=0))
        logits=' '.join(NOTES[i] for i in np.argsort(v.mean(0))[-3:][::-1]) if len(v) else '-'
        if i%4==0 or i<4 or stop>=t[-1]-20:
            fmt=' '.join(f'{x:4.1f}' for x in powers(bins**2))
            print(f' {i:02} {a:7.3f} {fmt}   {logits}')
    np.savez_compressed(H/'review'/f'{track}.npz',mag=mag,t=t,ch=ch,sr=sr)
if __name__=='__main__':
    guard.budget(H)
    inspect('pool',129)
    inspect('arena',128)
