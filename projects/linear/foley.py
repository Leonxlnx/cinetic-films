"""48 kHz stereo editorial workbench. A frame lands on its first sample."""
from lab import *
from fractions import Fraction
from scipy import ndimage
import re, os

HZ=48000
SPF=800
N=45*HZ
DECK=P/'proof'
MIXFILE=DECK/'transit-stereo.wav'
def ms(n):return round(n*1000/HZ,3)
def sample(t):return int(round(t*HZ))
def dest(f):return int(round(f*SPF))
def empty():return np.zeros((N,2),'f4')
def gain(db):return np.power(10.,db*.05)
def magnitude(x):return float(np.max(np.abs(x)))
def take_peak(x):
    return {'dBFS':level(magnitude(x)),'rms':level(rms(x))}
def shade(x,db):return x*np.float32(gain(db))
def curve(x,keys):
    return np.interp(x,*zip(*keys)).astype('f4')
def fadex(x,start=0.,end=0.):
    for k,n in enumerate([start,end]):
        span=min(len(x),sample(n))
        if span<1:continue
        axis=np.linspace(0,math.pi*.5,span,dtype='f4')
        env=np.sin(axis)**2
        y=x if not k else x[::-1]
        y[:span]*=env[:,None]
    return x
def roll(x,lo=None,hi=None,order=2):
    if lo is None and hi is None:return x
    mode,band=('highpass',lo) if hi is None else ('lowpass',hi) if lo is None else ('bandpass',(lo,hi))
    sos=signal.butter(order,band,btype=mode,fs=HZ,output='sos').astype('f4')
    return signal.sosfilt(sos,x,axis=0)
def tone(x,hz,db,q=.67):
    w=math.pi*2*hz/HZ
    a=math.sin(w)/2/q
    b=-2*math.cos(w)
    k=10**(db*.025)
    num=np.array([1+a*k,b,1-a*k],dtype='f4')
    den=np.array([1+a/k,b,1-a/k],dtype='f4')
    return signal.lfilter(num,den,x,axis=0)
def stereo(x,pan,width):
    # Constant-power balance, stereo movement specified by first and last pan.
    if width!=1:
        mid=x.mean(axis=1)
        x=mid[:,None]*(1-width)+x*width
    if isinstance(pan,(float,int)):
        if not pan:return x
        a=(pan+1)*math.pi*.25
        return x*np.array([math.cos(a),math.sin(a)],dtype='f4')[None,:]*math.sqrt(2)
    a=np.linspace(pan[0]+1,pan[1]+1,len(x),dtype='f4')*(math.pi*.25)
    x[:,0]*=np.cos(a)*math.sqrt(2)
    x[:,1]*=np.sin(a)*math.sqrt(2)
    return x
def place(x,y,at):
    i=max(0,-at)
    n=min(len(y)-i,len(x)-max(0,at))
    if n>0:x[at+i:at+i+n]+=y[i:i+n]
def envelope(x,keys):
    frames=np.arange(len(x),dtype='f4')/SPF
    return x*gain(curve(frames,keys))[:,None]
def cf(x,left,right):
    # Overlap two independently sampled takes, including room for their pickups.
    w=(right-left)
    u=np.linspace(0,1,w,dtype='f4')
    if left>0:x[:left]*=0
    x[left:right]*=(u*u*(3-2*u))[:,None]
    return x
def room(x,preset):
    # Small early reflections and an off-center decay. All content comes from the recording.
    times,falloff={
        'desk':((.0122,.0188,.0315,.043,.059,.089),.031),
        'overpass':((.019,.044,.067,.109,.163,.288,.361),.154),
        'bay':((.056,.111,.168,.247,.302,.411,.527,.843),.353),
        'quay':((.024,.049,.091,.119,.172,.224,.289,.461),.213),
    }[preset]
    r=np.zeros((len(x)+sample(times[-1]),2),dtype='f4')
    place(r,x,0)
    y=roll(x,141,6100)
    for i,dt in enumerate(times):
        rv=np.array([-.65 if i%4==1 else 1.,-.66 if i%3==1 else .79],'f4')
        place(r,y[:,::-1 if i%2 else 1]*rv*(.214*math.exp(-dt/falloff)),sample(dt))
    return r
def shape_attack(y,n,before,after):
    a=max(0,n-sample(before));b=min(len(y),n+sample(after))
    return a+int(np.argmax(np.max(np.abs(y[a:b]),axis=1)))
def prepared(src,at,pre,post,rate=1,fade=(.006,.045),lo=43,hi=None,local=None,pan=0,width=1,eq=None):
    raw=samples(src,HZ,2)
    center=sample(at)
    a=max(0,center-sample(pre));b=min(len(raw),center+sample(post))
    assert a<center<b,(src,at,pre,post)
    y=raw[a:b].copy();k=center-a
    if rate<0:
        y=y[::-1].copy();k=len(y)-1-k
    if abs(rate)!=1.:
        f=Fraction(abs(rate)).limit_denominator(250)
        y=signal.resample_poly(y,f.denominator,f.numerator,axis=0,window=('kaiser',7.0)).astype('f4')
        k=round(k/f)
    y=roll(y,lo,hi)
    for params in (eq or ()):y=tone(y,*params)
    y=stereo(y,pan,width)
    fadex(y,*fade)
    if local:k=shape_attack(y,k,*local)
    return y,int(k)
class Console:
    def __init__(self):
        self.stems={n:empty() for n in ('arrangement','strokes','rail','water','controls')}
        self.cues=[];self.edits=[];self.probes={}
    def sound(self,group,frame,src,at,pre,post,db,action=None,rate=1,fade=(.006,.045),
              lo=43,hi=None,local=None,pan=0,width=1,eq=None,reverb=None):
        y,k=prepared(src,at,pre,post,rate,fade,lo,hi,local,pan,width,eq)
        y*=gain(db)/magnitude(y)
        if reverb:y=room(y,reverb)
        place(self.stems[group],y,dest(frame)-k)
        pk=shape_attack(y,k,.018,.036)
        info=dict(frame=frame,stem=group,source=src,source_sec=at,rate=rate,peak=db,
                  trim=[round(at-pre,4),round(at+post,4)],pan=pan,lo=lo,hi=hi,reverb=reverb,
                  localPeakMs=ms(pk-k),anchorMs=ms(k),rms=level(rms(y)))
        self.edits.append(info)
        if action:
            assert isinstance(frame,int),frame
            ident='f'+str(frame)
            assert ident not in self.probes,ident
            i=max(0,k-sample(.095));j=min(len(y),k+sample(.189))
            self.probes[ident]=y[i:j]
            self.probes[ident+'_anchor']=np.array([k-i],'i4')
            info['action']=action
            self.cues.append(dict(frame=frame,action=action))
    def release(self):
        self.cues.sort(key=lambda c:c['frame'])
        self.edits.sort(key=lambda c:c['frame'])
        np.savez(DECK/'cue-takes.npz',**self.probes)
        for file,data in [(P/'cues.json',self.cues),(DECK/'mix-list.json',self.edits)]:
            file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def measure(src):
    cmd=['ffmpeg','-hide_banner','-nostdin','-threads','1','-filter_threads','1']
    buf=None
    if isinstance(src,np.ndarray):
        cmd+=['-f','f32le','-ar',str(HZ),'-ac','2','-i','pipe:0']
        buf=src.astype('<f4',copy=False).tobytes()
    else:cmd+=['-i',str(src)]
    cmd+=['-vn','-af','loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json','-f','null','-']
    res=subprocess.run(cmd,input=buf,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    s=res.stderr.decode('utf-8',errors='replace')
    main=json.loads(s[s.rfind('{'):s.rfind('}')+1])
    return {k[6:]:float(v) for k,v in main.items() if k.startswith('input_')}
def tame(x,db=-1.84):
    # Stereo-linked peak guard. Oversample together, pool 0.25 ms, use 3 ms lookahead.
    hop=12
    y=signal.resample_poly(x,4,1,axis=0)
    peaks=np.max(np.abs(y).reshape(-1,hop*4*2),axis=1)
    del y
    overs=np.maximum(0,20*np.log10(np.maximum(1e-5,peaks))-db)
    held=ndimage.maximum_filter1d(overs,25)
    ret=signal.lfilter(np.array([.008],'f4'),np.array([1,-.992],'f4'),held)
    released=ndimage.maximum_filter1d(np.maximum(held,ret),89,origin=44)
    change=ndimage.gaussian_filter1d(released,4,truncate=2.5)
    v=np.interp(np.arange(len(x),dtype='f4'),np.arange(len(peaks),dtype='f4')*hop+(hop-1)/2,change).astype('f4')
    print('Guard maximum',round(float(v.max()),2),'dB on',round(100*np.mean(v>.5),2),'% above 0.5dB',flush=True)
    return x*gain(-v[:,None])
def master(program,target=-14.50):
    before=measure(program)
    print('Before mastering',before,take_peak(program),flush=True)
    k=target-before['i']
    p=tame(shade(program,k))
    after=measure(p)
    if abs(after['i']-target)>.06:
        k+=target-after['i']
        p=tame(shade(program,k));after=measure(p)
    sf.write(str(MIXFILE),p,HZ,subtype='PCM_24')
    print('Stereo master',after,take_peak(p),flush=True)
    return p
def listen(x,name):
    for i,(l,r) in enumerate([(0,15.92),(15,30.36),(29.7,45)]):
        v=x[sample(l):sample(r)]
        sf.write(str(DECK/(name+str(i)+'.wav')),v,HZ,subtype='PCM_16')
        mono=v.mean(axis=1)
        sos=signal.butter(2,[280,8300],btype='bandpass',fs=HZ,output='sos')
        vv=signal.resample_poly(signal.sosfilt(sos,mono),1,2)
        sf.write(str(DECK/(name+'-phone'+str(i)+'.wav')),vv,24000,subtype='PCM_16')

