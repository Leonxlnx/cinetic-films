"""Inspect two analog edits against the played grid and the real release."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from reedy import *
def db(x):return 20*np.log10(x+1e-8)
def describe(b,m=24):
    start=sec(b-.5)
    x=music(round(BEAT*(m+1.5)*RATE),start).mean(1)
    hp=signal.sosfilt(signal.butter(2,980,fs=RATE,btype='high',output='sos'),x)
    def table(n,t,d=.20):
        q=int((t+.5)*BEAT*RATE)
        return n[q:q+int(RATE*d)]
    for i in range(m):
        a=table(x,i,.53)
        f=np.abs(np.fft.rfft(a*np.hanning(len(a)),n=48000))
        f0=45+np.argmax(f[45:190])
        f1=192+np.argmax(f[192:1100])
        b0=int((i+.5)*BEAT*RATE)
        s=hp[b0-7200:b0+7200].reshape(-1,240).std(1)
        p0=(np.argmax(s)-30)*5
        print(f'{b+i:3} {sec(b+i):8.3f}s  level {db(a.std()):5.1f}  bass {f0:4} Hz/{db(f[f0]/len(a)):5.1f}   lead {f1:4} Hz/{db(f[f1]/len(a)):5.1f}   transient {p0:+4} ms@{db(s.max()):4.1f}')
if __name__=='__main__':
    describe(36,29)
    describe(313,26)

