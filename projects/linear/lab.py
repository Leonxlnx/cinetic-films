"""Source study and isolated auditions. No picture export."""
from pathlib import Path
import sys,math
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import json,subprocess
import numpy as np
from scipy import signal
import soundfile as sf
from functools import lru_cache
D=P/'audio'
A=P/'proof'
FIELDS=['2573','3043','3416','3343','1795','0899','1738','0810','3236','0321']
def locate(name):
    if Path(name).exists():return Path(name)
    if not name.isnumeric():return D/(name+'.mp3')
    files=[f for f in (D/'field').glob(name+'.*') if f.suffix in ('.flac','.wav','.mp3')]
    assert len(files)==1,name
    return files[0]
@lru_cache(maxsize=12)
def samples(name,rate=12000,ch=1):
    p=locate(name)
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',str(p),'-vn',
         '-ar',str(rate),'-ac',str(ch),'-f','f32le','pipe:1']
    raw=subprocess.check_output(cmd)
    data=np.frombuffer(raw,'<f4').copy()
    return data.reshape(-1,ch) if ch>1 else data
def rms(a):return float(np.sqrt(np.mean(np.asarray(a)**2))) if len(a) else 0
def level(x):return round(20*math.log10(max(1.e-7,float(x))),1)
def block(x,n):
    n=max(1,int(n));a=x[:(len(x)//n)*n].reshape(-1,n)
    return np.sqrt(np.mean(a*a,axis=1))
def transients(x,hz=12000,window=(0.,12.),count=16,hold=.11,hp=None):
    f0,f1=window
    y=x[int(f0*hz):int(f1*hz)]
    if not len(y):return []
    if hp:y=signal.sosfilt(signal.butter(1,hp,btype='highpass',fs=hz,output='sos'),y)
    hop=round(hz*.0025)
    e=block(y,hop)
    if len(e)<12:return []
    prev=signal.lfilter([.062],[1,-.938],e)
    env=(e-np.roll(prev,1))
    env[0]=e[0]
    peaks=signal.find_peaks(env,distance=max(1,int(hz*hold/hop)))[0]
    peaks=sorted(sorted(peaks,key=lambda t:-env[t])[:count])
    return [[round(f0+t*hop/hz,4),level(env[t])] for t in peaks if level(env[t])>-67]
def segment_info(name,x):
    hz=12000;dur=len(x)/hz
    peak_t=np.argmax(np.abs(x))/hz
    pk=round(float(peak_t),4)
    h=block(x,1200)
    loud=np.argmax(h)/10.
    item=dict(seconds=round(dur,5),rms=level(rms(x)),pk=level(np.max(np.abs(x))),peakAt=pk,top=round(float(loud),3))
    if name=='clockwork':
        s=.12
        events=[]
        for i in range(math.floor((dur-s)/1.44)):
            a=round((s+i*1.44)*hz);b=a+round(1.44*hz)
            seg=x[a:b]
            amp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),n=24000))**2
            def part(low,hi):
                y=amp[2*low:2*hi]
                return int(round(10*np.log10(1.e-10+y.sum()/amp.sum())))
            bass=np.argmax(amp[80:513])*.5+40
            note=int(round(69+12*np.log2(bass/440)))%12
            key=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'][note]
            events.append([i,round(.12+i*1.44,3),level(rms(seg)),part(31,130),part(1800,5700),key])
        item['bars']=events
        item['start']=transients(x,window=(0.,5.),count=25,hold=.095,hp=1600)
        item['end']=transients(x,window=(76.,89.),count=39,hold=.13)
    if name=='the':
        item['break']=transients(x,window=(239.,dur),count=61,hold=.084)
        item['snap']=transients(x,window=(239.,dur),count=60,hold=.094,hp=2700)
    if name in FIELDS:
        item['hits']=transients(x,window=(0.,dur),count=11,hold=.14,hp=1100)
        if dur>25:item['span']=[int(level(y)) for y in block(x,12000*3)]
    print(name,item['seconds'],item['rms'],item['peakAt'],item['top'],flush=True)
    return item
def audition(target,clips,hz=22050):
    sets=[]
    for name,start,length in clips:
        raw=samples(name,hz)
        v=raw[round(start*hz):round((start+length)*hz)].copy()
        if len(v)<120:continue
        n=min(600,len(v)//7)
        k=np.linspace(0.,1.,n,dtype='f4')
        v[:n]*=k;v[-n:]*=k[::-1]
        g=min(.115/max(.000001,rms(v)),.93/max(.001,np.max(np.abs(v))))
        sets.append(v*g);sets.append(np.zeros(round(.15*hz),'f4'))
    sf.write(str(A/(target+'.wav')),np.concatenate(sets),hz,subtype='PCM_16')
def prep():
    d={}
    for name in ['clockwork','the']+FIELDS:
        guard.budget(P,10)
        d[name]=segment_info(name,samples(name))
    (A/'study.json').write_text(json.dumps(d,indent=2),encoding='utf-8')
    audition('score-a',[('clockwork',i*1.44,2.88) for i in [0,8,16,24,32]])
    audition('score-b',[('clockwork',i*1.44,2.88) for i in [40,48,54]]+[('clockwork',82,6.6)])
    audition('kit',[('the',240,15)])
    audition('fields',[(n,max(0.,d[n]['top']-1.6),3.12) for n in FIELDS[:3]]+[('3343',0,8)])
    audition('mechanics',[(n,0,3.35) for n in FIELDS[4:]])
if __name__=='__main__':prep()
