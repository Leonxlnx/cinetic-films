"""Reference contacts for dry speech, launch accents and the physical sounds."""
from common import *
from dataclasses import dataclass
import cut,score,microphone
from scipy import signal
from scipy.ndimage import uniform_filter1d
import soundfile as sf

CLIPS={
    # relative feature, seconds. The hit is local to the physical recording.
    'return':('keyboard',55.685,55.950,55.717),
    'small':('keyboard',56.564,56.835,56.595),
    'noble':('keyboard',57.273,57.491,57.300),
    'soft':('keyboard',57.655,57.928,57.684),
    'tail':('keyboard',59.733,59.977,59.762),
    'ctrl':('keyboard',84.633,84.995,84.671),
    'strike':('keyboard',81.222,81.394,81.251),
    'open':('catch',.018,.203,.067),
    'close':('catch',.231,.481,.264),
    'paperclip':('catch',3.845,4.404,4.169),
    'spring':('catch',7.225,7.535,7.304),
    'friction':('catch',5.04,6.42,5.830),
    'ruffle':('paper',.083,.528,.424),
    'page':('paper',.490,.993,.701),
    'hall':('audience',2.580,4.971,2.978),
}
MUSIC_FRAMES=[11,37,65,191,289,325,613,721,848,956,1117,1189,1244,1289,1405,1460,1585,1621,1695,1765,1801,1856,1891,1981,2017,2125,2233,2305,2389,2413,2521,2557,2605,2631]

def strength(x):
    mono=x.mean(axis=1) if x.ndim==2 else x
    v=mono.astype('d')
    slope=np.diff(v,prepend=v[0])
    band=np.sqrt(np.clip(uniform_filter1d((v*v+5*slope*slope),52,mode='nearest'),0,None))
    return band

def local_hit(x,g,span=.006,fade=.002):
    """Look backward from a clear local energy rise toward its initial contact."""
    band=strength(x)
    w=round(span*SR)
    n=round(fade*SR)
    lo=max(0,g-w)
    hi=min(len(band),g+w)
    peak=lo+int(np.argmax(band[lo:hi]))
    floor=np.quantile(band[max(0,lo-w):hi],.10)
    threshold=max(.112*band[peak],3.7*floor)
    at=peak
    while at>lo and band[at]>threshold:at-=1
    return at,peak,round(float(db(band[peak]/max(1e-8,floor))),1)

def analyze():
    clips=[]
    for name,(file,start,end,head) in CLIPS.items():
        a,x=microphone.physical(file,start,end)
        g=round(head*SR)-a
        at,pk,ctr=local_hit(x,g)
        print(name,'measured nominal (ms)',round(1000*(at-g)/SR,2),
              'pk',round(1000*(pk-g)/SR,2),'contrast',ctr,'peak',round(float(db(abs(x).max())),1))
        v=x.mean(axis=1)
        v*=min(.18/(rms(v)+1e-7),.84/(np.max(abs(v))+1e-8))
        v=cut.soft(v,300,860)
        clips+=[v,np.zeros(round(.116*SR),'f')]
    sf.write(RESEARCH/'fx-steps.wav',np.concatenate(clips),SR,subtype='PCM_16')

NOTE=('C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B')
def harmony(v,seconds=.33):
    # A note list for fitting brief physical resonances into the existing score.
    n=32768
    spec=np.abs(np.fft.rfft(v*np.hanning(len(v)),n))
    freq=np.fft.rfftfreq(n,1/SR)
    peaks=signal.find_peaks(spec,distance=4,prominence=np.max(spec)*.034)[0]
    peaks=peaks[(freq[peaks]>=46)&(freq[peaks]<1280)]
    chosen=peaks[np.argsort(-spec[peaks])[:6]]
    notes=[]
    for i in chosen:
        midi=round(69+12*math.log2(freq[i]/440))
        notes.append(f'{NOTE[midi%12]}{midi//12-1}/{round(freq[i])}')
    return ' '.join(notes)
def music_analysis():
    m,sr=sf.read(BUILD/'music.wav',dtype='float32')
    mono=m.mean(axis=1)
    # First hard rise in each section, distinct from the energy centroid
    # already found by the 5 ms spectral analysis.
    answers=[]
    for f in MUSIC_FRAMES:
        t=f*SPF
        p=max(0,t-int(.24*SR))
        q=min(len(m),t+int(.32*SR))
        v=m[p:q]
        d=np.diff(v,axis=0,prepend=v[:1])
        energy=np.sqrt(np.clip(uniform_filter1d((d*d).sum(axis=1),int(.0016*SR)),1e-15,None))
        # Search within 25 ms before the flux maximum for the first crisp rise.
        x=max(0,t-p-round(.026*SR))
        y=t-p+round(.006*SR)
        before=int(.0042*SR)
        rises=energy[before:]-energy[:-before]
        k=x+int(np.argmax(rises[x-before:y-before]))
        th=max(.00001,.24*energy[k]+.76*energy[k-before])
        start=k
        while start>k-before and energy[start]>th:start-=1
        onset=p+start
        notes=harmony(mono[t:t+int(.31*SR)])
        print(f,round(onset/SPF,2),notes)
        answers.append(dict(peak_frame=f,sample=onset,midi=notes))
    dump(RESEARCH/'musical-edges.json',answers)
if __name__=='__main__':
    analyze()
    music_analysis()
