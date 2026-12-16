"""A level-matched set of very short private listening takes."""
from base import *
import numpy as np
import soundfile as sf
from scipy import signal
import subprocess as sp
def capture(p,start,length,rate=24000):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-ss',str(start),'-i',str(p),'-t',str(length),'-vn','-ac','2','-ar',str(rate),'-threads','1','-f','f32le','-']
    y=np.frombuffer(sp.check_output(cmd),np.float32).reshape(-1,2).copy()
    if not len(y):raise ValueError((p,start,length))
    return y
def audition(p):
    sr=12000
    y=capture(p,0.,360.,sr)
    x=y.mean(axis=1)
    n=len(x)//120
    x=x[:n*120]
    loud=10*np.log10(1.e-10+(x.reshape(n,120)**2).mean(axis=-1))
    records=[]
    for band in ((38,140),(280,2200),(2500,5700)):
        a=signal.sosfilt(signal.butter(3,band,'bandpass',fs=sr,output='sos'),x)
        h=np.sqrt(1.e-9+(a.reshape(n,120)**2).mean(axis=-1))
        onset=np.maximum(.0,np.diff(h,prepend=h[0]))
        records.append(onset/(np.percentile(onset,99.5)+1.e-7))
    attacks=np.mean(records,axis=0)
    ac=signal.correlate(attacks-attacks.mean(),attacks-attacks.mean(),mode='full',method='fft')[len(attacks)-1:]
    candidates=np.arange(34,81)
    score=np.sum(np.array([ac[k*candidates]/k**.55 for k in (1,2,3,4)]),axis=0)
    bpm=6000/candidates[np.argmax(score)]
    points=[max(1.0,n*.0018),max(1.,n*.0053)]
    pieces=[]
    for s in points:
        clip=y[round(sr*s):round(sr*(s+4.0))].copy()
        clip*=.121/max(.005,np.sqrt((clip**2).mean()))
        clip*=min(1.,.945/np.max(abs(clip)))
        fade=np.sin(np.linspace(0,np.pi/2,1152))[:,None]**2
        clip[:len(fade)]*=fade
        clip[-len(fade):]*=fade[::-1]
        pieces.append(clip)
    sf.write(SEE/(p.stem+'-hear.wav'),np.vstack(pieces),sr)
    save(SEE/(p.stem+'-timing.json'),dict(track=p.name,seconds=n*.01,bpm=float(bpm),points=points,levels=np.round(loud,2).tolist(),attack=np.round(attacks,4).tolist()))
    print(p.stem,n*.01,round(bpm),flush=True)
if __name__=='__main__':
    for p in sorted(AUDIO.glob('*.mp3')):
        room()
        if not (SEE/(p.stem+'-hear.wav')).exists():audition(p)
