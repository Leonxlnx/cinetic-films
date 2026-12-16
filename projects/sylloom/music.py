"""Cut the cleared recording at real phrase attacks. Keep the two source tapes
in separate arrays for independent A/B comparisons and verification.
"""
from meter import *
from timing import *
import pyloudnorm as pyln

def ease(a):
    t=np.clip(a,0.,1.)
    return t*t*(3.-2.*t)

def ramp(n,kind='s'):
    t=np.arange(n,dtype='float32')/(n-1)
    if kind=='s':return ease(t)
    return t

def env(points,n):
    x=np.arange(n)
    out=np.full(n,points[0][1],np.float32)
    for (a,y),(b,z) in zip(points,points[1:]):
        if int(b)>int(a):out[int(a):int(b)]=y+(z-y)*ramp(int(b)-int(a))
    out[int(points[-1][0]):]=points[-1][1]
    return out

def dbv(a):
    return 10**(np.asarray(a)/20.)

def gain(st,pointlist):
    return st*env([(sm(q),dbv(db)) for q,db in pointlist],len(st)).reshape(-1,1)

def mixin(st,layer,when):
    start=max(0,when)
    last=min(len(st),when+len(layer))
    if last>start: st[start:last]+=layer[start-when:last-when]

def hp(st,hz,order=2):
    return signal.sosfilt(signal.butter(order,hz,'highpass',fs=R,output='sos'),st,axis=0).astype(np.float32)

def lp(st,hz,order=2):
    return signal.sosfilt(signal.butter(order,hz,'lowpass',fs=R,output='sos'),st,axis=0).astype(np.float32)

def pan(st,p):
    return st*np.asarray([np.sqrt(1-p),np.sqrt(1+p)],np.float32)

def between(st,a,b,rise,fall):
    part=np.copy(st[round(a*R):round(b*R)])
    n1,n2=round(rise*R),round(fall*R)
    part[:n1]*=ramp(n1)[:,None]
    part[-n2:]*=ramp(n2)[::-1,None]
    return part

def isolated(title,a,b,rate,point,offset,level,balance,hi=0,lo=0,rise=.01,fall=.015):
    part=between(source(title),a,b,rise,fall)
    if rate<0: part=part[::-1]
    if abs(rate)!=1:
        n=round(len(part)/abs(rate))
        x=np.linspace(0,len(part)-1,n)
        part=np.column_stack([np.interp(x,np.arange(len(part)),v)for v in part.T]).astype(np.float32)
    if hi:part=hp(part,hi)
    if lo:part=lp(part,lo)
    part*=dbv(level)/abs(part).max()
    return pan(part,balance)

def place_fx(st,title,a,b,rate,point,offset,level,balance,hi=0,lo=0,rise=.01,fall=.015):
    recipe=[title,a,b,rate,point,offset,level,balance,hi,lo,rise,fall]
    wave=isolated(*recipe)
    when=sm(point)-round(offset*R)
    mixin(st,wave,when)
    return dict(name=title,beat=point,attack_frame=f(point),start=when,end=when+len(wave),recipe=recipe,time_to_own_peak=round((np.argmax(np.max(abs(wave),axis=1))/R-offset)*1e3,3))

def dry_cut(edition):
    """The outgoing 8 ms ends *before* the next attack. Do not copy
    the sustain of the next unused bar across the incoming transient."""
    tape=source('designed')
    st=np.zeros((LENGTH,2),np.float32)
    for b,e,bar in EDITS[edition]:
        prev=round(.010*R)
        n=sm(e)-sm(b)
        s=source_index(bar)
        part=tape[s-prev:s+n]
        if len(part)<n+prev:
            raise ValueError(f'not enough source for {b}/{e}/{bar}')
        st[sm(b)-prev:sm(b)]*=ramp(prev)[::-1,None]
        st[sm(b)-prev:sm(b)]+=part[:prev]*ramp(prev)[:,None]
        st[sm(b):sm(e)]=part[prev:]
    return st

def disappearance(st):
    # The low body disappears first, leaving the edge of the consonants.
    # Lift the crossover under one sustained musical phrase. Once it's
    # gone, leave precisely one empty bar. The next movement repeats it.
    start=sm(72)
    stop=sm(76)
    x=st[start:stop]
    stairs=[(-.3,0),(0,0),(1.6,275),(2.65,1500),(3.86,5800)]
    out=x.copy()
    for (q0,_),(q1,hz) in zip(stairs[1:],stairs[2:]):
        y=hp(x,hz,3)
        w=ease((np.arange(len(x))-round(BEAT*q0))/((q1-q0)*BEAT))
        out[:]=out*(1-w[:,None])+y*w[:,None]
    out[-int(BEAT*.72):]*=ramp(int(BEAT*.72))[::-1,None]
    st[start:stop]=out
    st[stop:sm(80)]=0
    return st

def colors(st,edition):
    res=gain(st,[(0,0),(7.7,.3),(8,0),(22,-.8),(24,-1.2),(31,-1.0),(32,1),(39,1),(41,-.5),(47,-1.8),(48,-.4),(64,-.6),(72,-1),(76,-1),(80,.25),(87,.25),(88,0),(90,0)])
    if edition in ('C','D','F','F2'):
        # The chosen voice comes forward when its tags attach. Ease the
        # competing mids down during the two dry backbeats, then return.
        i,j=sm(15),sm(24)
        V=res[i:j]
        control=env([(0,0),(BEAT,1),(4*BEAT,1),(5*BEAT,.42),(7*BEAT,.55),(9*BEAT,0)],j-i)[:,None]
        body=lp(V,280,2)
        detail=hp(V,6650,2)
        res[i:j]=V*(1-.33*control)+(body*.22+detail*.27)*control
    if edition in ('F','F2'):
        # The rail tips catch on a short, clean intake just ahead of
        # the closing chord. Keep the actual joint at beat 88 fixed.
        a,b=sm(86.7),sm(88.3)
        age=(np.arange(a,b,dtype=np.float64)-FIRST)/BEAT
        mix=np.interp(age,[86,87.10,87.42,87.68,87.84,87.93,88],
                      dbv([0,0,-2,-10,-20,-16,0]))
        frame=signal.sosfiltfilt(signal.butter(2,56,'low',fs=R,output='sos'),mix)
        res[a:b]*=frame[:,None]
    return disappearance(res)

def finish(whole):
    # Carry the cadence into a hand-built stereo reflection train.
    lo=sm(89)
    dry=whole[lo:sm(90)].copy()
    tail=np.zeros((LENGTH-lo,2),np.float32)
    for i,(q,level) in enumerate(zip((.375,.5,.75,1,1.5,2,2.5,3),(-16,-18,-17,-18,-21,-24,-31,-38))):
        wet=lp(hp(dry,240),5600*.86**i)
        wet[:300]*=ramp(300)[:,None]
        wet[-480:]*=ramp(480)[::-1,None]
        mixin(tail,pan(wet[:,::-1] if i%2 else wet,.49*(-1)**i)*dbv(level),round(q*BEAT))
    # Diffuse all but the first echo to preserve definition.
    seed=np.random.default_rng(42)
    taps=seed.standard_normal((R,2)).astype(np.float32)
    taps*=np.exp(-np.arange(R)[:,None]/11890)
    taps/=np.sqrt((taps*taps).sum(0))
    rev=signal.fftconvolve(hp(tail,260),taps,axes=0)[:len(tail)]
    whole[lo:]+=tail*.7+rev*.64
    whole[-18000:]*=ramp(18000)[::-1,None]

def accents(edition='C'):
    fx=np.zeros((LENGTH,2),np.float32)
    data=[]
    def add(*params,**kwargs): data.append(place_fx(fx,*params,**kwargs))
    add('cloth',.31,.86,1.42,0,.165,-14,.19,280,8400)
    add('cloth',5.31,5.65,-1.28,7.99,.224,-18,.13,480,9500)
    add('cloth',7.4,7.97,1.35,29.8,.143,-17,-.55,490,9400)
    add('cloth',2.03,2.62,-1.61,30,.231,-18,.54,480,9250)
    if edition in ('D','F','F2'):add('cloth',5.33,5.68,1.22,42,.136,-20,-.33,550,9650)
    else:add('cloth',5.33,5.68,1.22,42.5,.157,-22,-.33,550,9650)
    add('cloth',1.18,2.1,.78,49,.282,-15,.48,350,7700)
    add('cloth',6.06,6.53,1.13,52,.158,-14,.1,360,7600)
    add('cloth',.34,.901,-1.19,59.94,.294,-18,.25,220,7800)
    add('cloth',7.45,7.93,-1.8,87.84,.168,-11 if edition=='F2' else -14,-.28,320,11600)
    for i,(pos,level) in enumerate([(21,-20),(23,-11),(25,-15),(27,-16),(29,-19),(31,-14),(33,-13),(35,-16),(49,-19),(61,-15),(65,-17),(81,-13),(85,-14)]):
        add('clap',0,.211,1+(.04,-.033,0)[i%3],pos,.0032,level,[.04,-.13,.14][i%3],230,10600,rise=.0007,fall=.034)
    for i,(pos,level) in enumerate([(12,-14),(14,-16),(16,-14),(18,-12),(20,-16),(22,-17),(24,-14),(26,-14),(28,-16),(30,-15),(32,-13),(34,-14),(48,-15),(60,-15),(64,-15),(80,-12),(84,-14)]):
        early=0 if pos==80 and edition=='F2' else .0024
        add('kick',0,.332,1,pos,early,level,0,72,8200,rise=.0008,fall=.126)
    if edition in ('D','F','F2'):
        add('kick',0,.332,1,82,.0024,-18,0,72,8200,rise=.0008,fall=.126)
        add('clap',0,.211,1,83,.0032,-16,.09,230,10600,rise=.0007,fall=.034)
    return fx,sorted(data,key=lambda d:d['start'])

def true_peak(x,over=4):
    return db(abs(signal.resample_poly(x,over,1,axis=0)).max())

def master(st,target=-14.54):
    meter=pyln.Meter(R)
    g=dbv(target-meter.integrated_loudness(st))
    out=st*g
    # The linked short look-ahead gain is computed from the true peak
    # in overlapping 1 ms neighborhoods and released over ~70 ms.
    for _ in range(2):
        from scipy.ndimage import maximum_filter1d,gaussian_filter1d
        z=signal.resample_poly(out,4,1,axis=0)
        peak=abs(z).reshape(-1,4*48*2).max(1)
        env0=np.minimum(1,dbv(-1.85)/np.maximum(.00001,peak))
        loud=np.minimum(1,1-maximum_filter1d(1-env0,16))
        ceiling=gaussian_filter1d(loud,2)
        residual=signal.lfilter([1],[1,-.974],np.r_[0,np.maximum(0,np.diff(ceiling))])
        ceiling=np.maximum(.62,ceiling-.18*residual)
        gc=np.interp(np.arange(len(out))/48-.5,np.arange(len(ceiling)),ceiling)
        out*=gc[:,None]
        out*=dbv(target-meter.integrated_loudness(out))
        del z
        if true_peak(out)<-1.6: break
    print('LUFS',meter.integrated_loudness(out),'dBTP',true_peak(out),'at source gain',db(g),'dB',flush=True)
    return out

def produce(edition,save=False):
    guard.budget(P,10)
    dry=dry_cut(edition)
    st=colors(dry,edition)
    finish(st)
    fx,fxlist=accents(edition)
    full=master(st+fx)
    if edition=='F2':
        assert np.count_nonzero(full[sm(76):sm(80)])==0
    if save:
        sf.write(C/'music.wav',st,R,subtype='FLOAT')
        sf.write(C/'effects.wav',fx,R,subtype='FLOAT')
        sf.write(C/'program.wav',full,R,subtype='FLOAT')
        write_json(C/'effects.json',fxlist)
        write_json(C/'release-edit.json',dict(edition=edition,cuts=EDITS[edition]))
    # No visual data here. All auditions are reduced-bandwidth copies.
    sample=signal.resample_poly(full.mean(1),1,3)
    sf.write(P/'study'/f'mix-{edition}.wav',sample,16000)
    return full

if __name__=='__main__':
    for e in sys.argv[1:]:
        if e in EDITS:produce(e,'save' in sys.argv)
    if 'drive' in sys.argv:
        from pressure import measure
        measure()
