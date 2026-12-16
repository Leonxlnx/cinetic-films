"""Audio sources used by both the musical edit and the pictures."""
from draw import *
from clockwork import *
import soundfile as sf
SR=48000
SPF=SR//FPS
def stamp_s(t):return round(t*SR)
def stamp_f(t):return round(t*SPF)
@memo(4)
def take(stem):
    y,sr=sf.read(A/(stem+'.mp3'),always_2d=True,dtype='float32')
    if sr!=SR:
        from scipy.signal import resample_poly
        y=resample_poly(y,SR,sr,axis=0)
    return y
@memo(None)
def street():
    x=take('bell').mean(axis=1)
    data=np.zeros(stamp_s(REC_SEC),dtype='float32')
    j=stamp_s(REC_LEAD)
    data[j:]=x[:len(data)-j]
    return data/max(abs(data))
@memo(40)
def wavepeaks(n,start=0.,end=REC_SEC):
    data=street()[stamp_s(start):stamp_s(end)]
    starts=np.int32(np.arange(n)*len(data)/n)
    return np.maximum.reduceat(abs(data),starts)
@memo(28)
def sample(note,release=FADE,rate=None):
    """Resample the marked 155 ms field recording. No synthetic oscillators."""
    a=street()[stamp_s(START):stamp_s(END)].copy()
    a[-stamp_s(release):]*=np.cos(np.linspace(0,pi/2,stamp_s(release)))**1.3
    a[:48]*=np.sin(np.linspace(0,pi/2,48))**2
    from scipy.ndimage import map_coordinates
    r=pitch_rate(note)if rate is None else rate
    positions=np.arange(0,len(a)-1.,r).reshape(1,-1)
    return np.float32(map_coordinates(a,positions,order=3))
def part(stem,start,end):
    n=stamp_s(end-start)
    with sf.SoundFile(A/(stem+'.mp3')) as f:
        sr=f.samplerate
        f.seek(max(0,round(start*sr)))
        y=f.read(round((end-start)*sr)+8,dtype='float32',always_2d=True)
    if sr!=SR:
        from scipy.signal import resample_poly
        y=resample_poly(y,SR,sr,axis=0)
    if len(y)<n:y=np.pad(y,((0,n-len(y)),(0,0)))
    return y[:n]
