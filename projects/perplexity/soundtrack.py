"""Score and foley for Before It Pops. All sounds start with actual recordings.

The five music edits keep their recorded tempo. The shorter water sources
are cut in source seconds. 'contact' is the actual anchor in the source,
before reversing or varispeed. The picture always runs at 60 Hz. Each
authored gesture is built as an isolated stereo take for verification.
"""
from machine import *
from dataclasses import dataclass,replace,asdict
from functools import lru_cache
from fractions import Fraction
from math import sin,cos,pi,sqrt,exp,log
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
import pyloudnorm as pyln
import json,importlib.util
import arrange
from taps import load_file
from studio import require_gate
SR=48000
FPS=60
STEP=SR//FPS
LEN=45*SR
TARGET=-14.55
CEILING=-2.08
def samples(t):
    return int(round(t*SR))
def power(db):
    return float(10.**(db*.05))
def db(x):
    return 20.*np.log10(max(1.e-10,float(x)))
def peak(x):
    return float(np.max(np.abs(x)))
def lufs(x):
    return float(pyln.Meter(SR).integrated_loudness(x))

@dataclass(frozen=True)
class Layer:
    key:str
    contact:float
    pre:float
    post:float
    speed:float
    level:float
    pan:float=0.
    hp:float=110.
    lp:float=16200.
    offset:float=0.
    release:float=.022
    rise:float=.012
    width:float=.48
    snap:float=.006
@dataclass(frozen=True)
class Gesture:
    frame:int
    action:str
    layers:tuple
    duck:tuple=(.042,.118,1.35)
    @property
    def mark(self):return self.frame*STEP

# The rise ends at the optical contact, in either playback direction.
# Independent source events are intentionally sparse through the calm parts.
SHAPE=(
 Gesture(43,'The bubble takes its place in the question',(
    Layer('drop',.1177,.089,.133,1.20,-14.9,-.08,355.,12500.,release=.047),
    Layer('sink',1.0546,.016,.079,1.17,-22.3,.07,1450.,16400.,offset=.010,release=.033))),
 Gesture(170,'The bubble settles into the attached photograph',(
    Layer('deep',.1038,.064,.369,-.87,-21.5,-.32,85.,1370.,offset=-.066,release=.044,rise=.064),
    Layer('sink',1.453,.036,.122,.974,-15.7,-.22,982.,15700.,release=.041)),(.144,.144,1.55)),
 Gesture(254,'The photo question is sent',(
    Layer('sink',1.8538,.021,.127,1.164,-16.3,.28,1250.,15600.,release=.041),),(.024,.108,.82)),
 Gesture(488,'Check sources opens the supporting passage',(
    Layer('sink',4.9258,.029,.099,.89,-15.6,.035,1160.,15800.,release=.041),
    Layer('cave',.2165,.027,.077,1.274,-22.2,-.11,1900.,17200.,offset=.036,release=.047)),(.032,.118,.98)),
 Gesture(677,'The source highlight opens into a moving soap film',(
    Layer('cave',.1277,.102,.434,-.78,-17.1,-.15,1390.,10800.,offset=-.011,release=.061,rise=.117,width=.93),
    Layer('liq',.0539,.043,.348,.87,-17.8,.12,110.,4190.,offset=.002,release=.089)),(.128,.16,1.71)),
 Gesture(711,'The letters of darkest spread into the film',(
    Layer('deep',.1117,.092,.547,1.23,-15.7,-.051,71.,3450.,release=.085),
    Layer('sink',5.1663,.048,.161,-.756,-21.,.19,2530.,14150.,offset=.021,release=.043)),(.072,.201,1.51)),
 Gesture(806,'The last thread becomes the follow-up field',(
    Layer('cave',.1277,.064,.327,-1.31,-22.3,-.08,2800.,15500.,offset=-.034,rise=.078),
    Layer('sink',2.3606,.037,.164,1.031,-15.7,.08,741.,15800.,release=.031)),(.061,.155,1.32)),
 Gesture(1105,'The front half of the 3D bubble comes away',(
    Layer('liq',.0539,.048,.522,.681,-16.4,.127,73.,2490.,release=.111),
    Layer('sink',5.3329,.043,.287,.714,-21.,-.18,1500.,14000.,offset=.027,release=.068)),(.084,.209,1.06)),
 Gesture(1355,'Light touches the outer surface',(
    Layer('sink',7.1368,.024,.153,1.244,-12.1,-.28,1990.,17200.,release=.045),
    Layer('cave',.1277,.024,.126,1.16,-21.,-.2,1830.,14600.,offset=.018,release=.048)),(.035,.117,2.1)),
 Gesture(1387,'Light reaches the inner surface',(
    Layer('sink',7.1368,.026,.148,.863,-13.7,.025,427.,9400.,release=.044),
    Layer('drop',.1177,.067,.201,.865,-19.7,.04,239.,6200.,offset=.009,release=.06)),(.039,.129,1.83)),
 Gesture(1418,'The second reflection emerges',(
    Layer('sink',7.1368,.027,.185,1.47,-12.1,.31,2110.,18300.,release=.044),
    Layer('cave',.1277,.027,.161,1.19,-21.,.24,1820.,16200.,offset=.016,release=.061)),(.038,.145,1.91)),
 Gesture(1798,'The returning beams merge into darkness',(
    Layer('deep',.1696,.089,.393,-.815,-16.1,.17,88.,2110.,offset=-.028,release=.054,rise=.132),
    Layer('sink',6.616,.029,.168,.833,-15.2,.27,1930.,13600.,offset=.0,release=.052)),(.187,.182,2.61)),
 Gesture(2069,'The words cross into the dark spot',(
    Layer('cave',.1277,.062,.784,-.714,-21.8,-.091,2010.,12460.,offset=-.033,release=.08,rise=.168,width=1.),
    Layer('sink',4.6993,.056,.158,.674,-20.4,.096,1100.,10800.,release=.098)),(.142,.147,1.24)),
 Gesture(2420,'The soap film first tears',(
    Layer('sink',2.2519,.032,.082,-.745,-22.1,.011,2560.,13950.,offset=-.033,release=.027),
    Layer('drop',.1177,.046,.169,1.47,-12.8,-.03,261.,9900.,offset=.0,release=.044),
    Layer('cave',.1277,.026,.489,1.29,-15.8,-.082,1510.,17400.,offset=-.001,release=.136,width=.871),
    Layer('sink',2.3606,.029,.58,1.17,-18.5,.16,1380.,17100.,offset=.025,release=.084,width=.89)),(.102,.244,2.18)),
 Gesture(2474,'Droplets leave the retracting rim',(
    Layer('sink',5.7509,.045,.346,.811,-20.1,-.28,1570.,13860.,release=.133),
    Layer('sink',6.616,.035,.347,.953,-21.3,.31,2100.,15900.,offset=.124,release=.128)),(.054,.164,.88)),
)

# Music-only accents are checked against the exact post-edit musical stem.
SCORE_MARKS=(
 (11,'The dark opening admits the first word'),
 (880,'Computer is pressed for the follow-up'),
 (1017,'The request for a 3D view is sent'),
 (1186,'The crest fills the screen on the downbeat'),
 (1482,'The two reflected paths appear together'),
 (1588,'The film thickness begins to change'),
 (1862,'The explanation returns to the answer'),
 (2199,'The words leave the surface'),
 (2326,'The entire bubble returns'),
 (2540,'The last patch contracts beneath the symbol'),
)

def layers(variant='dew'):
    if variant=='dew':return SHAPE
    if variant=='close':
        # A drier, brighter perspective for an equal-level A/B comparison.
        out=[]
        for g in SHAPE:
            items=[]
            for layer in g.layers:
                shift=2.15 if layer.key in ('drop','sink','cave') else 1.21
                layer=replace(layer,level=layer.level+shift,width=layer.width*.57,release=min(.035,layer.release))
                items.append(layer)
            out.append(replace(g,layers=tuple(items)))
        return tuple(out)
    if variant=='far':
        return tuple(replace(g,layers=tuple(replace(x,level=x.level-2.37) for x in g.layers)) for g in SHAPE)
    if variant=='facet':
        # The return of light needs a more tactile contact than the
        # handoff to the photo. Keep one pulse's sonic identity across all
        # three reflections, with the second heard through liquid.
        lift={
             43:(.24,.0),170:(1.31,.29),254:(1.65,.18),488:(1.11,.03),
             677:(1.95,.36),711:(1.77,.08),806:(1.2,.29),1105:(1.38,.19),
             1355:(3.48,.61),1387:(3.21,.56),1418:(3.21,.74),
             1798:(1.91,.54),2069:(1.57,.14),2420:(.91,.12),2474:(.73,.14),
        }
        out=[]
        for g in SHAPE:
            amount,relief=lift[g.frame]
            before,after,under=g.duck
            takes=[]
            for j,item in enumerate(g.layers):
                d=amount
                if g.frame in (1355,1387,1418) and j==1:d+=2.71
                if g.frame==1798 and j==0:d-=.81
                if g.frame==2420 and j>=2:d+=.86
                if g.frame==170 and j==1:d+=.83
                takes.append(replace(item,level=item.level+d))
            out.append(replace(g,layers=tuple(takes),duck=(before,after,under+relief)))
        return tuple(out)
    raise KeyError(variant)

@lru_cache(maxsize=12)
def load(source):
    x,rate=sf.read(load_file(source),dtype='float32',always_2d=True)
    if x.shape[1]==1:x=np.repeat(x,2,axis=1)
    return x,rate
@lru_cache(maxsize=220)
def prepared(layer):
    x,rate=load(layer.key)
    a=max(0,int(round((layer.contact-layer.pre)*rate)))
    b=min(len(x),int(round((layer.contact+layer.post)*rate)))
    y=x[a:b]
    hit=layer.contact-a/rate
    if layer.speed<0:
        y=y[::-1].copy()
        hit=(len(y)-1)/rate-hit
    rateRatio=Fraction(SR/(rate*abs(layer.speed))).limit_denominator(800)
    y=signal.resample_poly(y,rateRatio.numerator,rateRatio.denominator,axis=0).astype('f')
    dt=rate*float(rateRatio)/SR
    hit=samples(hit*dt)
    assert 0<hit<len(y)
    if layer.hp:
        y=signal.sosfilt(signal.butter(2,layer.hp,btype='highpass',fs=SR,output='sos'),y,axis=0).astype('f')
    if layer.lp:
        y=signal.sosfilt(signal.butter(2,layer.lp,btype='lowpass',fs=SR,output='sos'),y,axis=0).astype('f')
    # Preserve the source's stereo room under a controllable dry center.
    side=(y[:,0]-y[:,1])*(.5*layer.width)
    mid=(y[:,0]+y[:,1])*.5
    y[:,0]=mid+side
    y[:,1]=mid-side
    y[:,0]*=sqrt(2.)*cos((layer.pan+1.)*pi/4.)
    y[:,1]*=sqrt(2.)*sin((layer.pan+1.)*pi/4.)
    top=min(hit-1,samples(layer.rise))
    tail=min(len(y)-hit-1,samples(layer.release))
    if top>0:y[:top]*=arrange.soft(top)[:,None]
    if tail>0:y[-tail:]*=arrange.soft(tail)[::-1,None]
    if layer.snap>0.:
        start=max(0,hit-samples(layer.snap))
        end=min(len(y),hit+samples(layer.snap))
        hit=start+int(np.argmax(np.abs(y[start:end]).max(axis=1)))
    y*=power(layer.level)/max(1.e-6,peak(y))
    return y,hit

@lru_cache(maxsize=60)
def build_take(g):
    cuts=[]
    for layer in g.layers:
        x,h=prepared(layer)
        cuts.append((samples(layer.offset)-h,x))
    a=min(z[0] for z in cuts)
    b=max(start+len(y) for start,y in cuts)
    take=np.zeros((b-a,2),dtype='f')
    for start,y in cuts:take[start-a:start-a+len(y)]+=y
    return take,-a

def envelope(marks):
    env=np.ones(LEN,dtype='f')
    for (a,start),(b,end) in zip(marks,marks[1:]):
        ia=int(a*STEP)
        ib=int(b*STEP)
        if ia>=LEN:break
        n=ib-ia
        env[ia:ib]=power(start)+(power(end)-power(start))*arrange.soft(n)[:LEN-ia]
    return env
@lru_cache(maxsize=1)
def score_base():
    score=arrange.lu(arrange.assemble('A'),-15.31).astype('f')
    # Small energy correction across the recorded sections. The two
    # melodic plucks at the end stay above the decaying water.
    offsets=[(0,1.65),(169,1.29),(511,.44),(806,.18),(1017,.34),(1186,-.61),
             (1476,-.69),(1756,-.86),(1860,-.58),(2115,.57),(2199,.25),(2392,-.49),
             (2452,-.78),(2537,-1.19),(2570,-1.28),(2700,-.66)]
    return score*envelope(offsets)[:,None]

def tracks(variant='dew'):
    score=score_base().copy()
    foley=np.zeros_like(score)
    for gesture in layers(variant):
        y,mark=build_take(gesture)
        i=gesture.mark-mark
        assert 0<=i<=LEN-len(y)
        foley[i:i+len(y)]+=y
        left,right,amount=gesture.duck
        a,b=samples(left),samples(right)
        m=gesture.mark
        fall=power(-amount)
        curve=arrange.soft(a)[:,None]
        score[m-a:m]*=1.-(1.-fall)*curve
        score[m:m+b]*=fall+(1.-fall)*arrange.soft(b)[:,None]
    return score,foley

def true_peak(x,oversampling=4,clock=False):
    """Four-times polyphase estimate with small overlap across memory chunks."""
    high=np.zeros(len(x),dtype='f') if clock else None
    peak_value=0.
    N=12*SR
    for start in range(0,len(x),N):
        end=min(start+N,len(x))
        a=max(0,start-24)
        b=min(len(x),end+24)
        up=signal.resample_poly(x[a:b],oversampling,1,axis=0,window=('kaiser',8.6))
        up=up[(start-a)*oversampling:(end-a)*oversampling]
        peak_value=max(peak_value,peak(up))
        if clock:
            high[start:end]=np.maximum(np.abs(up[:,0]),np.abs(up[:,1])).reshape(-1,oversampling).max(1)
    return high if clock else peak_value

def master(y,goal=TARGET,limit=CEILING):
    y=y*power(goal-lufs(y))
    ceiling=power(limit)
    overs=true_peak(y,clock=True)
    gain=np.ones(len(y),dtype='f')
    raw_db=db(float(overs.max()))
    if overs.max()>ceiling:
        stress=np.minimum(1.,ceiling/np.maximum(overs,1.e-7))
        # Catch intersample peaks before they reach the encoder. Gentle
        # stereo-linked lookahead and a slightly longer recovery envelope.
        run=ndimage.minimum_filter1d(stress,size=951,origin=196,mode='nearest')
        run=ndimage.uniform_filter1d(run,size=283,mode='nearest')
        gain=ndimage.uniform_filter1d(run,size=189,mode='nearest')
        y=y*gain[:,None]
    obs=dict(input_dbtp=round(raw_db,3),peak_gain_cut_db=round(-db(gain.min()),3),
             pct_reduced=round(float(np.mean(gain<.999))*100.,3),lufs=round(lufs(y),3),
             dbfs=round(db(peak(y)),3),dbtp=round(db(true_peak(y)),3))
    return y.astype('f'),obs

def local_stage():
    # Optional studio verification utilities. No film files are sent away.
    scripts=Path(os.environ.get('CINETIC_SCRIPTS',Path(__file__).resolve().parents[2]/'cinetic-studio'/'scripts'))
    file=scripts/'stage.py'
    if not file.exists():return None
    spec=importlib.util.spec_from_file_location('cinetic_verify',file)
    m=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=m
    spec.loader.exec_module(m)
    return m

def anchors(variant='dew'):
    result=[]
    checker=local_stage()
    for g in layers(variant):
        z,mark=build_take(g)
        row=asdict(g)
        row['peak_dbfs']=round(db(peak(z)),2)
        row['hit_s']=round(mark/SR,6)
        row['offset_samples']=g.mark-mark
        if checker:
            row['contact']=checker.contact(z,mark/SR)
        result.append(row)
    return result

def write_cues(variant='dew'):
    rows=[dict(frame=g.frame,action=g.action) for g in layers(variant)]
    rows.extend(dict(frame=k,action=a) for k,a in SCORE_MARKS)
    rows.sort(key=lambda d:d['frame'])
    assert len({d['frame'] for d in rows})==len(rows)
    (P/'cues.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    return rows

def write_mix(variant='dew',output="sounds/master.wav"):
    require_gate()
    score,wet=tracks(variant)
    finished,stats=master(score+wet)
    print("Premaster",variant,stats,flush=True)
    sf.write(P/output,finished,SR,subtype='PCM_24')
    (P/'ref'/('mix-'+variant+'.json')).write_text(json.dumps(dict(profile=variant,stats=stats,sources=anchors(variant)),indent=2),encoding='utf-8')
    write_cues(variant)
    return finished
if __name__=="__main__":
    write_cues()


