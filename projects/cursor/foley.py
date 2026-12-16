"""Cut, align, pitch and layer the licensed production sounds.

Times below are measured offsets in the original recordings. Playback speed
changes are performed with bandlimited resampling. A peak in the processed
take determines the event time, not the beginning of the file.
"""
from survey import *
from dataclasses import dataclass
from functools import lru_cache as memo
from fractions import Fraction
import re
RATE=SR
FRAME=SR//60
assert FRAME==800
def peak(x):return np.max(np.abs(x))
def rms(x):return float(np.sqrt(np.mean(np.square(x.astype('f8')))))
def db(x):return float(20.*np.log10(max(1.e-10,float(x))))
def meter(x,peakmode='true'):
    """One local ffmpeg measurement, double-precision EBU R128 meter."""
    payload=np.asarray(x,dtype='<f4').tobytes()
    channels=1 if x.ndim==1 else x.shape[1]
    result=subprocess.run(['ffmpeg.exe','-hide_banner','-nostats','-loglevel','info','-nostdin',
        '-threads','1','-filter_threads','1','-f','f32le','-ar',str(SR),'-ac',str(channels),'-i','pipe:0',
        '-af','ebur128=peak='+peakmode+':framelog=verbose','-f','null','NUL'],
        input=payload,capture_output=True,creationflags=NO_WINDOW)
    if result.returncode:raise RuntimeError(result.stderr.decode()[-1500:])
    summary=result.stderr.decode(errors='replace').split('Summary:')[-1]
    def val(k):return float(re.search(k+r':\s+([-0-9.]+|[-+]inf)',summary)[1])
    return dict(I=val('I'),LRA=val('LRA'),TP=val('Peak'))
@memo(14)
def take(i):return source(i).astype('f8')
def passband(x,low,high):
    if low:
        x=signal.sosfilt(signal.butter(2,low,btype='highpass',fs=SR,output='sos'),x,axis=0)
    if high:
        x=signal.sosfilt(signal.butter(2,high,btype='lowpass',fs=SR,output='sos'),x,axis=0)
    return x
def locate(x,guess,search):
    """Peak of a short weighted energy window close to a marked attack."""
    x=x.mean(axis=-1) if x.ndim==2 else x
    n=len(x)
    a=max(0,guess-sample(search));b=min(n,guess+sample(search)+1)
    if b<=a:raise ValueError((n,guess,search))
    u=x[a:b]
    d=np.r_[0.,u[1:]-u[:-1]*.945]
    energy=ndimage.uniform_filter1d(u*u*.34+d*d*.66,max(7,min(len(u),62)))
    return int(a+np.argmax(energy))
def line_energy(x,span=.019):
    power=x*x
    return float(np.sqrt(np.max(ndimage.uniform_filter1d(power,sample(span),mode='constant',axis=0))))
def pan(x,left,right):
    width=np.linspace(left,right,len(x))
    theta=(width+1.)*np.pi/4.
    return np.column_stack((x*np.cos(theta),x*np.sin(theta)))*sqrt(2.)
def fade(x,head,tail):
    a=min(len(x),sample(head))
    b=min(len(x),sample(tail))
    if a>1:x[:a]*=sine(np.linspace(0.,1.,a))**2
    if b>1:x[-b:]*=sine(np.linspace(1.,0.,b))**2
    return x
@dataclass
class Slice:
    index:int
    source_in:float
    contact:float
    source_out:float
    speed:float
    level:float
    low:float
    high:float
    pan0:float=0.
    pan1:float=None
    reverse:bool=False
    early:float=.003
    late:float=.025
    find:float=.004
    accent:float=0.
    shift:float=0.
    def deliver(self):
        src=take(self.index)
        start=sample(self.source_in)
        end=sample(self.source_out)
        x=src[start:end].copy()
        if len(x)<16:raise ValueError(self)
        guess=sample(self.contact)-start
        if self.reverse:
            x=x[::-1].copy()
            guess=len(x)-guess-1
        factor=Fraction(1./self.speed).limit_denominator(160)
        x=signal.resample_poly(x,factor.numerator,factor.denominator)
        guess=round(guess*float(factor))
        x=passband(x,self.low,self.high)
        fade(x,self.early,self.late)
        hit=locate(x,guess,self.find)
        # A controlled dry decay creates a shorter accent without truncating attacks.
        if self.accent>0:
            t=(np.arange(len(x))-hit)/SR
            x*=np.exp(-self.accent*np.maximum(0.,t))
        x*=gain(self.level)/max(line_energy(x),1.e-8)
        x=pan(x,self.pan0,self.pan0 if self.pan1 is None else self.pan1)
        return x,hit
@dataclass
class Event:
    frame:int
    label:str
    layers:tuple
    room:float=.095
    dip:float=.0
    before:float=.045
    after:float=.105
    def build(self):
        prepared=[]
        for layer in self.layers:
            y,k=layer.deliver()
            prepared.append((y,k,sample(layer.shift)))
        heads=max(k-d for y,k,d in prepared)
        tails=max(len(y)-k+d for y,k,d in prepared)
        out=np.zeros((heads+tails,2),dtype='f8')
        for y,k,d in prepared:
            start=heads-k+d
            out[start:start+len(y)]+=y
        if self.room>0.:
            ir=space()
            out=np.pad(out,((0,len(ir)),(0,0)))
            for channel in range(2):
                out[:,channel]+=signal.fftconvolve(out[:,channel],ir[:,channel])[:len(out)]*self.room
        return out,heads
@memo(None)
def space():
    # A quiet, damped, small room. Distinct early reflection timing in each channel.
    rng=np.random.default_rng(1284)
    t=np.arange(sample(.218))/SR
    noise=rng.normal(size=(len(t),2))
    ir=passband(noise,405,6300)
    ir*=np.clip((t-.012)*74,0,1)[:,None]*np.exp(-t[:,None]*28.5)
    ir/=np.linalg.norm(ir,axis=0)
    for j,(a,b) in enumerate(((.0074,.0141),(.0095,.0173))):
        ir[sample(a),j]+=.44
        ir[sample(b),j]-=.24
    return ir
S=Slice
E=Event
def rough_accents():
    return [
    E(6,'The loaded brush pulls the name into view',(
        S(2376,.035,.169,.31,1.52,-23.1,170,4900,-.39,.31,early=.013,late=.043,find=.015),
        S(2998,.004,.042,.28,.66,-25.1,610,7200,-.22,.28,early=.03,late=.121,shift=-.013)),room=.02,dip=.86),
    E(46,'The brush lifts across the name',(
        S(2384,.05,.105,.214,1.33,-25.2,410,6900,-.17,.23,late=.057),),room=.065),
    E(133,'The selection closes at the left edge',(
        S(1530,.1,.356,.47,1.16,-23.0,160,5900,.36,-.35,early=.04,late=.039),),room=.085,dip=.43),
    E(282,'The caret pulls a fresh sheet across the line',(
        S(2384,.013,.105,.314,.774,-22.6,240,7600,.45,-.4,True,.031,.087,.011),),room=.04,dip=.7),
    E(479,'The send button depresses under the arrow',(
        S(2997,.169,.206,.321,.92,-22.7,210,7400,.28),
        S(558,.001,.010,.133,.62,-28.,166,2700,.19,accent=12.,shift=.002)),room=.13,dip=.65),
    E(558,'The file underline reaches jump.js',(
        S(3194,.529,.671,.783,1.47,-24.6,240,5700,-.25,.25,early=.03,late=.045),),room=.054),
    E(754,'The first word settles behind the pointer',(
        S(558,.0,.010,.245,1.071,-24.3,178,4150,-.31,late=.048,accent=5.5),
        S(2100,3.068,3.126,3.20,.83,-29.,340,4800,-.27)),room=.144),
    E(817,'The word jump lands on the first pass',(
        S(2100,7.236,7.508,7.625,.869,-24.7,153,7070,-.24,.15,early=.044,late=.068),
        S(558,.0,.010,.258,1.275,-23.6,184,4640,.0,accent=4.)),room=.16,dip=.58),
    E(1097,'The typed height is complete',(
        S(2371,.445,.508,.641,.78,-24.1,200,6000,.17),
        S(2371,.008,.018,.104,.85,-25.7,230,6100,.16,shift=-11/60),
        S(2371,.28,.360,.424,.96,-27.,265,5600,.18,shift=-6/60)),room=.042),
    E(1224,'Accept the matching value in the return line',(
        S(1125,.074,.107,.18,.854,-20.4,125,6400,.12),
        S(2371,.139,.195,.298,.714,-27.1,120,3500,.1,shift=.004)),room=.086,dip=.55),
    E(1300,'The taller word returns to its baseline',(
        S(558,.0,.010,.26,.803,-23.2,115,5020,.11,accent=4.1),
        S(2100,6.321,6.566,6.635,.713,-25.6,223,5600,-.17,.13,early=.022,late=.05)),room=.15,dip=.5),
    E(1502,'The Design pen is pressed',(
        S(2997,.17,.206,.331,1.14,-24.5,257,6000,.23),),room=.084),
    E(1629,'The crosshair selects the span',(
        S(2371,.005,.018,.142,.87,-23.,150,6900,.05),
        S(558,.002,.010,.12,1.605,-28.3,315,2850,.04,accent=9.)),room=.11,dip=.52),
    E(1705,'A stroke runs below the word paint',(
        S(2376,.318,.422,.692,1.13,-25.1,178,6100,.03,.35,early=.057,late=.058),),room=.038),
    E(1760,'The last word of the instruction lands',(
        S(558,.0,.010,.244,.954,-25.8,145,4102,.295,accent=5.9),),room=.141),
    E(1831,'Send the visual request',(
        S(1125,.068,.107,.193,1.18,-21.6,173,7580,.27),),room=.08),
    E(1999,'The selected word takes off',(
        S(2100,4.389,4.589,4.643,.647,-25.0,245,6000,.095,-.108,True,.01,.14,.006),),room=.23,dip=.48),
    E(2034,'The printed letters land and eject paint',(
        S(1311,.282,.408,1.42,.957,-16.1,110,8470,-.065,.104,early=.072,late=.3,accent=1.27),
        S(558,.0,.010,.312,.49,-21.7,92,2450,-.035,accent=6.,shift=-.002),
        S(2998,.016,.042,.25,1.31,-28.,1730,8500,.077,.32,late=.083,shift=.033)),room=.17,dip=2.15,before=.105,after=.295),
    E(2076,'The arrow falls back into the wet edge',(
        S(1311,.519,.596,.829,1.42,-25.4,460,6650,.275,early=.029,late=.073),
        S(558,.0,.010,.211,1.43,-27.9,184,4120,.24,accent=5.2)),room=.127,dip=.32),
    E(2118,'The wet word passes into the added line',(
        S(1530,.067,.356,.409,.89,-22.6,166,5480,-.02,-.52,True,.014,.078,.005),
        S(2384,.03,.105,.254,1.16,-27.1,515,7290,.44,-.45,False,.025,.054,.006,shift=-.027)),room=.054,dip=.61),
    E(2339,'Keep the added line',(
        S(2997,.168,.206,.355,.847,-22.1,180,7250,.235),
        S(558,.0,.010,.174,.716,-28.,120,3550,.18,accent=8.)),room=.09,dip=.5),
    E(2391,'The next line rises onto paper',(
        S(1530,.037,.356,.466,1.1,-22.8,135,5150,-.08,-.13,early=.062,late=.041),),room=.076),
    E(2460,'The brush draws the closing line',(
        S(3194,.972,1.349,1.846,.875,-25.,183,5290,-.43,.44,early=.14,late=.119,find=.013),
        S(2998,.004,.131,.287,.46,-30.,491,6320,-.1,.2,early=.1,late=.151)),room=.034),
    E(2527,'The returning brush covers the word write',(
        S(2376,.008,.422,.78,1.23,-21.9,120,4590,.46,-.44,early=.068,late=.083,find=.012),
        S(2384,.05,.105,.298,.913,-26.4,428,6500,.23,-.33,late=.159)),room=.094,dip=.64),
    E(2566,'The dry edge uncovers the signature',(
        S(2998,.0,.131,.279,.43,-32.,295,5030,-.26,.27,early=.19,late=.246,find=.03),
        S(1530,.027,.2,.34,.525,-35.6,210,4150,-.4,.4,early=.16,late=.198,find=.02)),room=.25),
    ]
def accents():
    """Second print, lighter on glass and paper with a warmer, longer impact."""
    from dataclasses import replace
    edits={
        (6,0):dict(level=-23.55,high=4530),
        (6,1):dict(level=-28.26,high=6350,late=.165),
        (46,0):dict(level=-25.85),
        (282,0):dict(level=-24.25,high=4950,low=172,speed=.697),
        (1300,0):dict(speed=.7595,low=101,accent=3.55),
        (1502,0):dict(level=-25.06,high=5310),
        (1629,0):dict(level=-24.0,high=5830),
        (1629,1):dict(speed=1.505,level=-28.5),
        (1760,0):dict(speed=.957),
        (1831,0):dict(level=-22.25,high=6430),
        (2034,0):dict(speed=.929,level=-16.95,high=7660,late=.48,accent=.81),
        (2034,1):dict(speed=.471,low=74,accent=5.1),
        (2034,2):dict(high=7380,level=-29.6),
        (2076,0):dict(speed=1.265,level=-25.0,shift=.004),
        (2118,1):dict(level=-28.55,high=5400),
        (2527,0):dict(level=-22.35,high=4310),
    }
    out=[]
    for event in rough_accents():
        pieces=[replace(s,**edits.get((event.frame,i),{})) for i,s in enumerate(event.layers)]
        if event.frame==2034:
            # Off-center droplets. Low-pass the heavier throw, retaining
            # the fast bright recording above it exactly at contact.
            pieces.append(S(1311,.342,.453,1.085,.572,-23.25,95.,2340.,.021,-.231,
                            early=.159,late=.302,find=.016,shift=.052,accent=.82))
            event=replace(event,room=.202,dip=2.3,before=.111,after=.331)
        out.append(replace(event,layers=tuple(pieces)))
    return out
# Independent measured musical attacks, retained as useful timing evidence.
SCORE=[
    (209,3.485,'The monospaced phrase completes on a snare'),
    (336,5.600,'The request settles as the bass steps down'),
    (412,6.865,'New Chat takes its final dimensions'),
    (615,10.245,'The source starts to write its first movement'),
    (793,13.220,'The bright phrase reaches the central word'),
    (1020,17.020,'The editor returns on a downbeat'),
    (1401,23.355,'Local focus reaches the word eye'),
    (1984,33.075,'The selected word returns to paper'),
    (2136,35.610,'The dark editor fills the frame'),
    (2542,42.375,'The final chord lands on the fully loaded brush')]
def lookup():
    return [dict(frame=e.frame,action=e.label) for e in accents()]+[dict(frame=f,action=label) for f,t,label in SCORE]
def cues():
    rows=sorted(lookup(),key=lambda d:d['frame'])
    assert len(set(d['frame'] for d in rows))==len(rows)
    return rows
if __name__=="__main__":
    print(len(accents()),len(cues()))
