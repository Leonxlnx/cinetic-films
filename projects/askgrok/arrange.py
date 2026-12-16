"""A 24-bar re-edit of Black Light. Maintain each source passage in real time.

All private monitoring examples are excerpts of licensed recordings. The music
stem is only published as part of the finished, credited, illustrated work.
"""
from music_source import *
from dataclasses import asdict
from scipy.interpolate import PchipInterpolator

@dataclass(frozen=True)
class Cut:
    beat:float
    bar:float
    db:float=0.
    edge:float=.026
    reason:str=''

@dataclass
class Session:
    cuts:tuple
    name:str='A'
    def __post_init__(self):
        if self.cuts[0].beat!=0.:raise ValueError('Missing downbeat')
        beats=[c.beat for c in self.cuts]
        if sorted(set(beats))!=beats:raise ValueError('Out of order')
    def splice(self):
        y=np.zeros((N,2),'float32')
        for i,c in enumerate(self.cuts):
            start=mark(c.beat)
            out=mark(self.cuts[i+1].beat) if i+1<len(self.cuts) else N
            shoulder=min(start,round(c.edge*R))
            # The cross-dissolve is complete before the new attack.
            source=read_audio(source_at(c.bar)-shoulder,out-start+shoulder)*np.float32(gain(c.db))
            if shoulder:
                a=y[start-shoulder:start]
                b=source[:shoulder]
                e=np.linspace(0.,1.,shoulder,dtype='float32')
                e=np.minimum(e*1.08,1.)
                w=e*e*(3.-2.*e)
                a[:]=a*(1.-w[:,None])+b*w[:,None]
            y[start:out]=source[shoulder:]
        return y

CHOICES={
    'A':Session((
        Cut(0.,44.,reason='Build through the thread and break at the mention.'),
        Cut(32.,80.,1.4,.036,'Let the compact answer lift the rhythm.'),
        Cut(48.,93.,1.35,.043,'Move ahead to the last half of the interlude.'),
        Cut(68.,174.,1.1,.155,'Leave a bar of air for the hand and click.'),
        Cut(72.,155.5,-.4,.012,'Two-beat pickup into the last cadence, natural coda.'),
    )),
    'B':Session((
        Cut(0.,44.),Cut(32.,92.,1.3,.032),Cut(48.,116.,-.5,.043),
        Cut(60.,28.,1.1,.026),Cut(68.,174.,1.,.144),Cut(72.,155.5,-.4,.012)
    ),'B'),
    'C':Session((
        Cut(0.,44.),Cut(32.,80.,1.4,.036),Cut(48.,72.,.1,.022),
        Cut(60.,128.,-.4,.023),Cut(68.,174.,1.,.145),Cut(72.,155.5,-.4,.012)
    ),'C'),
    'D':Session((
        Cut(0.,44.),Cut(32.,80.,1.4,.036),Cut(48.,93.,1.35,.043),
        Cut(68.,174.,1.1,.155),Cut(72.,59.5,.1,.016),Cut(90.,160.,-.3,.029)
    ),'D'),
}

def automation(keys,span=0.,n=N):
    seconds=np.array([a for a,_ in keys])
    values=np.array([b for _,b in keys])
    path=PchipInterpolator(seconds,values)
    tau=np.arange(n,dtype='float64')/R+span
    return path(np.clip(tau,seconds[0],seconds[-1])).astype('float32')

def tilt(y,band,power=2,side='lowpass'):
    sos=signal.butter(power,band,btype=side,fs=R,output='sos')
    return signal.sosfiltfilt(sos,y,axis=0).astype('float32')

def focus_band(y,start,end,corners):
    """Spectral motion for the breath before the human approval."""
    begin=max(0,round(R*start))
    stop=min(len(y),round(R*end))
    src=y[begin:stop].copy()
    cut=automation(corners,begin/R,n=len(src))
    amounts=(270.,620.,1600.,4200.,9300.,20000.)
    x=np.log(np.asarray(amounts))
    current=None
    for i,limit in enumerate(amounts):
        here=tilt(src,limit,2) if i!=len(amounts)-1 else src
        if current is not None:
            use=((cut>=amounts[i-1])&(cut<limit))
            if i==len(amounts)-1:use|=cut>=limit
            q=np.minimum(1.,np.maximum(0.,(np.log(cut[use])-x[i-1])/(x[i]-x[i-1])))
            y[begin:stop][use]=current[use]*(1.-q[:,None])+here[use]*q[:,None]
        current=here

def tail_shape(y):
    start=round(R*43.185)
    n=N-start
    # Carry the last exposed cadence through the wordmark with a quiet, asymmetric tail.
    fragment=y[start:].copy()
    wet=np.zeros_like(fragment)
    combs=((.0721,.29),(.1126,.24),(.1619,.18),(.2637,.21),(.3476,.15))
    for i,(lag,amt) in enumerate(combs):
        d=round(R*lag)
        window=fragment[:-d]
        if i%2:window=window[:,::-1]
        wet[d:]+=amt*window
    wet=tilt(wet,3800.,2)
    q=automation([(43.185,0.),(43.41,.2),(43.82,.58),(44.34,.88),(44.93,.96)],start/R,n)
    y[start:]=fragment*(1.-q[:,None])+wet*q[:,None]
    return y

def dress(y,name='A'):
    # Branch B gets the minimal pulse. Both other edits intentionally remove most
    # of the bright lead by the time the action group occupies the screen.
    focus_band(y,29.52,33.733,
        [(29.52,20000.),(30.04,16900.),(30.551,5320.),(31.23,2270.),
         (31.7,732.),(31.815,470.),(32.20,1577.),(33.0,2260.),(33.49,4000.),(33.733,20000.)])
    tail_shape(y)
    vol=automation([
        (0.,-1.6),(.27,.1),(2.6,.15),(5.5,-.15),(7.32,-1.25),(7.51,.1),
        (10.91,-.4),(11.3,-1.),(11.7,-.3),(14.6,.2),
        (15.22,.0),(17.65,-.4),(19.0,-.15),(21.4,-.4),
        (22.52,.05),(25.3,-.25),(27.8,-.52),(28.23,.1),
        (29.76,-.35),(30.62,-1.4),(31.48,-2.25),(31.85,-5.3),
        (32.27,-1.6),(32.94,-2.55),(33.14,-8.4),(33.25,-14.5),
        (33.48,-17.5),(33.664,-8.8),(33.747,-.15),(34.5,-.2),
        (35.67,-.1),(37.83,-.4),(39.55,.18),(41.9,.26),(42.32,.40),
        (43.22,.9),(43.67,-1.3),(44.01,-5.2),(44.46,-13.6),
        (44.766,-29.),(44.93,-59.),(45.,-81.)])
    y*=gain(vol[:,None]).astype('float32')
    y[:216]*=np.hanning(432)[:216,None]
    y[-3402:]*=np.hanning(6804)[3402:,None]
    return y

def music(name='A'):
    return dress(CHOICES[name].splice(),name)

def candidate(name):
    y=music(name)
    volume=.785/max(.785,np.max(np.abs(y)))
    sf.write(AUD/('score-'+name.lower()+'.wav'),y*volume,R,'PCM_24')
    print(name,'peak',round(float(np.max(np.abs(y))),2),'dB',round(energy(y),1),
          's/pause',round(energy(y[1596000:1603200]),1),
          'monitor gain',round(dbsample(volume),2))
    changes=[dict(asdict(c),time=c.beat*Q,source=source_at(c.bar)/R) for c in CHOICES[name].cuts]
    (AUD/('score-'+name.lower()+'.json')).write_text(json.dumps(changes,indent=2),encoding='utf-8')

if __name__=='__main__':
    guard.budget(P,10)
    for name in sys.argv[1:] or ('A',):candidate(name.upper())
