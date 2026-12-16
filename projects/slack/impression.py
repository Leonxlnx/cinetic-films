"""A single pencil line, counter-moving pressure, page and press sounds."""
from voicing import *

def drawline(take=0):
    # Source time = a fraction of actual tip travel + continuous clock.
    from sharedview import stroke_position, sample_at, STROKE
    start,stop=STROKE
    t=np.linspace(start,stop,233)
    u=np.array([stroke_position(q) for q in t])
    tangent=np.gradient(u,t)
    loc=np.array([sample_at(q)[1] for q in u])
    norm_speed=tangent/tangent.max()
    motion=loc[:,0]
    pan_curve=.079+.30*(motion-motion.mean())/(motion.max()-motion.min())
    a=recorded('pencil_write')
    n=round((stop-start)*STEP)
    time_map=np.linspace(start,stop,n)
    # A monotonic map preserves the recorded order of tip and finger noises.
    arc=np.interp(time_map,t,u)
    sp=np.interp(time_map,t,norm_speed)
    clock=np.linspace(0.,1.,n)
    fraction=(.18,.34,.12)[take]
    progress=clock*(1.-fraction)+arc*fraction
    stop_ms=(1188.,1145.,990.)[take]
    src=np.interp(progress*ms(stop_ms),np.arange(len(a)),a)
    src=filt(src,(292.,9210.))
    # Smooth excessive paper knocks, keeping the initial grain of the pencil.
    meter=ndimage.uniform_filter1d(src**2,ms(18),mode='nearest')
    ratio=np.clip(meter/np.median(meter),.027,27.)
    src/=ratio**(.289 if take==0 else .19)
    src*=.34+.77*sp**.61
    if take==2:src*=1.28-.7*clock
    out=fades(src,.94,36.)
    p=np.interp(time_map,t,pan_curve)
    comp=dict(source='pencil_write',model='velocity and tip position',frames=STROKE,
            fraction=fraction,stop_ms=stop_ms,take=take,attack_ms=msec(onset(out)))
    return Sound(pan(out,p),[comp],'moving')

def presskey(id=0):
    # A rounded cotton-like inner click with a small, harder release.
    grade=(.91,1.08,1.16,.957,1.05,.86,1.15)[id]
    touch=clip('switch_007',0.,59.,rate=1.27*grade,head=.22,tail=12.,band=(100.,6600.))
    cap=clip('switch_001',0.,51.,rate=.78*grade,head=.21,tail=13.,band=(124.,7700.))
    key=clip('switch_007',98.,191.,rate=1.57*grade,head=.71,tail=12.,band=(118.,8500.))
    # Six presses are held four frames. The last is held for five frames.
    up=(5. if id==6 else 4.)*1000./60.
    return assemble((0.,0.,touch.balance(-17.)),
                    (1.1,-3.,cap.balance(-17.)),
                    (up,-3.94,key.balance(-17.)))

def stamp_key(speed=1.):
    return clip('typewriter',0.,112.,rate=speed,band=(147.,7830.),tail=28.)

def feather(id=0):
    # Felt, an airy initial edge and a low paper body.
    rate=[1.29,.89,1.14,.757,1.6,.956,1.433][id]
    direction=[1.,-1.,-1.,1.,-1.,1.,1.][id]
    y=clip('flip',63.,287.,rate=rate,band=(173.,8400.),head=7.5,tail=38.,reverse=id in (1,3,6))
    t=trace(len(y.audio))*rate
    p=np.tanh((t-.097)*22.)*direction*.33
    return y.place(p)

def rotation(id=0):
    # Mechanical sound, pressure shiver, then the release of the paper.
    if id==0:
        return clip('mechanical2',16.,563.,rate=.716,head=11.,tail=53.,band=(109.,7120.))
    if id==1:
        return clip('rattle1',10.,692.,rate=.687,head=19.,tail=72.,band=(160.,5300.))
    if id==2:
        return clip('flip',44.,489.,rate=.728,head=14.,tail=66.,band=(73.,8000.))
    if id==3:
        return clip('lightclunk1',51.,372.,rate=.824,head=9.,tail=36.,band=(90.,7090.))
    if id==4:
        return clip('mechanical1',247.,434.,rate=.805,head=21.,tail=59.,band=(110.,5800.))

def slip(take=0):
    # Friction at the two free ends of the annotation moving out to each side.
    a=clip('flip',127.,421.,rate=.905,band=(110.,4500.),head=18.,tail=46.,reverse=True)
    b=clip('pencil_write',941.,1188.,rate=.88,band=(155.,4200.),head=28.,tail=65.)
    c=tongue(0,0,45.,.53,1.32)
    return assemble((0.,-2.,a.balance(-18.).place(-.13)),
                    (66.,-4.1,b.balance(-18.).place(.16)),
                    (167.,0.,c.balance(-18.).place(.0)))

def grains(n=16,span=.56,kind=0):
    # One granular drag, panning across the actual extent of the ink.
    # The intervals of the halftone screen are projected through a soft,
    # narrow band. It is the same page recording cut into real teeth.
    duration=span+.148
    out=np.zeros((time(duration),2))
    base=recorded('flip')
    for j in range(n):
        q=(j+.5)/n;shape=np.sin(q*np.pi)
        a=ms(91.+96.3*q+19.*math.sin(j*.72+kind))
        b=a+ms(67.+11.*shape)
        y=speed_convert(base[a:b],SR,.95+.35*q+.23*kind)
        y=fades(filt(y,(480.+460.*q,3970.+2500.*q),1),3.7,30.)
        y*=1./level(y)
        y*=.21+shape**1.25*(.72+.28*math.cos(j*2.7+.3)**2)
        d=span*(q+.025*math.sin(1.69*j))
        o=time(d)
        out[o:o+len(y)]+=pan(y,(q-.5)*.8)
    meta=dict(source='flip',model='ink',teeth=n,stroke_s=span,kind=kind)
    return Sound(out,[meta],'moving')

def start_mark():
    return assemble((0.,-1.6,stamp_key(1.18).balance(-17.)),
                    (3.,-1.,tongue(0,0,57.,.76,.7).balance(-17.)))

def test():
    # Keep one ear close to the desk, then listen at exposure.
    bed,_=track(1)
    guard.budget(D,10)
    comp=[]
    for take in range(3):
        q=Timeline()
        e=q.spot(1086,'Loop',drawline(take),-20.34,room=.145)
        print(take,e.info['attack_ms'],e.info['peak_minus_attack_ms'])
        start=1056*STEP;stop=1176*STEP
        t=q.sum()+bed*.618
        comp.append(fades(t[start:stop],16.,22.))
    sf.write(D/'cache'/'pencil-test.wav',np.vstack(comp),SR)
    comp=[]
    for take in range(2):
        q=Timeline()
        for i,(f,g,p) in enumerate(((2387,-17.4,.15),(2415,-22.3,-.08),(2447,-17.3,-.12),(2475,-17.5,.04))):
            if take==1 and i==1:continue
            q.spot(f,'Press',rotation(i),g,position=p,room=.245)
        start=2369*STEP;stop=2542*STEP
        t=q.sum()+bed*.59
        comp.append(fades(t[start:stop],16.,22.))
    sf.write(D/'cache'/'press-test.wav',np.vstack(comp),SR)
if __name__=='__main__':test()
