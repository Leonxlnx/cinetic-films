from space import *
from scipy import signal
from scipy.io import wavfile
import subprocess as sp
PI=np.pi
def music(n,sec=0.):
    raw=sp.check_output(['ffmpeg','-loglevel','error','-threads','1','-filter_threads','1','-ss',str(sec),'-t',str(n/RATE+.1),'-i',str(A/'ModernJazzSamba.mp3'),'-ac','2','-ar',str(RATE),'-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)[:n].copy()
def hull(t,a,b):return np.clip((t-a)/(b-a),0,1)
def sec(b):return FIRST+b*BEAT
def save(path,x):
    wavfile.write(path,RATE,np.int16(np.clip(x,-1.,1.)*32767))
    return path
def phase(t,f):return 2*PI*t*f
def clock(d):return np.arange(int(d*RATE))/RATE
class Voices:
    def __init__(self,N):
        self.x=np.zeros((N,2),np.float32)
        self.rng=np.random.default_rng(202612)
        self.events=[]
    def put(self,b,x,level,pan=0.,what=None,offset=0):
        i=round((sec(b)+offset)*RATE)
        j=i+len(x)
        l=max(i,0);r=min(len(self.x),j)
        if r<=l:return
        z=x[l-i:r-i]
        y=level*np.asarray([np.sqrt(1.-pan),np.sqrt(1.+pan)])*z[:,None]
        self.x[l:r]+=y
        if what:self.events.append((l,what,y))
    def reed(self,b,k,gain=.1,length=.7,pan=0.,name=None):
        f=(246.94165,369.99442,493.8833,123.4708)[k]
        t=clock(length)
        p=phase(t-.003*np.exp(-124*t)+.0001*np.sin(24*t),f)
        if k in (0,3):
            timbre=np.sin(p)+.294*np.sin(2*p)*np.exp(-7*t)+.109*np.sin(2.98*p)*np.exp(-11*t)
        else:
            timbre=np.sin(p)+.18*np.sin(2.043*p)*np.exp(-8*t)+.254*np.sin(3.017*p)*np.exp(-31*t)
        timbre+=.081*self.rng.standard_normal(len(t))*np.exp(-249*t)
        envelope=(1.-np.exp(-890*t))*np.exp(-5.4*t/length)*hull(t,length,length-.09)
        self.put(b,timbre*envelope,gain,pan,name)
    def streak(self,b,span,top,level,pan=.0,what=None):
        y=clock(span*BEAT);u=y/(span*BEAT)
        z=self.rng.standard_normal(len(y))
        hz=89.+(top-89.)*u**2
        q=np.cumsum(hz)/RATE*2*PI
        body=signal.sosfilt(signal.butter(2,[620,3870],'bandpass',fs=RATE,output='sos'),z)
        roll=(.11+.89*(.5+.5*np.cos(q*.084))**10)*(.31*np.cos(q)+.73*body)
        self.put(b,roll*np.sin(np.pi*u)**1.7,level,pan,what)
    def flicks(self,b,k,pan,span,level,what=None):
        for i in range(k):
            t=clock(.11)
            p=246.942*(2**(i/13))
            a=np.sin(phase(t-.003*np.exp(-238*t),p))*hull(t,0,.0013)**2
            u=i/(k-1)
            self.put(b+span*u**.78,a*np.exp(-74*t),level*(.65+.35*np.sin(PI*u)),pan*(1.-2.*u),what if i==0 else None)
    def opening(self):
        self.reed(0,3,.163,.96,-.11,'yellow unfurls')
        self.reed(1.25,0,.126,.52,-.32,'red')
        self.reed(1.75,1,.109,.62,.34,'green')
        self.streak(2.41,1.49,1820,.345,.17,'aperture')
        self.reed(3.99,3,.152,1.21,.04,'through')
        self.flicks(4.21,10,.5,.5,.051,'stripes')
        self.reed(5.5,0,.104,.75,-.38,'red cell')
        self.reed(6.5,1,.105,.76,.14,'green cell')
        self.streak(6.47,.72,926,.153,-.27,'turn')
        self.reed(7.5,0,.119,.5,.39,'where')
        self.reed(7.66,1,.089,.51,.28)
        self.reed(7.9,2,.073,.64,.23,'yellow')
        return self
    def rip(self,b,d,low,high,pan,level,name):
        t=clock(d)
        n=self.rng.standard_normal(len(t))
        s=signal.sosfilt(signal.butter(3,[low,high],'bandpass',fs=RATE,output='sos'),n)
        u=t/d
        edge=u**2.5*(1.-u)**1.4*16.
        self.put(b,s*edge,level,pan,name)
    def switch(self,b,scale,pan,name):
        t=clock(.11/scale);p=t*scale
        noise=self.rng.standard_normal(len(p))
        grain=signal.sosfilt(signal.butter(2,[1700,5300],'bandpass',fs=RATE,output='sos'),noise)
        snap=(.69*grain+.36*np.sin(phase(p,1539))+.16*np.sin(phase(p,3100)))*np.exp(-410*p)
        spring=np.sin(phase(p-.00058*np.exp(-312*p),406))*np.exp(-126*p)
        y=(snap+spring*.41)*hull(p,0,.00048)
        self.put(b,y,.37,pan,name)
        self.put(b,y*.45,.37,-.43*pan,offset=.042)
    def unfolding(self,b,span,length,n,hz,level,reverse=False,name=None):
        for j in range(n):
            u=j/(n-1)
            g=1.-u if reverse else u
            p=clock(length)
            a=hz*2.**(g*1.52)
            nse=self.rng.standard_normal(len(p))
            hiss=signal.sosfilt(signal.butter(2,[a,a*4.],'bandpass',fs=RATE,output='sos'),nse)
            crackle=.42*hiss*np.exp(-270*p)
            body=np.sin(phase(p,a)*(1.+.21*np.exp(-125*p)))*np.exp(-71*p)
            y=(crackle+.46*body)*hull(p,0,.00042)*hull(p,length,length-.018)
            self.put(b+span*u**1.14,y,level*(.65+.35*np.sin(PI*u)),u-.5,name if j==0 else None)
    def studio(self):
        self.streak(9.71,.96,1317,.186,-.38,'turn')
        self.flicks(9.913,15,.53,.73,.079,'scan')
        self.rip(10.03,.633,65,1120,.13,.255,'paper')
        for k in range(3):self.reed(11.04+k*.13,(0,1,2)[k],.071,.317,-.28,'source '+str(k+1))
        self.rip(13.13,.97,210,2106,-.13,.106,'board')
        self.streak(14.55,.93,1260,.123,.23,'into chip')
        self.switch(16.74,.94,-.02,'generate Mind Map')
        self.reed(16.75,1,.086,.428,-.07,'map')
        self.rip(16.875,.697,75,960,.16,.253,'leaves')
        self.unfolding(17.037,.755,.119,11,139,.126,name='open')
        self.unfolding(18.015,.823,.096,13,256,.139,True,'hinge')
        self.reed(18.924,0,.115,.5,-.4,'in Studio')
        self.switch(20.497,.89,.1,'open map')
        self.rip(20.688,.728,175,1806,.09,.121,'skim')
        self.reed(22.28,3,.112,.88,-.18,'node')
        self.reed(22.55,0,.061,.34,-.16)
        self.streak(22.94,1.08,1566,.174,.23,'branches')
        for i,k in enumerate((0,1,2)):
            self.reed(24.158+i*.119,k,.087,.324,.23,'branch '+str(i+1))
        self.rip(26.048,.584,177,1500,.28,.089,'arrive')
        self.switch(27.476,1.08,.24,'expand Mixing light')
        self.reed(27.55,0,.111,.58,.23,'turn arrow')
        self.flicks(27.813,24,-.56,.84,.062,'line')
        self.rip(28.046,.776,165,1236,.32,.187,'link')
        for i,k in enumerate((2,1,0)):
            self.reed(29.248+i*.143,k,.081,.36,.19,'leaf '+str(i+1))
        self.switch(32.672,1.13,.225,'choose Yellow')
        self.reed(32.672,1,.109,.582,.23,'Yellow')
        return self
def firstcut(n):
    x=music(n)
    t=np.arange(len(x))/RATE
    b=(t-FIRST)/BEAT
    v=.876-.21*hull(b,15.8,16.3)-.12*hull(b,31.8,32.14)
    for cue,d,p in [(3.37,1.29,.21),(6.7,.98,.12),(10.35,.65,.14),(16.93,.74,.22),(20.55,.41,.13),(27.85,.85,.23),(32.94,.76,.32)]:
        v*=1.-p*np.exp(-((b-cue)/d)**2)
    m=x*v[:,None]
    sounds=Voices(n).opening().studio()
    out=(m+sounds.x)*hull(t,n/RATE,n/RATE-.36)[:,None]
    return np.tanh(out*1.22)*.86
def colorlead(n):
    x=music(n)
    t=np.arange(len(x))/RATE
    vol=1.-.24*np.exp(-((t-sec(3.37))/.81)**2)
    vol*=1.-.19*np.exp(-((t-sec(6.7))/.81)**2)
    m=x*(.132/x.std())*vol[:,None]
    sounds=Voices(n).opening()
    out=(m+sounds.x)*hull(t,n/RATE,n/RATE-.36)[:,None]
    return np.tanh(out*1.17)*.87

