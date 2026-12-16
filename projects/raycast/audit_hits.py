"""Additional stereo agreement checks for footsteps in the bass line."""
from project import *
from mix import cut,score,RATE
from scipy import signal
import numpy as np

def clip(start,end):
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','1',
         '-ss',str(start),'-t',str(end-start),'-i',D/'scratch/aac-test.m4a',
         '-vn','-filter_threads','1','-ar',RATE,'-ac','2','-f','f32le','-']
    return np.frombuffer(qrun(cmd,stdout=sp.PIPE).stdout,dtype='<f4').reshape(-1,2)

def weighted(mix,take,target,point,find_hit):
    anchor=round(target*RATE)
    start=max(0,anchor-round(.32*RATE))
    end=min(len(mix),anchor+round(.425*RATE))
    mono_psd=signal.welch(mix[start:end],fs=RATE,nperseg=1536,noverlap=1024,axis=0)
    freq=mono_psd[0]
    power=mono_psd[1].mean(axis=1)
    weight=(power+.0016*power.max()+1.e-16)**(-.5)
    weight*=np.interp(freq,[0,100,12000,15800,24000],[0,1,1,0,0])
    taps=signal.firwin2(257,freq,weight/weight.max(),window=('kaiser',7),fs=RATE)
    def revise(y):
        return signal.fftconvolve(y,taps[:,None],mode='same',axes=0)
    return find_hit(revise(mix[start:end]),revise(take),target-start/RATE,point,search=.085)

def band_test(mix,take,target,point,find_hit):
    # Additional checks only. Keep both channels, the same search range
    # and identical signal treatment for the track and the recording.
    anchor=round(target*RATE)
    start=max(0,anchor-round(.32*RATE))
    end=min(len(mix),anchor+round(.425*RATE))
    sos=signal.butter(4,(1020,8600),fs=RATE,btype='bandpass',output='sos')
    same=lambda r:signal.sosfilt(sos,r,axis=0)
    narrow=find_hit(same(mix[start:end]),same(take),target-start/RATE,point,search=.085)
    colored=weighted(mix,take,target,point,find_hit)
    return dict(band=narrow,spectral=colored)

def short_review():
    from sync import matcher
    start=34.5
    y=clip(start,38.2)
    f=matcher()
    for q in score():
        if not (q.witness and 2094<=q.frame<=2266):continue
        p=cut(q)
        src=p.copy[:p.pre+round(.074*RATE/q.rate)]if q.library==1840 else p.copy
        x=q.frame/FPS-start
        mark=p.pre/RATE
        a=f(y,src,x,mark)
        b,c=band_test(y,src,x,mark,f).values()
        print(q.frame,q.library,*(str(tuple(v.values()))for v in (a,b,c)))
if __name__=='__main__':short_review()
