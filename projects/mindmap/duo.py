"""Two pitches belong to the two lit channels. Macro shutters, folds,
and the plucked response are generated at 48 kHz and fixed to the beat grid."""
from reedy import *
from scipy.ndimage import maximum_filter1d,uniform_filter1d
import json
from hashlib import sha256
from functools import lru_cache

CANDIDATES={
    # first beat, incoming position, crossfade start and end relative to beat
    'A':((48.,316.,-.079,.019),(56.,332.,-.109,.054)),
    'C':((52.,320.,-.086,.013),(56.,332.,-.137,.063)),
    'D':((48.,320.,-.094,.018),(56.,332.,-.096,.021)),
}
DEFAULT_EDIT='D'
MASTER_GAIN=4.62
def db(x):return float(20*np.log10(x+1e-10))
def smooth(x,l,r):
    a=hull(x,l,r)
    return a*a*(3.-2.*a)
@lru_cache(maxsize=3)
def played(n,offset):
    at=max(0.,offset)
    z=music(n,at)
    if len(z)<n:
        z=np.pad(z,((0,n-len(z)),(0,0)))
    return z
def bed(n,edit):
    cuts=CANDIDATES[edit]
    x=played(n,0.).copy()
    for b0,b1,pre,post in cuts:
        offset=round(sec(b0)*RATE)
        l=offset+round(pre*RATE)
        r=offset+round(post*RATE)
        if l>=n:continue
        incoming=round(sec(b1)*RATE)+l-offset
        y=played(n-l,incoming/RATE)
        k=min(r,n)-l
        phase=np.arange(k,dtype=np.float32)/(r-l)*PI*.5
        x[l:l+k]*=np.cos(phase)[:,None]
        x[l:l+k]+=np.sin(phase)[:,None]*y[:k]
        x[l+k:]=y[k:]
    return x
# Three endpoints arrive just 98 ms apart. Give each emitted pair a short
# decay and a distinct upper partial. Keep the oscillator and sample count
# unchanged so that the later pitch, music and shutter attacks stay put.
LEAF_NOTES={29.813:0,29.840:1,29.952:1,29.979:2,30.091:2,30.118:0}
def plucked(x,k):
    t=np.arange(len(x),dtype='d')/RATE
    freq=(246.94165,369.99442,493.8833)[k]
    p=phase(t-.003*np.exp(-124*t)+.0001*np.sin(24*t),freq)
    attack=.5-.5*np.cos(np.minimum(1.,t/.00131)*np.pi)
    gloss=np.sin(p*(3.92,4.76,3.54)[k]+.197)+.52*np.sin(p*(7.11,7.63,6.37)[k]+.377)
    pulse=attack*gloss*np.exp(-68.*t)
    return 1.58*x*np.exp(-10.8*t)+.424*pulse
class Chorus(Voices):
    leaf_accent=True
    def put(self,b,x,level,pan=0.,what=None,offset=0):
        k=LEAF_NOTES.get(round(b,3))
        if self.leaf_accent and k is not None:x=plucked(x,k)
        return super().put(b,x,level,pan,what,offset)
    def __init__(self,n,modulation):
        super().__init__(n)
        self.modulation=modulation
        self.tally=[]
    def shifted(self,b,k,gain=.1,length=.7,pan=0.,name=None):
        f=(246.94165,369.99442,493.8833,123.4708,164.813778)[k]
        if b>=self.modulation:f*=2**(1./12)
        t=clock(length)
        p=phase(t-.003*np.exp(-124*t)+.0001*np.sin(24*t),f)
        timbre=np.sin(p)
        if k in (0,3,4):
            timbre+=.294*np.sin(2*p)*np.exp(-7*t)+.109*np.sin(2.98*p)*np.exp(-11*t)
        else:
            timbre+=.18*np.sin(2.043*p)*np.exp(-8*t)+.254*np.sin(3.017*p)*np.exp(-31*t)
        timbre+=.081*self.rng.standard_normal(len(t))*np.exp(-249*t)
        envelope=(1.-np.exp(-890*t))*np.exp(-5.4*t/length)*hull(t,length,length-.09)
        self.put(b,timbre*envelope,gain,pan,name)
    def arc(self,b,span,f0,f1,hand,intensity,name,roll=3.0):
        """One articulated pitch. It opens wider as the shutter turns."""
        t=clock(BEAT*span)
        u=t/(span*BEAT)
        w=2.*PI*(roll*u-.135*np.sin(2.*PI*u)+.125*hand)
        gate=.18+.82*(.5+.5*hand*np.cos(w))**.81
        f=f0+(f1-f0)*smooth(u,.31,.89)
        freq=f*(1.+.014*np.cos(w)+.003*np.sin(2*PI*t*4.76))
        p=np.cumsum(freq)*(2.*PI/RATE)
        buzz=np.sin(2.01*p+.61*np.sin(w))*np.sin(w)*.21
        shine=.071*np.sin(4.024*p)*np.cos(w+.61)
        breath=signal.sosfilt(signal.butter(2,[1040.,3860.],'bandpass',fs=RATE,output='sos'),self.rng.normal(size=len(u)))
        tone=.77*np.sin(p)+buzz+shine+.255*breath
        env=smooth(u,0.,.179)*smooth(u,1.,.762)*gate
        active=tone*env*intensity
        self.put(b,active*(1.-u),1.,hand*.67,name)
        self.put(b,active*u,1.,-hand*.58)
    def slats(self):
        for k in range(2):
            hand=2.*k-1.
            ratio=246.942 if k==0 else 369.995
            for i in range(31):
                u=(i+.5)/31.*2.-1.
                b=44.028+k*.169+.3465+(.216-.023*hand)*u*hand
                tick=clock(.039)
                f=ratio*(1.-hand*.17*u)
                p=phase(tick-.0016*np.exp(-331*tick),f)
                wood=np.sin(p)*np.exp(-164*tick)
                snap=np.sin(4.173*p)*np.exp(-328*tick)*.74
                s=(wood+snap)*hull(tick,0,.00061)*hull(tick,.039,.028)
                gain=.036*(1.-.41*u*u)
                what=('Red shutters','green shutters')[k] if i==15 else None
                self.put(b,s,gain,.58*u,what)
                self.tally.append((round(sec(b)*RATE),int(k),int(i)))
    def cut(self):
        self.opening()
        self.streak(9.71,.96,1317,.141,-.38,'turn')
        self.flicks(9.913,15,.53,.73,.067,'scan')
        self.rip(10.03,.633,65,1120,.13,.152,'paper')
        for k in range(3):self.reed(11.04+k*.13,(0,1,2)[k],.071,.317,-.28,'source '+str(k+1))
        self.rip(13.13,.97,210,2106,-.13,.046,'board')
        self.streak(14.55,.93,1260,.072,.23,'into chip')
        self.switch(16.74,.94,-.02,'generate Mind Map')
        self.reed(16.75,1,.086,.428,-.07,'map')
        self.reed(16.889,3,.108,.947,-.13,'inside the map')
        self.rip(16.875,.697,75,960,.16,.22,'leaves')
        self.unfolding(17.037,.755,.119,11,139,.126,name='open')
        self.unfolding(18.015,.823,.096,13,256,.139,True,'hinge')
        for j in range(3):self.reed(17.895+.081*j,j,.061,.33,.15+.09*j,'light '+str(j+1))
        self.reed(18.924,0,.115,.5,-.4,'in Studio')
        self.switch(20.497,.89,.1,'open map')
        self.rip(20.688,.728,175,1806,.09,.062,'skim')
        self.reed(22.28,3,.112,.88,-.18,'node')
        self.reed(22.55,0,.061,.34,-.16)
        self.streak(22.94,1.08,1566,.131,.23,'branches')
        for i,k in enumerate((0,1,2)):
            self.reed(24.158+i*.119,k,.087,.324,.23,'branch '+str(i+1))
        self.rip(26.048,.584,177,1500,.28,.044,'arrive')
        self.switch(27.476,1.08,.24,'expand Mixing light')
        self.reed(27.643,3,.122,.849,.09,'turn arrow')
        self.flicks(27.813,24,-.56,.84,.036,'line')
        self.arc(27.853,2.139,246.94,493.88,-1.,.073,'thread 1',2.45)
        self.arc(27.966,2.181,369.99,246.94,1.,.068,'thread 2',2.45)
        self.arc(28.164,1.93,493.88,369.99,-1.,.041,'thread 3',1.68)
        for i,(l,r) in enumerate(((0,1),(1,2),(2,0))):
            self.reed(29.813+i*.139,l,.062,.36,.19,'leaf '+str(i+1))
            self.reed(29.84+i*.139,r,.048,.34,.28)
        self.switch(32.672,1.13,.225,'choose Yellow')
        self.reed(32.672,1,.109,.582,.23,'Yellow')
        self.reed(32.803,0,.094,.582,.1)
        self.rip(33.864,.461,112,780,-.24,.099,'prompt')
        self.reed(34.613,0,.071,.392,-.23,'question')
        for i in range(3):
            self.reed(34.951+.092*i,(0,1,2)[i],.031,.176,-.27,'thinking '+str(i+1))
        self.unfolding(37.206,.534,.101,7,376,.053,name='answer')
        self.reed(37.987,3,.086,.648,-.29,'reply')
        self.reed(41.719,0,.17,.857,-.38,'Red')
        self.reed(42.272,1,.153,.926,.34,'green')
        self.rip(41.898,.371,99,804,.12,.081,'off the page')
        self.slats()
        self.arc(44.508,2.156,246.94,123.47,-1.,.069,'red fold',1.79)
        self.arc(44.711,1.867,369.99,184.99,1.,.061,'green fold',1.79)
        self.reed(46.493,0,.106,.61,-.04,'in phase')
        self.reed(46.493,1,.083,.69,.04)
        self.rip(46.573,.825,87,1164,-.14,.176,'see the o')
        self.shifted(48.031,3,.168,1.534,.0,'yellow comes back')
        self.shifted(48.076,1,.095,.903,.18)
        self.shifted(48.107,0,.118,1.064,-.19)
        self.unfolding(48.103,.482,.14,18,176,.069,name='lift')
        self.unfolding(51.435,.84,.092,15,139,.067,True,'flatten')
        self.shifted(54.895,0,.093,.709,-.23,'first l')
        self.shifted(55.367,1,.084,.701,.12,'second l')
        self.unfolding(56.08,.632,.124,7,145,.078,name='fold again')
        self.rip(56.365,.529,139,1125,.06,.085,'white')
        self.unfolding(57.211,.842,.156,9,175,.064,True,'shut')
        self.shifted(58.806,1,.075,.585,-.39,'map icon')
        self.shifted(59.216,0,.068,.627,.18,'Mind Maps')
        self.shifted(59.971,4,.087,1.73,0.,'NotebookLM')
        return self
def volume(n,edit):
    grid=[(0,.876),(15.8,.876),(16.3,.666),(26.87,.666),(28.939,.631),
          (31.8,.689),(32.14,.585),(34.39,.724),(39.873,.782),
          (42.37,.647),(43.73,.716),(45.71,.73),(47.09,.655)]
    grid+=({'D':[(47.86,.697),(48.06,.891),(51.16,.947),(52.51,1.026),(55.85,1.166)],
            'C':[(48.22,.741),(49.74,.776),(51.934,.78),(52.187,.926),(55.94,.97)],
            'A':[(47.83,.675),(48.164,.618),(51.973,.763),(52.171,.886),(55.94,.947)]})[edit]
    grid+=[(56.098,1.467),(58.416,1.542),(60.1,1.69),(64.25,1.673)]
    t=np.arange(n,dtype='f')/RATE
    b=(t-FIRST)/BEAT
    v=np.interp(b,*zip(*grid)).astype('f')
    for cue,d,p in [(3.37,1.29,.21),(6.7,.98,.12),(10.35,.65,.14),(16.93,.74,.22),(20.55,.41,.13),
                    (27.85,.85,.23),(32.94,.76,.27),(37.312,.61,.104),(41.837,.75,.22),
                    (44.525,.46,.184),(46.485,.447,.225),(48.075,.545,.149),(54.937,.723,.158),
                    (56.54,.777,.094),(58.775,.563,.128)]:
        l=max(0,round(sec(cue-3.*d)*RATE))
        r=min(n,round(sec(cue+3.*d)*RATE))
        if l<r:v[l:r]*=1.-p*np.exp(-((b[l:r]-cue)/d)**2)
    return v
def master(x,gain,n,ceiling=.792):
    raw=x*10**(gain/20.)
    env=np.abs(raw).max(axis=1)
    peak=maximum_filter1d(env,733,mode='nearest',origin=-56)
    att=np.minimum(1.,ceiling/np.maximum(peak,1.e-6))
    ride=uniform_filter1d(uniform_filter1d(att,237),225)
    out=raw*ride[:,None]
    tail=round(.389*RATE)
    out[-tail:]*=smooth(np.arange(tail),tail-1,0)[:,None]
    out[:16]*=smooth(np.arange(16),0,16)[:,None]
    print('gain',gain,'ceiling',ceiling,'maximum reduction',round(db(ride.min()),3),
          'average',round(db(ride.mean()),3),'peak',round(db(np.abs(out).max()),3),
          'rms',round(db(out.std()),3),flush=True)
    return out,ride
def mixdown(n,edit=DEFAULT_EDIT,gain=MASTER_GAIN,record=None):
    raw=bed(n,edit)
    music_track=raw*volume(n,edit)[:,None]
    fx=Chorus(n,CANDIDATES[edit][0][0]).cut()
    print(edit,'authored accents',len(fx.events),'shutters',len(fx.tally),flush=True)
    out,ride=master(music_track+fx.x,gain,n)
    cue=[]
    for i,name,y in fx.events:
        peak=np.argmax(np.abs(y).max(axis=1))
        cue.append(dict(name=name,sample=i,frame=round(i/800.),peak_sample=i+int(peak)))
    cue=sorted(cue,key=lambda x:x['sample'])
    report=dict(edit=edit,rate=RATE,samples=n,gain=gain,cuts=CANDIDATES[edit],events=cue,shutters=fx.tally)
    if record:
        Path(record).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return out,fx,music_track,ride,report
def takes(keys='CD',frames=2730,gain=MASTER_GAIN):
    for k in keys:
        guard.budget(C,10)
        out,fx,music_track,ride,report=mixdown(frames*800,k,gain,C/('score'+k+'.json'))
        path=C/('score'+k+'.wav')
        wavfile.write(path,RATE,out.astype('f'))
        print(path.name,sha256(path.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    takes('CDA')

