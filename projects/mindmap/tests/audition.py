"""Two timings for the scan, peel and recombination of two glowing subpixels."""
from grid import take
import numpy as np
from scipy import signal
from scipy.io import wavfile

sr=24000
def audition(n,unit,lead,key,title):
    d=unit*14.75
    x=take(n,0,d,sr).copy().astype(float)
    t=np.arange(len(x))/sr
    x=x*(.102/np.std(x))*(1-np.clip((t-d+.3)/.28,0,1))
    sound=np.zeros_like(x)
    rng=np.random.default_rng(108)
    def tap(b,n,d,v,glint=.27,skin=7):
        start=int((lead+b*unit)*sr)
        y=np.arange(min(len(x)-start,int(d*sr)))/sr
        p=(key*2**(n/12))*np.pi*2*(y-.004*np.exp(-95*y))
        a=np.sin(p)+glint*np.sin(2.03*p)*np.exp(-y*31)+.115*np.sin(4.197*p)*np.exp(-y*23)
        a+=.086*np.exp(-245*y)*rng.standard_normal(len(y))
        env=np.sin(np.clip(y*300,0,1)*np.pi/2)**2*np.exp(-skin*y/d)
        sound[start:start+len(y)]+=a*v*env
    def zip(b,span,top,l):
        start=int((lead+b*unit)*sr)
        dur=span*unit
        y=np.arange(min(len(x)-start,int(dur*sr)))/sr
        u=y/dur
        hz=120+(top-120)*u**2
        q=np.cumsum(hz)/sr*2*np.pi
        body=signal.sosfilt(signal.butter(2,[600,3600],'bandpass',fs=sr,output='sos'),rng.standard_normal(len(y)))
        click=(.18+.82*(.5+.5*np.cos(q*.084))**8)*(.3*np.cos(q)+.68*body)
        sound[start:start+len(y)]+=click*l*np.sin(np.pi*u)**1.4
    tap(0,-12,.9,.18)
    tap(1.25,0,.4,.11)
    tap(1.75,7,.6,.095)
    zip(2.35,1.67,1700,.21)
    tap(4,-17,1.3,.19)
    for i in range(10):tap(4.35+.062*i,7+.82*i,.15,.043)
    tap(5.5,0,.52,.064)
    tap(6.5,7,.52,.058)
    zip(7.5,.5,800,.15)
    tap(8,0,.48,.125)
    tap(8.5,7,.76,.12)
    tap(9,12,.8,.089)
    for i in range(22):tap(10.3+.9*(i/22)**.55,2+1.23*i,.076,.049)
    tap(11.25,-17,1.0,.151)
    tap(12.25,12,.7,.095)
    tap(12.25,7,.7,.06)
    tap(12.25,0,.8,.061)
    s=sound+x
    wavfile.write('cache/'+title+'.wav',sr,np.int16(np.clip(s,-.98,.98)*32767))
if __name__=='__main__':
    audition('ModernJazzSamba',60/85,.041,246.94,'samba')
    audition('Origami',.8,.4,196,'folio')

