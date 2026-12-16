"""Artist shortlist, audition sections, onset and tempo estimates for image timing."""
from desk import *
import numpy as np
import soundfile as sf
from scipy import signal
SR=16000
def pcm(f,sr=SR,ac=1):
    raw=ff(['-i',f,'-vn','-ar',sr,'-ac',ac,'-f','f32le','pipe:1'],stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw,'<f').reshape(-1,ac).squeeze().copy()
def energy(x,ms=5,sr=SR):
    hop=int(ms*sr/1000); n=int(len(x)//hop)
    return np.sqrt(np.mean(np.square(x[:n*hop].reshape(n,hop)),axis=1)+1e-10)
def analyze(x):
    def filt(x,f):return signal.sosfilt(signal.butter(2,f,fs=SR,output='sos'),x)
    low=filt(x,124);hi=x-filt(x,3100)
    bass=energy(low)
    dry=energy(hi)
    total=energy(x)
    def attack(x):
        band=x/(np.quantile(x,.9)+1e-7)
        g=np.log(.2+band)
        onset=np.maximum(0,(g[2:]-g[:-2]))
        return np.pad(onset,(2,0))
    impulse=1.1*attack(bass)+.85*attack(total)+.65*attack(dry)
    z=signal.correlate(impulse-impulse.mean(),impulse-impulse.mean(),mode='full')[len(impulse)-1:]
    z=z/z[0]
    def corr(t):
        return np.interp(t,np.arange(len(z)),z)
    period=12000/np.arange(76,197,.02)
    merit=sum(corr(period*j)/np.sqrt(j) for j in (1,2,3,4,8))+.4*corr(period*.5)
    peaks=signal.find_peaks(merit,distance=350)[0]
    pick=peaks[(-merit[peaks]).argsort()[:4]]
    bpm=np.round(12000/period[pick],2)
    summary={}
    for i,arr in enumerate([bass,dry,total,impulse]):
        n=len(arr)//800
        vals=(arr[:n*800].reshape(n,800)**2).mean(axis=-1)**.5
        col=' .:!-+=%#X'
        summary[['bass','dry','full','onsets'][i]]=''.join(col[j] for j in np.clip(np.round((vals/np.percentile(vals,95))*(len(col)-1)),0,len(col)-1).astype(int))
    return dict(duration=len(x)/SR,bpm=bpm.tolist(),strength=np.round(merit[pick],3).tolist(),chart=summary), (bass,dry,total,impulse)
def level(x,target=.109):
    return np.clip(x*min(target/(np.mean(x*x)**.5+1e-6),.975/(np.abs(x).max()+1e-7)),-1.,1.)
def fragment(x,t,duration):
    y=level(x[int(t*SR):int(t*SR)+round(duration*SR)])
    fade=np.linspace(0,1,160)
    y[:160]*=fade;y[-160:]*=fade[::-1]
    return np.r_[y,np.zeros(int(SR*.19))]
def compare():
    meta={}
    for name,row in read(N/'songs.json').items():
        f=M/f'{name}.mp3'
        if not f.exists():continue
        x=pcm(f)
        summary,bands=analyze(x)
        length=len(x)/SR
        parts=[fragment(x,length*p,5.75) for p in (.135,.37,.71)]
        sf.write(P/f'{name}.wav',np.concatenate(parts),SR)
        print(name,row['song'],int(length),summary['bpm'],summary['strength'],flush=True)
        meta[name]={**row,**summary}
        np.savez_compressed(M/f'{name}.npz',*[a.astype('f') for a in bands])
    save(N/'audition.json',meta)
if __name__=='__main__':compare()
