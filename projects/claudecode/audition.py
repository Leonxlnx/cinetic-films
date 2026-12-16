"""Audio auditions. Run through queue. Short sections and matched level before choosing."""
from source import *
import numpy as np
import scipy.signal as sg
import soundfile as sf
import pyloudnorm as pyln

def decode(filename,sr=48000,channels=2):
    b=subprocess.check_output(['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(filename),'-vn',
          '-filter_threads','1','-ar',str(sr),'-ac',str(channels),'-f','f32le','pipe:1'])
    return np.frombuffer(b,dtype=np.float32).reshape(-1,channels).copy()
def select(x,t,L,sr):
    a=round(t*sr)
    return x[a:a+round(sr*L)].copy()
def fades(x,start=0.005,end=.014,sr=48000):
    for region,t in ((x,start),(x[::-1],end)):
        n=min(len(x),round(t*sr))
        if n>0:
            w=np.sin(np.linspace(0,np.pi/2,n))**2
            region[:n]*=w[:,None] if region.ndim==2 else w
    return x
def db(g):return 10**(g/20)
def level(x,sr=48000,target=-17):
    m=pyln.Meter(sr).integrated_loudness(x)
    return x*min(db(target-m),.92/max(abs(x).max(),1e-5))

def sketch(y,sr):
    a=y.mean(axis=1)
    n=round(sr*.02)
    a=a[:len(a)//n*n].reshape(-1,n)
    rms=np.sqrt(np.mean(a**2,axis=1))
    onset=np.maximum(0,np.diff(np.log(np.maximum(0.002,rms))))
    ac=sg.correlate(onset-onset.mean(),onset-onset.mean(),method='fft')
    ac=ac[len(ac)//2:]
    p=sg.find_peaks(ac)[0];p=p[(p>14)&(p<46)]
    peaks=p[np.argsort(-ac[p])][:4]
    bpm=(60/(peaks*.02)).round(1)
    scale=rms.max()+1e-5
    blocks=[rms[i:i+100].mean()/scale for i in range(0,len(rms),100)]
    print('tempo hints',bpm,'energy every 2s',''.join(' .:-=+*#%@'[min(9,int(x*15))] for x in blocks))
    return onset

def review(file,out_name=None):
    sr=24000
    y=decode(file,sr)
    dur=len(y)/sr
    print(Path(file).stem,round(dur,2),flush=True)
    onset=sketch(y,sr)
    points=[.09,.4,.7]
    sections=[]
    for p in points:
        region=select(y,dur*p,4,sr)
        sections.append(fades(region,.012,.08,sr))
    z=np.concatenate(sections,axis=0)
    z=level(z,sr)
    name=out_name or Path(file).stem
    sf.write(ROOT/'proof'/f'{name}.wav',z.mean(axis=1),sr)
    print('starts',','.join(str(round(dur*p,2)) for p in points))
    guard.budget(ROOT,10)

if __name__=='__main__':
    for file in sys.argv[1:] or sorted(Path('music').glob('*.mp3')):
        try:review(file)
        except Exception as e:print(e)
    size()

