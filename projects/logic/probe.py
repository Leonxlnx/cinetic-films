"""Small, read-only attack and pitch checks, using isolated samples."""
from draw import *
from clockwork import *
import soundfile as sf
def clip(file,t,length):
    with sf.SoundFile(A/(file+'.mp3')) as f:
        sr=f.samplerate
        f.seek(max(0,round(t*sr)))
        return f.read(round(length*sr),dtype='float32',always_2d=True).mean(axis=-1),sr
def onset(t):
    x,sr=clip('this',t-.110,.24)
    ix=np.int32(np.arange(240)*.001*sr)
    y=np.sqrt(np.maximum(0,np.add.reduceat(x*x,ix)*1000/sr))
    z=np.diff(y)
    i=np.argmax(z[65:155])+65+1
    # compare the median over 14 ms before and after each location
    v=np.convolve(y,np.r_[np.ones(10),-np.ones(10)]/10,'same')
    j=np.argmax(v[60:160])+60
    return (t+(i-110)/1000,t+(j-110)/1000,float(y.max()),float(v[j]))
def table():
    for idx in [0,1.5,2.5,4,5.5,6.5,7,7.5,8,16,17,17.5,18.5,19,20,24,32,64,80,88,92,96,98,99,100,101,102,103,104,108,116,120,124,128,132,144,320,324,328,332,340,344,384,388,392,396,400]:
        t=.342+idx*60/95
        a,b,d,f=onset(t)
        print(f'{idx:6}  {t:9.4f} s  {round((a-t)*1000):+4} ms {round((b-t)*1000):+4} ms  {d:.3f} {f:.3f}')
def pitch(start=.0836,duration=.19):
    x,sr=clip('bell',start,duration)
    q=np.abs(np.fft.rfft(x*np.hanning(len(x)),sr))
    i=np.argmax(q)
    v=12*np.log2(i/440)+69
    print(start,duration,int(i),v,round((round(v)-v)*100,1))
if __name__=='__main__':
    table()
    for a in [FIRST,SECOND,SECOND+.1,SECOND+.2]:
        pitch(a)
