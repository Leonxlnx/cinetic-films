"""Edit-time designed contacts and the final stereo mix. Sample clock at 48 kHz."""
from rhythm import *
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import scipy.ndimage as ndi
import pyloudnorm as pyln
import hashlib

ZERO=Path(M)
def db(value):return 10.**(np.asarray(value)/20.)
def dbfs(value):return 20.*np.log10(np.maximum(abs(np.asarray(value)),1.e-10))
def smooth(a,b,t):
    v=np.clip((t-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)
def mono(x):return x.mean(1) if x.ndim==2 else x
def pitch(freq):
    return 440.*2.**((freq-69.)/12.)
def filter_audio(x,hp,lp,rate=SR):
    if hp>0:x=signal.sosfilt(signal.butter(2,hp,btype='high',fs=rate,output='sos'),x,axis=0)
    if lp>0:x=signal.sosfilt(signal.butter(2,lp,btype='low',fs=rate,output='sos'),x,axis=0)
    return x.astype('f4')
def envelope(x,fade_in=.004,fade_out=.037):
    n=len(x);k=min(n,round(fade_in*SR));m=min(n,round(fade_out*SR))
    if k:x[:k]*=np.sin(np.linspace(.0,pi*.5,k)).reshape((k,)+(1,)*(x.ndim-1))**2
    if m:x[-m:]*=np.cos(np.linspace(.0,pi*.5,m)).reshape((m,)+(1,)*(x.ndim-1))**2
    return x
def stereo(x,pan=.0):
    v=np.asarray(pan)
    p=(np.clip(v,-1.,1.)+1.)*pi*.25
    return np.stack((x*np.cos(p),x*np.sin(p)),axis=1).astype('f4')*sqrt(2.)
def gain(x,value):
    q=np.max(abs(x))
    if not q>1e-8:raise ValueError('Empty contact')
    return (x*(db(value)/q)).astype('f4')

@dataclass
class Event:
    frame:int
    action:str
    name:str
    raw:object
    peak:float
    pan:float
    hit:int
    x:object
    delay:float=.0
    @property
    def left(self):return self.frame*FRAME-self.hit+round(self.delay*.001*SR)
    @property
    def right(self):return self.left+len(self.x)
    def row(self):return dict(frame=int(self.frame),action=self.action)
    def entry(self):
        stamp=self.row()
        stamp.update(name=self.name,source=self.raw,peak=self.peak,pan=self.pan,contact_samples=self.hit,duration=len(self.x)/SR,delay_requested_ms=self.delay)
        return stamp

class Palette:
    def __init__(self,lo=0,hi=2700):
        self.items=[];self.lo=lo;self.hi=hi
    def near(self,f,before=1.,after=1.):
        return f-60*before<self.hi and f+60*after>=self.lo
    def store(self,f,action,name,raw,peak,pan,hit,x,delay=.0):
        assert isinstance(f,int) and 0<=f<2700,(f,name)
        assert hit<len(x) and hit>=0,(f,name,hit,len(x))
        if x.ndim<2:x=stereo(x,pan)
        x=gain(x,peak)
        self.items.append(Event(int(f),action,name,raw,float(peak),float(pan),int(hit),x,float(delay)))
    def cut(self,f,id,onset,tail,peak,pan=.0,action='',speed=1.,lead=.024,hp=100.,lp=15100.,fadein=.003,fadeout=.032,reverse=False,delay=.0):
        if not self.near(f,tail/speed+.1,tail/speed+.1):return
        file=ZERO/f'{id}.ogg'
        with sf.SoundFile(file) as s:
            hz=s.samplerate
            left=max(0,round((onset-lead)*hz));s.seek(left)
            x=s.read(max(128,round((onset+tail)*hz)-left),dtype='float32',always_2d=True)
        a=(onset*hz-left)/hz
        if reverse:x=x[::-1].copy();a=len(x)/hz-a
        ratio=Fraction(SR/hz/speed).limit_denominator(1200)
        x=signal.resample_poly(mono(x),ratio.numerator,ratio.denominator)
        x=envelope(filter_audio(x,hp,lp),fadein,fadeout)
        hit=min(len(x)-1,max(0,round(a/speed*SR)))
        info=dict(id=str(id),time=onset,speed=speed,source_lead=lead,source_tail=tail,hp=hp,lp=lp,reverse=reverse)
        self.store(f,action,'recording',info,peak,pan,hit,x,delay)
    def glass(self,f,note,peak,pan=.0,decay=.189,action='',delay=.0,character=0):
        if not self.near(f,.1,decay*2.7+.1):return
        # A small struck optical element with upper partials governed by
        # separate metal and resin decay envelopes.
        hz=pitch(note)
        t=np.arange(round(SR*(decay*3.1+.024)))/SR
        rng=np.random.default_rng(f+21813)
        x=np.zeros(len(t))
        ratios=[1.,2.037,3.126,4.442,5.981,7.36] if not character else [1.,1.6174,2.38,3.667,4.264]
        for j,r in enumerate(ratios):
            if r*hz>16300:continue
            phase=2*pi*r*hz*(t+.000035*(1.-np.exp(-t*143.)))
            tone=np.sin(phase+.02*j)*np.exp(-t/decay*(1.73+.64*j))
            x+=tone/(1.+j*1.41)
        attack=filter_audio(rng.normal(size=len(t)).astype('f4'),1700.,7900.)
        # A soft-edged impact before the ringing modes on the three featured
        # contacts. Incidental glints keep the gentler brush of the test cut.
        x+=attack*(.184 if action else .091)*np.exp(-t/.008)
        x*=1.-np.exp(-t*(1460 if not character else 2570))
        x=envelope(x.astype('f4'),.00036,.029)
        self.store(f,action,'asphere',dict(note=note,decay=decay,character=character),peak,pan,0,x,delay)
    def hand(self,f,peak=-21.,pan=0.,body=152.,action='',delay=.0):
        if not self.near(f):return
        t=np.arange(round(.229*SR))/SR
        rng=np.random.default_rng(f+257)
        phase=2*pi*(body*.58*t+.013*body*(1.-np.exp(-t/.019)))
        x=(np.sin(phase)+.36*np.sin(phase*1.793))*(1.-np.exp(-t/.00073))*np.exp(-t/.037)
        x+=filter_audio(rng.normal(size=len(t)),460.,5100.)*.29*np.exp(-t/.015)
        x=envelope(x.astype('f4'),.00029,.031)
        self.store(f,action,'chassis',dict(body=body),peak,pan,0,x,delay)
    def latch(self,f,peak,pan,action='',delay=.0):
        if not self.near(f,.1,2.1):return
        # A recorded wheel tooth excites the modes of the closed casing.
        # Rooted in the C# of the recording's last release, the steel lip and
        # clear cover extend the same small impact in two different registers.
        with sf.SoundFile(ZERO/'352875.ogg') as source:
            rate=source.samplerate
            source.seek(round(.516*rate))
            click=mono(source.read(round(.103*rate),always_2d=True,dtype='float32'))
        click=signal.resample_poly(click,SR,rate)
        click=envelope(filter_audio(click,280.,8100.),.002,.021)
        click=click/max(1e-8,np.max(np.abs(click)))
        hit=round(.014*SR)
        length=round(2.03*SR);body=np.zeros(length)
        t=np.arange(length)/SR
        # Varying dispersion, small beating in the plate and a short shadow.
        for i,(pitch_id,amount,life,spread) in enumerate([
            (49.,.55,.181,.0014),(61.,1.,.276,.0031),(73.,.48,.327,.0021),
            (80.07,.282,.252,-.0012),(85.34,.097,.124,.0016),(90.44,.233,.083,.0032),
            (92.68,.087,.043,.0013),(103.02,.054,.029,-.0046)]):
            freq=pitch(pitch_id)
            a=t+.000042*(1.-np.exp(-t*142.))
            h=(np.sin(2*pi*freq*a)+.24*np.sin(2*pi*freq*(1.+spread)*a))*np.exp(-t/life)
            h*=1.-np.exp(-t/.00162)
            res=signal.oaconvolve(click,h)[:length]
            body+=amount*res/max(1e-8,np.max(abs(res)))
        body*=.88/max(1e-8,np.max(abs(body)))
        body[:len(click)]+=.684*click
        body=envelope(body.astype('f4'),.0007,.092)
        self.store(f,action,'closed camera',dict(id='352875',source_onset=.53,voicing='C#'),peak,pan,hit,body,delay)
    def passby(self,f,peak,pan=.0,duration=.45,tone=0.,direction=1.,action='',delay=.0):
        if not self.near(f,duration,duration):return
        n=round(SR*duration)
        rng=np.random.default_rng(f*113+1903)
        t=np.arange(n)/n
        src=rng.normal(size=n)
        x=np.zeros(n)
        for i,hz in enumerate((158.,327.,782.,1837.,3823.,7804.)):
            b=signal.iirpeak(hz*2.**tone,.63+.21*i,fs=SR)
            q=.41+direction*(i-2.)*.042
            width=.219-i*.012
            x+=signal.lfilter(*b,src)*np.exp(-((t-q)/width)**2)/sqrt(hz/128.)
        x*=np.exp(-((t-.496)/.244)**2)
        x=envelope(x.astype('f4'),.008,.02)
        x=stereo(x,pan+direction*(t-.5)*.81)
        self.store(f,action,'air through paper',dict(length=duration,tone=tone),peak,pan,round(n*.461),x,delay)
    def roller(self,f,peak,pan=.0,duration=.73,action='',delay=.0):
        if not self.near(f,duration,duration):return
        # The twelve narrow sections pass at slightly different intervals.
        rng=np.random.default_rng(f+1922)
        n=round(duration*SR)
        x=np.zeros(n)
        for j in range(12):
            u=j/11.
            i=round((.037+.73*(.48*u+.52*u*u))*n)
            t=np.arange(min(n-i,round(.073*SR)))/SR
            y=rng.normal(size=len(t))
            hz=(2910.+861.*u)
            y=signal.lfilter(*signal.iirpeak(hz,1.31,fs=SR),y)
            y+=.44*np.sin(2*pi*(361.+119.*u)*t)*np.exp(-t/.028)
            q=np.exp(-t/(.0091+.0021*u))*(1.-np.exp(-t/.0013))
            x[i:i+len(t)]+=y*q*(.72+.48*sin(u*pi))
        x=envelope(x.astype('f4'),.003,.033)
        self.store(f,action,'twelve ridges',dict(length=duration),peak,pan,round(.037*n),x,delay)
    def render(self,begin,end,room=True):
        x=np.zeros(((end-begin)*FRAME,2),np.float32)
        for e in self.items:
            i0=max(0,e.left-begin*FRAME);i1=min(len(x),e.right-begin*FRAME)
            if i0>=i1:continue
            j=i0+begin*FRAME-e.left
            x[i0:i1]+=e.x[j:j+(i1-i0)]
        if room:x+=room_return(x)
        return x
    def contacts(self):
        out=sorted([q for q in self.items if q.action],key=lambda q:q.frame)
        assert len({q.frame for q in out})==len(out)
        return out

def room_return(x):
    # Short, decorrelated reflections. No artificial repeating tail.
    out=np.zeros_like(x)
    for k,(stamp,g) in enumerate([(14.07,.075),(21.31,.062),(29.7,.049),(37.11,.042),(48.29,.033),
                                  (64.76,.028),(79.27,.021),(93.06,.018),(116.16,.012),(143.21,.009)]):
        n=round(stamp*.001*SR)
        if n<len(x):out[n:]+=x[:-n,::-1 if k%2 else 1]*g
    return filter_audio(out,174.,7400.)

def loud(x,rate=SR):
    return float(pyln.Meter(rate).integrated_loudness(x))
def score_mix(begin,end):
    x=assemble('paper',begin/60.,end/60.)
    t=begin+np.arange(len(x),dtype='f4')/FRAME
    change=np.zeros(len(t),'f4')
    for frame,width,delta in [
        (55.,9.,-.81),(91.,7.,-.58),(166.,9.,-2.03),(226.,23.,-1.15),(339.,11.,-1.11),
        (431.,21.,-.89),(524.,7.,-.79),(619.,13.,-1.11),(725.,32.,-2.37),
        (892.,15.,-1.18),(1009.,13.,-.76),(1095.,21.,-1.42),(1229.,22.,-1.21),
        (1349.,14.,-.72),(1519.,9.,-2.11),(1593.,46.,-1.92),(1718.,24.,-1.37),
        (1800.,13.,-.63),(2051.,15.,-1.32),(2222.,11.,-1.23),(2362.,14.,-1.44),
        (2429.,22.,-1.14),(2542.,16.,-1.43),(2587.,19.,-.75)]:
        if frame+4.*width<begin or frame-4.*width>end:continue
        change+=delta*np.exp(-((t-frame)/width)**2)
    # Briefly create room in the upper mids for the actual mechanisms. Work
    # on local padded windows so the rest of the track keeps its full color.
    for attack,in_at,out_at,release,low,high,depth,trim in [
            (127.,154.,179.,221.,1750.,8250.,-1.84,-.35),
            (622.,663.,799.,852.,1530.,8900.,-3.13,-1.06),
            (977.,998.,1095.,1126.,961.,5931.,-1.77,-.32),
            (1160.,1201.,1248.,1283.,742.,7811.,-2.17,-.41),
            (1486.,1526.,1718.,1750.,544.,4167.,-2.31,-.93),
            (2032.,2044.,2054.,2075.,870.,7561.,-2.27,-.48)]:
        if release<begin or attack>end:continue
        i=max(0,round((attack-begin-4.)*FRAME))
        j=min(len(x),round((release-begin+4.)*FRAME))
        if j-i<64:continue
        u=smooth(attack,in_at,t[i:j])*(1.-smooth(out_at,release,t[i:j]))
        change[i:j]+=u*trim
        sos=signal.butter(2,[low,high],btype='bandpass',fs=SR,output='sos')
        band=signal.sosfiltfilt(sos,x[i:j],axis=0)
        x[i:j]+=(db(depth*u)-1.)[:,None]*band
    if begin==0:change+=-7.*(1.-smooth(.0,.56,t))
    x*=db(change)[:,None]
    return x

def intersample_peaks(x):
    peaks=[]
    step=SR*4
    for q in range(0,len(x),step):
        i=max(.0,q-72); i=int(i)
        j=min(q+step+72,len(x))
        y=signal.resample_poly(x[i:j],4,1,axis=0)
        y=y.reshape(-1,4,2)
        peaks.append(np.max(np.abs(y[q-i:min(j-i,q+step-i)]),axis=(1,2)))
    return np.concatenate(peaks)
def limit(x,ceiling=-2.08,oversample=True):
    p=intersample_peaks(x) if oversample else np.max(abs(x),axis=1)
    head=np.maximum(.0,dbfs(p)-ceiling)
    # Look ahead a few milliseconds for the impact, with a slower shelf in
    # parallel. A symmetric pad makes the instantaneous branch peak-safe.
    peak=ndi.maximum_filter1d(head,size=367)
    quick=ndi.uniform_filter1d(peak,size=129)
    quick=ndi.uniform_filter1d(quick,size=107)
    slow=ndi.maximum_filter1d(head,size=2563,origin=967)
    r=exp(-1./(.0175*SR))
    slow=signal.lfilter([1.-r],[1.,-r],slow)
    control=np.maximum(quick,.87*slow)
    y=x*db(-control)[:,None]
    return y.astype('f4'),float(control.max()),float((control>.35).mean())

def produce(begin,end,palette,master=False,level=None):
    bed=score_mix(begin,end)
    LU=loud(bed) if level is None else level
    bed*=db(-16.55-LU)
    fx=palette.render(begin,end)
    mix=bed+fx
    if end==2700:envelope(mix,0.,.078)
    if begin==0:envelope(mix,.002,0.)
    measured=dict(music=float(LU),effects=loud(fx),combined=loud(mix))
    target=-14.62
    mix*=db(target-measured['combined'])
    result,reduction,fraction=limit(mix,-2.14,oversample=master)
    measured.update(master=loud(result),gain_reduction=reduction,fraction=fraction)
    if master:measured['true_peak']=float(dbfs(intersample_peaks(result).max()))
    print('Mix',begin,end,measured,flush=True)
    return result,measured

def wave_audition(samples,file,rate=16000):
    src=signal.resample_poly(mono(samples),rate,SR)
    sf.write(P/file,src,rate)

def evidence(movie,palette,dest=None):
    import subprocess
    # Use the same public matching routine as the studio review harness.
    sys.path.append(str(D.parent.parent/'cinetic-studio'/'scripts'))
    from stage import find_hit
    args=['ffmpeg','-hide_banner','-v','error','-threads','1','-i',str(movie),'-vn','-ar',str(SR),'-ac','2','-f','f32le','pipe:1']
    raw=subprocess.check_output(args)
    master=np.frombuffer(raw,'<f4').reshape(-1,2)
    matches=[]
    for e in palette.contacts():
        result=find_hit(master,e.x,e.frame/60.,e.hit/SR)
        item=e.row()
        item.update({k:result[k] for k in ['delay_ms','correlation','evidence']})
        matches.append(item)
        print(e.frame,result['evidence'],result['delay_ms'],result['correlation'])
    if dest is None:dest=D/'matches.json'
    dest.write_text(json.dumps(matches,indent=2),encoding='utf8')
    return matches
