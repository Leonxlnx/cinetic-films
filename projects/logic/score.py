"""Bell Street. The original city sound, played on a pitched instrument.
Frame-accurate edit with independent levels and a prepared time-stretch gesture.
During design only audition short, isolated windows. Run through queue_run.py.
"""
from sources import *
from scipy import signal,ndimage
def amp(db):return 10**(db/20.)
def db(val):return 20*np.log10(np.maximum(1.e-7,val))
def peak(x,gain):return np.float32(x*(amp(gain)/max(1.e-6,float(np.max(abs(x))))))
def hpf(x,h=40.):return np.float32(signal.sosfilt(signal.butter(2,h,btype='highpass',fs=SR,output='sos'),x,axis=0))
def lpf(x,h=8200.):return np.float32(signal.sosfilt(signal.butter(2,h,btype='lowpass',fs=SR,output='sos'),x,axis=0))
def env(x,a=.004,b=.018):
    s=x.copy()
    for seq,d in [(s,a),(s[::-1],b)]:
        n=min(len(s),stamp_s(d))
        if n<2:continue
        curve=np.sin(np.linspace(0,pi*.5,n,dtype='f'))**2
        seq[:n]*=curve.reshape(-1,*([1]*(s.ndim-1)))
    return s
def stereo(x,pan=0):
    y=np.asarray(x,dtype='float32')
    if y.ndim==1:y=y[:,None]
    return y*np.array([sqrt(1-pan),sqrt(1+pan)],dtype='f')
def envelope(n,keys):
    return np.float32(np.interp(np.arange(n),[k[0]*SR for k in keys],[k[1] for k in keys]))
def space(x,amount=.22,duration=.98):
    # A short, deterministic chamber. Pre-delay keeps each dry attack clear.
    rng=np.random.default_rng(952701)
    ir=np.zeros((stamp_s(duration),2),dtype='float32')
    t=np.arange(len(ir),dtype='f')/SR
    for ch in range(2):
        noise=rng.standard_normal(len(ir)).astype('f')*np.exp(-5.4*t/duration)
        noise*=np.minimum(1.,np.maximum(0,(t-.022)*35))
        late=lpf(noise,6100.)
        tail=late/np.sqrt(np.dot(late,late))
        for at,sign in [(.0147,.56),(.0332,-.4),(.0421,.34),(.0681,.17),(.097,.11)]:
            tail[stamp_s(at+.003*ch+rng.uniform(-.002,.002))]+=sign
        ir[:,ch]=tail
    ir*=(amount*.76)
    mono=x.mean(axis=1)
    y=signal.fftconvolve(mono[:,None],ir,axes=0)
    y[:len(x)]+=x
    return np.float32(y)
def loose_stretch(n=74,beats=3.0):
    # The long note is made only of overlapping Hann windows from the sampled bell.
    x=sample(n)
    size=stamp_s(.147)
    hop=size//4
    y=np.zeros(stamp_s(beats*60/TEMPO)+size,dtype='float32')
    for j,k in enumerate(range(0,len(y)-size,hop)):
        center=.09+.028*sin(j*.91)
        grain=x[stamp_s(center):stamp_s(center)+size]
        y[k:k+len(grain)]+=grain*np.hanning(len(grain))
    y=np.r_[x[:stamp_s(.081)],y]
    y*=envelope(len(y),[(0,1),(.12,1),(.24,.57),(.54,.44),(1.2,.25),(len(y)/SR-.25,.25),(len(y)/SR,0)])
    return env(y,.0006,.18)
def stretched(n=74,beats=3.0):
    # Overlap-add grains are locked to the actual ringing mode of the sample.
    # The first 120 ms of attack stay untouched, avoiding a join into silence.
    x=sample(n)
    size=stamp_s(.182)
    hop=size//4
    length=stamp_s(beats*60/TEMPO)
    release=stamp_s(.16)
    total=length+release
    y=np.zeros(total,dtype='float32')
    weights=np.zeros(total,dtype='float32')
    win=np.hanning(size).astype('float32')
    period=SR/hz(n)
    for j,k in enumerate(range(0,total,hop)):
        if j<3:
            at=k
        else:
            desired=stamp_s(.121+.032*sin(j*.47)+.014*cos(j*.82))
            turns=round((k-desired)/period)
            at=round(k-period*turns)
        w=win.copy()
        if j==0:w[:size//2]=1.
        avail=min(size,total-k)
        y[k:k+avail]+=x[at:at+avail]*w[:avail]
        weights[k:k+avail]+=w[:avail]
    y/=np.maximum(1.e-6,weights)
    y*=envelope(total,[(0,1),(.104,.98),(.215,.71),(.49,.54),(.99,.48),
                       (length/SR-.091,.43),(length/SR,.36),(total/SR,0.)])
    return env(y,.0006,.105)
DAMPING=1.
LEAD_DB=6.1
STACK_DB=4.4
ENSEMBLE_DB=2.4
MODE_RATIO=2.473
def damp_mode(x,n,depth):
    # The next strong metal mode is inharmonic, near 8055 Hz in the raw
    # recording. A resonant band follows that one mode as the sample is tuned.
    if depth<=0.:return x
    b,a=signal.iirpeak(hz(n)*MODE_RATIO,5.75,fs=SR)
    metal=signal.lfilter(b,a,x)
    return np.float32(x-metal*(1.-amp(-depth)))
def velocity_filter(x,keys):
    # Smooth frequency crossfades. The recorded material retains its native transient timing.
    c=envelope(len(x),keys)[:,None]
    y=lpf(x,590.)
    z=lpf(x,2400.)
    return (y+(z-y)*np.clip(c*2,0,1))+(x-z)*np.clip(2*c-1,0,1)
def turnwheel(gain=-25.):
    # The source offset follows the same bend as the three score strips.
    # This turns one quiet ratchet into the sound of the score winding up.
    t=np.arange((632-566)*SPF,dtype='float64')/SPF+566
    lin=np.clip((t-570.)/53.,0.,1.)
    bend=lin**1.9/(lin**1.9+(1.-lin)**1.9)
    offset=(2.74+.34*(t-566)/60.+.795*bend)*SR
    raw=take('gear2').mean(axis=1)
    tone=ndimage.map_coordinates(raw,offset[None,:],order=3)
    tone=lpf(hpf(tone,380),4750.)
    shaped=env(tone,.26,.23)
    pan=.42*np.sin(bend*2.*pi-.7)
    return np.float32(peak(shaped,gain)[:,None]*np.column_stack([np.sqrt(1.-pan),np.sqrt(1.+pan)]))
def sl(t):return round(t*SPF)
class Window:
    def __init__(self,lo,hi,version='A',retouch=True):
        self.lo=lo;self.hi=hi;self.version=version
        self.retouch=retouch
        self.latch=3
        self.twist=-22.7
        self.felt=DAMPING
        self.n=sl(hi)-sl(lo);self.start=sl(lo);self.stop=sl(hi)
        self.buses={name:np.zeros((self.n,2),dtype='float32')for name in ['record','bell','song','gear','fx']}
    def inrange(self,f1,f2):return f2>self.lo and f1<self.hi
    def add(self,bus,frame,y,lead=0.):
        a=sl(frame)-stamp_s(lead)-self.start
        b=a+len(y)
        lo=max(0,a);hi=min(self.n,b)
        if hi>lo:self.buses[bus][lo:hi]+=y[lo-a:hi-a]
    def music(self,first,last,beat,gain,ramp=(.035,.035),filterkeys=None):
        a=fr(first);b=fr(last);h,t=ramp
        if not self.inrange(a-h*60,b+t*60):return
        start=source_time(beat)
        # The fader is already open for the transient. Outgoing spectral tails continue underneath.
        y=part('this',start-h,start+sec(b-a)+t)
        y=env(y,h*.89,t*1.14)*amp(gain)
        if filterkeys:y=velocity_filter(y,filterkeys)
        self.add('song',a,y,h)
    def bed(self):
        ver=self.version
        self.music(3,5,8,-.4 if ver=='A' else -3.,(.055,.007))
        self.music(5,7,16,-3.25,(.003,.009))
        self.music(7,9,32,-3.8,(.012,.045))
        self.music(9,12,88,-3.3,(.076,.007),[(0,1),(.72,.86),(2.14,.18),(3.1,.30),(4.55,1)])
        self.music(12,16,100 if ver=='A' else 328,-4.1,(.007,.014))
        if self.retouch:
            if self.inrange(fr(16)-1,fr(17)+110):
                # The last phrase and coda are one sample-contiguous edit.
                head=.011
                y=part('this',source_time(388)-head,source_time(392)+.857)
                y=env(y,head*.83,.227)
                k=stamp_s(head+4*60/TEMPO-.315)
                tail=env(y[k:],.178,.177)
                wet=space(tail,.27,1.3)
                wet[:len(tail)]-=tail
                self.add('song',fr(16),y*amp(-4.05),head)
                self.add('song',fr(17),wet*amp(-4.05),.315)
            return
        self.music(16,17,388,-4.05,(.011,.010))
        # The unprocessed audition of the original ending and bell.
        if self.inrange(fr(17)-2,fr(17)+122):
            y=part('this',source_time(392)-.016,source_time(392)+.885)
            y=space(env(y,.012,.23),.24,1.35)*amp(-4.3)
            self.add('song',fr(17),y,.016)
    def bell(self):
        if self.inrange(0,212):
            # Two linked attacks, not copies. The first mechanical onset is at 83.6 ms.
            y=take('bell')[:stamp_s(2.74)].mean(axis=1)
            y=env(lpf(hpf(y,150),9850),.005,.61)
            self.add('record',ANCHOR,space(stereo(peak(y,-10.95),.14),.105,.68),FIRST)
        if self.inrange(CLOSE_RING-8,2700):
            y=take('bell')[:stamp_s(3.2)].mean(axis=1)
            y=env(lpf(hpf(y),9700),.009,.72)
            self.add('record',CLOSE_RING,space(stereo(peak(y,-13.1),-.09),.19,.84),FIRST)
        if self.inrange(171,246):
            # Preview just the isolated second hit.
            y=sample(104,rate=.66)
            self.add('bell',when(2),space(stereo(peak(y,-13.35),-.05),.31,.84),PREROLL/.66)
        for n,(f,p) in enumerate(LEAD):
            if self.inrange(f,f+154):
                x=peak(hpf(sample(p),86),-10.8)
                x=damp_mode(x,p,LEAD_DB*self.felt)
                self.add('bell',f,space(stereo(x,[-.22,0,.24][n]),.26,.98),pickup(p))
        # Same voice assignment as each printed chord. Relative panning follows the screen.
        for start,count,scale in [(3,1,-17.5),(5,2,-23.25),(12,2,-24.3)]:
            for j in range(count):
                for event,(b,idx) in enumerate(CHORDS):
                    f=fr(start+j*2,b)
                    if not self.inrange(f,f+165):continue
                    touch=TOUCH_DB[event] if self.felt else (-.85 if b in [1.5,2.5,6.5]else 0)
                    gain=scale+(.6 if self.version=='B' else 0)+touch
                    for n,p in enumerate(VOICINGS[idx]):
                        x=peak(hpf(sample(p),92),gain-abs(n-1)*.7)
                        depth=STACK_DB if start==3 else ENSEMBLE_DB
                        x=damp_mode(x,p,depth*self.felt)
                        wet=space(stereo(x,[-.39,0,.39][n]),.19,.81)
                        self.add('bell',f,wet,pickup(p))
        if self.inrange(1220,1520):
            for f,p,beats,gain,pan in [(fr(9),74,2.5,-13.4,-.14),(fr(9,3),77,2.0,-16.1,.22)]:
                x=hpf(stretched(p,beats) if self.retouch else loose_stretch(p,beats),119)
                self.add('bell',f,space(stereo(peak(x,gain),pan),.35,1.27),pickup(p))
    def bicycle(self):
        def tick(stem,at,offset,length,gain,a=.004,b=.08,pan=0,reverse=False,cutoff=6500,lead=.0):
            if not self.inrange(at-lead*60,at+length*60):return
            x=take(stem)[stamp_s(offset):stamp_s(offset+length)].mean(axis=1)
            if reverse:x=x[::-1]
            x=env(lpf(hpf(x,119),cutoff),a,b)
            self.add('gear',at,stereo(peak(x,gain),pan),lead)
        tick('gear2',-3,1.63,.65,-19.2,.04,.19,-.18,cutoff=5600)
        tick('gear2',9,.019,.32,-24,.0007,.06,.12)
        tick('gear',63,2.12,.42,-27,.05,.22,-.13,True,5200,.24)
        tick('gear2',167,2.3,.24,-26,.025,.02,.08,True)
        if self.twist is None:tick('gear',572,1.21,.69,-31,.19,.28,.2,False,8100)
        elif self.inrange(566,632):self.add('gear',566,turnwheel(self.twist))
        tick('gear',1509,1.65,.70,-26,.18,.14,-.12,True,6200)
        if self.retouch:
            # The steering collar is a single tooth from the ratchet. Keep it
            # clear of the denser winding sound, inside the natural musical rest.
            if self.latch==0:tick('gear2',1598,.542,.39,-25,.013,.087,.11,lead=.136)
            if self.latch in (1,3):tick('gear2',1598,5.0679,.106,-20.4,.032,.048,.12,lead=.044)
            if self.latch==3:tick('gear2',1598,.542,.39,-27.5,.013,.087,.11,cutoff=1650,lead=.136)
            if self.latch==2:tick('gear',1598,2.97298,.037,-18.0,.004,.022,.12,lead=.008)
        tick('gear',fr(12)-2,2.62,1.8,-25,.06,.73,.11,False,5600)
        tick('gear2',fr(14),2.72,2.74,-27,.49,.5,-.21)
        tick('gear',fr(16,3),.15,1.22,-27,.13,.42,.13)
        tick('gear2',fr(17),2.74,1.08,-23,.03,.35,.06)
    def mix(self):
        guard.budget(D,10)
        self.bed()
        self.bell()
        self.bicycle()
        signal=sum(self.buses.values())
        if self.lo==0 or self.hi>=2700:
            signal=env(signal,.004 if self.lo==0 else 0.,.26 if self.hi>=2700 else 0.)
        return signal
def level_for_audition(x):
    import pyloudnorm as pyln
    lv=pyln.Meter(SR).integrated_loudness(x)
    print(f'{len(x)/SR:.2f}s  raw {lv:.2f} LUFS  peak {db(np.max(abs(x))):.2f}',flush=True)
    return x*min(amp(-17.-lv),.94/np.max(abs(x)))
def tryout():
    for lo,hi,tag,versions in [(0,549,'opening','A'),(1296,1802,'release','AB'),(2236,2700,'tail','A')]:
        audition=[]
        for version in versions:
            print(tag,version,flush=True)
            window=Window(lo,hi,version)
            x=window.mix()
            y=level_for_audition(x)
            audition.append(signal.resample_poly(y.mean(axis=1),1,2))
            if len(versions)>1:audition.append(np.zeros(8500,dtype='f'))
        sf.write(OUT/(tag+'.wav'),np.concatenate(audition),24000)
if __name__=='__main__':
    if 'try' in sys.argv:tryout()
