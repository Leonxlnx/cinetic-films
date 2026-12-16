from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paths import *
from clockwork import *
import soundfile as sf
from scipy import signal
x,f=sf.read(A/'music-133.mp3',dtype='float32')
mono=x.mean(1)
def band(a,b):
    return signal.sosfilt(signal.butter(4,(a,b),btype='bandpass',fs=f,output='sos'),mono).astype('f')
centres=np.rint((.08+np.arange(0.,201.,.25)*T)*f).astype('i')
def window(x,at=0,dur=.1):
    return x[centres[:,None]+round(f*at)+np.arange(round(f*dur))[None,:]]
def similarity(x,ref=.0):
    idx=round(4*ref)
    slices=window(x,.016,.096)
    ref=slices[idx]
    return np.max([slices@np.roll(ref,k) for k in range(-24,25,4)],axis=0)/(ref@ref)
def r(x):
    return np.sqrt((x*x).mean(1)+1.e-12)
def barfield(values):
    return ''.join(' .:oX#'[min(5,max(0,int(round(x*5))))] for x in values)
kick=band(38,112)
hat=band(7400.,16000.)
sn=band(900.,2600.)
fp=similarity(kick)
np.savez(C/'song.npz',kick=fp,hat=r(window(hat,.0,.035)),clap=r(window(sn,.0,.05)))
print('src /film    kick     | bass RMS |   hat    |  snare')
for j in range(120,196,4):
    p=slice(j*4,j*4+16)
    print(f'{j:03} / {j-100:02d} ',barfield(fp[p]),'|',barfield(r(window(kick,.025,.06))[p]*2),'|',barfield(r(window(hat,.0,.035))[p]*10),'|',barfield(r(window(sn,.0,.05))[p]*11))
print('kick r',np.round(fp[128*4:132*4],2))
print('onsets')
for b in (128,132,136,140):print(b,np.round(fp[b*4:b*4+16],2))

