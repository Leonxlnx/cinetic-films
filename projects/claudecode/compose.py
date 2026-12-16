"""Two music arrangements cut to the same live rewind. Private working files."""
from groove import music, private, segment, sec, TRACK
from audition import *
from clocking import *
from dataclasses import dataclass

def slew(x):
    u=np.clip(x,0.,1.)
    return u*u*(3.-2.*u)
def unit5(x):
    u=np.clip(x,0.,1.)
    return u**3*(10+u*(6*u-15))
def sample_at(y,s):
    i=np.int32(np.floor(s))
    k=(s-i).astype('f')[:,None]
    return (1.-k)*y[i]+k*y[i+1]

def bus(x,freq,kind='low',order=3):
    return sg.sosfilt(sg.butter(order,freq,kind,fs=SR,output='sos'),x,axis=0).astype('f')

def room(x,seconds=1.6,seed=711):
    # A short diffusion tail with sparse early reflections and no direct sound.
    a=np.arange(round(SR*seconds))/SR
    r=np.random.default_rng(seed)
    ir=r.normal(size=(len(a),2))
    t=np.exp(-7*a/seconds)*slew((a-.024)/.056)
    ir*=t[:,None]
    ir=bus(bus(ir,4300.),165.,'high')
    ir/=(np.sqrt(np.sum(ir**2,axis=0))+1.e-6)
    for k,g in ((.025,.18),(.037,.12),(.059,.09),(.084,.075)):
        ir[int(SR*k)] += [g,.0]
        ir[int(SR*(k+.007))]+=[0.,g]
    return sg.oaconvolve(x,ir,axes=0).astype('f')

class Music:
    def __init__(self,src):
        self.src=src
        self.mix=np.zeros((SAMPLES,2),dtype=np.float32)
        self.edits=[]
    def add(self,pos,data,gain=1.):
        a,b=max(pos,0),min(pos+len(data),SAMPLES)
        if b>a:
            self.mix[a:b]+=data[a-pos:b-pos]*gain
    def cut(self,start,end,source,gain=0.,pre=.010,tail=.004,eq=None):
        """Overlap at actual sample positions. Keep transients in their original phase."""
        a=sample(start);b=sample(end)
        p,q=round(SR*pre),round(SR*tail)
        length=b-a+p+q
        first=round(SR*sec(source))-p
        z=self.src[first:first+length].copy()
        if len(z)!=length:raise ValueError((len(z),length))
        if eq:z=eq(z)
        z=fades(z,pre+min(tail,.003),pre+tail)
        self.add(a-p,z,db(gain))
        self.edits.append((start,end,source,round(sec(source),6),gain))
    def pull(self,first=64,last=84,gain=-.45,colour=0.,style='legacy'):
        a,b=sample(first),sample(last)
        # Exact agreement with position_at() at every picture sample including reversal.
        i=np.arange(a-480,b+240)
        k=(i/SR-LEAD)/BEAT
        progress=(k-PULL)/(LET_GO-PULL)
        z=np.clip(progress,0.,1.)
        velocity=1.-JUMP*30.*z*z*(1.-z)**2/(LET_GO-PULL)
        beat=444.+k-JUMP*unit5(progress)
        points=(OFFSET+beat*BEAT)*SR
        wave=sample_at(self.src,points)
        # Band-limit the swept source before resampling to keep transposed cymbals clean.
        if style=='legacy':
            first_i=int(points.min())-SR//8
            final_i=int(points.max())+SR//4
            raw=self.src[first_i:final_i]
            dull=sample_at(bus(raw,3350.,'low',5),points-first_i)
            h=slew((np.abs(velocity)-1.0)*1.25)
            wave+=((dull-wave)*h[:,None]).astype('f')
        else:
            from retime import under_finger
            wave=under_finger(self.src,points,progress,velocity,wave,style)
        wave=bus(wave,28.,'high',2)
        arc=slew(progress/.24)*slew((1.-progress)/.17)
        gate=np.minimum(1.,np.abs(velocity)*1.4)**.36
        envelope=gate*(1.-(.41+colour)*arc)
        wave*=envelope[:,None].astype('f')
        self.add(a-480,fades(wave,.012,.014),db(gain))
        self.edits.append((first,last,'live reverse',PULL,LET_GO,JUMP,style))
    def tail(self,start,source,length=1.17,pitch=1.,gain=-.12,air=.36):
        n=round(SR*length)
        a=sample(start)
        q=np.arange(-400,n)
        t=q/SR
        x=sample_at(self.src,SR*sec(source)+q*pitch)
        # Keep the actual first attack of the record and let the next response decay.
        env=slew((t+.008)/.009)*(1.-slew((t-.155)/max(.035,length-.155)))
        env*=np.exp(-7*np.maximum(0.,t-.075)/length)
        x*=env[:,None].astype('f')
        self.add(a-400,x,db(gain))
        self.add(a-400,room(x,2.1),db(gain)*air)
        self.edits.append((start,'tail',source,length,pitch))
    def carve(self,start,end,gain,pre=.16,tail=.19):
        a,b=sample(start),sample(end)
        i,j=max(0,a-round(SR*pre)),min(SAMPLES,b+round(SR*tail))
        t=np.arange(i,j)
        f=slew((t-a+SR*pre)/(SR*pre))*slew((b-t+SR*tail)/(SR*tail))
        self.mix[i:j]*=db(f[:,None]*gain)
    def thin(self,start,end,freq,gain,duration=.24):
        a,b=sample(start),sample(end)
        raw=self.mix[a:b].copy()
        filtered=bus(raw,freq)
        t=np.arange(len(raw))/SR
        env=slew(t/duration)*slew(t[::-1]/duration)
        self.mix[a:b]+=((db(gain)*filtered-raw)*env[:,None]).astype('f')
    def finish(self):
        fades(self.mix,.011,.29)
        meter=pyln.Meter(48000)
        loud=meter.integrated_loudness(self.mix)
        peak=20.*np.log10(np.max(np.abs(self.mix)))
        print('turn',loud,peak,flush=True)
        return self.mix*db(-16.-loud)

def arrange(src,edit,rewind='legacy'):
    m=Music(src)
    if edit=='A':
        m.cut(0,8,500,.11,pre=.026,tail=.003)
        m.cut(8,24,288,-.3)
        m.cut(24,32,52,.52)
        m.cut(32,40,376,-.38)
        m.cut(40,48,404,-.56)
        m.cut(48,64,660,-.27)
        m.pull()
        m.cut(84,88,696,.16)
        m.tail(88,668,.72,pitch=1.,air=.48)
        m.carve(34.85,35.88,-1.7)
        m.thin(54,56,2000,-3.3,.24)
    elif edit=='B':
        m.cut(0,8,280,-.3,pre=.027)
        m.cut(8,16,652,-.55)
        m.cut(16,24,664,-.42)
        m.cut(24,32,52,.45)
        m.cut(32,40,500,.0)
        m.cut(40,56,360,-.55)
        m.cut(56,64,376,-.38)
        m.pull(colour=.1)
        m.cut(84,88,378,-.3)
        m.tail(88,384,1.3,pitch=1.,air=.36)
        m.thin(26,30,3100,-1.15,.5)
    elif edit=='C':
        m.cut(0,8,500,.11,pre=.026,tail=.003)
        m.cut(8,24,288,-.3)
        m.cut(24,32,52,.52)
        m.cut(32,48,368,-.48)
        m.cut(48,56,404,-.56)
        m.cut(56,64,660,-.27)
        m.pull(colour=.07,style=rewind)
        m.cut(84,88,696,.16)
        m.tail(88,384,1.14,pitch=1.,air=.38)
        m.carve(37.72,39.65,-4.8)
        m.thin(27.5,31,3100,-1.7,.35)
    else:raise KeyError(edit)
    return m.finish(),m.edits

def checks():
    # A reversible time map is shared by the recorded scrub and the rendered UI.
    frames=np.arange(hit(64),hit(84))
    t=(frames/60-LEAD)/BEAT
    b=444.+t-JUMP*unit5((t-PULL)/(LET_GO-PULL))
    f=np.array([position_at(n) for n in frames])
    err=np.max(abs(f-(b-IN_BEAT)/LENGTH))*1600.
    print('max clock error in native pixels',err,'motion px per frame',np.diff(f).min()*1600,np.diff(f).max()*1600)
    assert err<1.e-6
    print('landmarks',[(k,round(frame(k),2)) for k in (64,70.,71.,72.,PULL,LET_GO,78.,79.,80.,84.,88.)])

if __name__=='__main__':
    checks()
    data=music()
    for name in sys.argv[1:] or ('A','B'):
        z,edits=arrange(data,name.upper())
        assert len(z)==SAMPLES
        sf.write('proof/music-'+name.lower()+'.wav',z,48000,subtype='PCM_24')
        exportjson('proof/music-'+name.lower()+'.json',edits)
        for k in range(4):
            private(f'pass-{name.lower()}{k}',z[k*12*SR:(k+1)*12*SR],False)
        guard.budget(ROOT,10)
    size()

