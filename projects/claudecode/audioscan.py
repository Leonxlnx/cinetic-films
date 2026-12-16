from compose import *
from groove import private
from scipy import fft
from inspectaudio import strict

def note(hz):
    n=69+12*math.log2(max(1.,hz)/440)
    i=round(n)
    return ('C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B')[i%12]+str(i//12-1)

def sounds(x):
    first=max(50,round(.6*SR))
    z=x.mean(axis=1)
    z=sg.resample_poly(z,1,6)
    win=np.hanning(len(z))
    s=np.abs(fft.rfft(z*win,n=65536))
    hz=fft.rfftfreq(65536,1/8000.)
    peaks=sg.find_peaks(s,distance=60)[0]
    peaks=peaks[(hz[peaks]>=34)&(hz[peaks]<1500.)]
    order=peaks[np.argsort(-s[peaks])][:5]
    return ', '.join(f'{note(hz[i])} {hz[i]:.1f}' for i in order)

def musical():
    y,sr=sf.read('proof/music-c.wav',dtype='float32')
    for t in (0.,3.9,6.1,9.3,11.7,13.2,15.7,17.6,18.3,20.2,22.0,23.3,27.5,30.9,33.9,34.3,38.1,40.5,42.68):
        x=y[round(t*sr):round((t+.66)*sr)]
        print(round(60*t),sounds(x))
    for st,en in ((1048,1142),(2020,2104),(2270,2325),(2543,2580)):
        x=y[st*800:en*800]
        m=np.sqrt(np.mean(x.reshape(-1,800,2)**2,axis=(1,2)))
        q=np.int32(20*np.log10(np.maximum(1.e-5,m)))
        print('quiet',st,'minimum',st+int(np.argmin(q)),'levels',' '.join(str(v) for v in q[::3]))
    for n,f in enumerate((1097,2063,2295)):
        x=y[(f-60)*800:(f+75)*800]
        private('location-'+str(f),x,False)
    guard.budget(ROOT,10)

def keyboard():
    z=[]
    for key in ('laptop.ogg','computer.ogg','0785.ogg','1106.mp3','1742.mp3','1800.mp3','2668.mp3','2842.mp3','2843.mp3'):
        p=Path('foley')/key
        if not p.exists() or not strict(p):continue
        x=decode(p)
        n=len(x)
        t=np.sqrt((x*x).mean(axis=1))
        env=t[:len(t)//48*48].reshape(-1,48).mean(axis=1)
        peaks=sg.find_peaks(env,distance=55,prominence=np.max(env)*.12)[0]
        if len(peaks):
            print(key,'sec',round(n/48000,3),'peaks ms',peaks[:28],'loudest',env.argmax())
        if key.startswith(('laptop','computer')):
            start=round(max(0,(peaks[0] if len(peaks) else 0)-60)*48)
            excerpt=x[start:start+48000*5]
            private(key.split('.')[0]+'-typing',fades(excerpt,.01,.14))
        if key=='0785.ogg':
            private('paper-correct',fades(x[:48000*7].copy(),.012,.11))
    guard.budget(ROOT,10)
if __name__=='__main__':
    musical()
    keyboard()

