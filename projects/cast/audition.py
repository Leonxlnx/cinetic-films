"""Private audition lab. Resolve the artist's feel before assigning pictures.
Positive spectral growth, metrical phase estimates and audible contrast excerpts.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()

import subprocess, json, wave
import numpy as np
from scipy import fft,signal

SR = 16000
FR = 100
HOP = SR//FR
AUDIO = ROOT/'audio'
REF = ROOT/'ref'


def level(v):
    return float(np.mean(v*v)**.5)


def read(path,sr=SR,channels=1,start=0,length=None):
    cmd = ["ffmpeg","-v","error","-nostdin","-threads","1","-filter_threads","1","-ss",str(start),"-i",str(path)]
    if length is not None:
        cmd += ["-t",str(length)]
    cmd += ["-vn","-ac",str(channels),"-ar",str(sr),"-f","f32le","pipe:1"]
    arr = np.frombuffer(subprocess.check_output(cmd),dtype="<f4")
    return arr if channels==1 else arr.reshape((-1,channels))


def write(path,a,sr):
    with wave.open(str(path),"w") as w:
        w.setnchannels(1 if a.ndim==1 else a.shape[1])
        w.setframerate(sr)
        w.setsampwidth(2)
        w.writeframes((np.clip(a,-1,1)*32766).astype("<i2").tobytes())


def bands(x):
    # Bounded batches. Do not retain spectra or source PCM on disk.
    win = np.hanning(640).astype(np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(x,640)[::HOP]
    a = []
    prev = np.zeros((1,321),dtype=np.float32)
    for k in range(0,len(frames),1024):
        z = np.abs(fft.rfft(frames[k:k+1024]*win,workers=1))
        z = np.log1p(1.7*z)
        d = np.maximum(0,np.diff(z,axis=0,prepend=prev))
        prev = z[-1:]
        a.append(np.array([m[:,lo:hi].mean(axis=-1) for m in (z,d) for lo,hi in ((1,6),(6,18),(18,100),(100,311))]))
    a = np.hstack(a)
    return a[:4], a[4:]


def grid(v):
    q = np.clip(v / (np.percentile(v,95,axis=1)[:,None]+.001),0,3)
    q -= q.mean(1)[:,None]
    n = q.shape[1]
    # Artist's garage and breakbeat range. Use quarter and eighth note phase.
    amps = np.abs(fft.rfft(q,n=160*6000,axis=1,workers=1))
    bpmi = np.arange(115*160,190*160)
    src = (.9*amps[:,bpmi] + amps[:,bpmi*2] + .42*amps[:,bpmi*4]+.23*amps[:,bpmi//2])
    s = src.sum(0)
    peaks, = signal.find_peaks(s,distance=2*160)[:1]
    peaks = sorted(peaks,key=lambda x:s[x],reverse=True)[:4]
    candidates = [(float(bpmi[p])/160, float(s[p]/s[peaks[0]])) for p in peaks]
    result = candidates[0][0]
    t = np.arange(n)/FR+.02
    beat = 60/result
    phase = (t/beat)%1
    marker = np.sum(q*np.array([.95,1,.65,.5])[:,None],0)
    cells = np.histogram(phase,bins=120,range=(0,1),weights=marker)[0]
    value = np.argmax(sum(np.roll(cells,j) for j in range(-4,5)))
    intercept = (value+.5)/120*beat
    return candidates,intercept


def process(name):
    guard.budget(ROOT,10)
    path=AUDIO/(name+".mp3")
    x = read(path)
    env,flux=bands(x)
    bpms,t0=grid(flux)
    beat=60/bpms[0][0]
    n=len(x)/SR
    centers=np.arange(0,n-10,4*beat)+t0
    energy=np.array([[level(x[int(t*SR):int((t+8*beat)*SR)]),*env[:,int(t*FR):int((t+8*beat)*FR)].mean(1),*flux[:,int(t*FR):int((t+8*beat)*FR)].mean(1)] for t in centers])
    r=energy/(np.percentile(energy,90,axis=0)[None,:]+.0001)
    active = r.dot(np.array([.7,.35,.1,.25,.5,.5,.7,.5,.7]))
    title=" ".join(name.split("-")).title()
    b1=int(np.argmax(active[5:len(active)*2//3])+5)
    change=np.abs(active[4:]-active[:-4])
    b2=int(np.argmax(change[len(active)//3:])+len(active)//3+2)
    if abs(b2-b1)<6:
        b2=int(np.argmax(change[len(active)//2:])+len(active)//2+2)
    # Private audition digest, mono. Hear opening / first unmistakable phrase / strongest later modulation.
    points=[float(centers[0]),float(centers[b1]),float(centers[b2])]
    length=max(8,min(12,int(4.4/beat)))*beat
    excerpts=[]
    for j,t in enumerate(points):
        cut=x[int(t*SR):int((t+length)*SR)].copy()
        cut[:32]*=np.linspace(0,1,32)
        cut[-512:]*=np.linspace(1,0,512)
        excerpts.extend([cut,np.zeros(int(.21*SR),dtype=x.dtype)])
    write(REF/(name+".wav"),np.concatenate(excerpts),SR)
    result = dict(name=name,seconds=n,bpm=bpms,rough_first=t0,audition=points,clip_seconds=length,
                  order=["rms","bass","body","presence","air","bass attack","body attack","present attack","air attack"],
                  movement=[[round(t,4)]+[round(y,4) for y in row] for t,row in zip(centers,energy)])
    print(name,round(n,2),[(round(b,3),round(s,2)) for b,s in bpms],round(t0,4),"audition",[round(a,2) for a in points],flush=True)
    (REF/(name+".json")).write_text(json.dumps(result,indent=2),"utf8")


if __name__=="__main__":
    for name in sys.argv[1:] or ("master-key","cloud-11","superwave","relativity"):
        process(name)
