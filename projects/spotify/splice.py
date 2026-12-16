"""Rise preview and the soundtrack handoff, at native 60 Hz.

The real four-bar overlap begins at frame 1575. The corresponding view of
the recordings turns into the shared waterline as the last bar comes in.
"""
from screens import *
import swell

START,SWAP=1575,2025
HIT_RISE=1434
def frame_bar(n):
    return int(math.floor(112.5*n+.5))

def energy(f):
    m=(f-SWAP)%28.125
    return .74*exp(-m*.12)+.26*exp(-.034*(m-6)**2)
def touch(c,f,t,x,y,r=21,a=1.):
    dt=f-t
    if -7<dt<15:
        shape=smooth(-7,-1,dt)*(1.-smooth(1,14,dt))
        radius=r*(.83+.28*out(0,14,dt)+.14*(1.-smooth(-7,1,dt)))
        swipehint(c,x,y,shape*a,radius)
def ticker(c,f,p,alpha=1.):
    """The preview rail and central playback control."""
    if p>=0:
        x=60+270*p
        line(c,x,-149,x,149,WHITE,1.9,alpha)
    with about(c,195,0,scale_press(f,1575,.12)):
        box(c,170.8,-16.3,48.4,32.6,0x222222,alpha,16.3)
        if p<0 or p>=1:triangle(c,195.8,0,14.4,WHITE,alpha)
        else:pause(c,195,0,13,WHITE,alpha)
def header(c,y,save_scale=1.,a=1.):
    label(c,'Cancel',16,y+5.,14.1,WHITE,LABEL,a)
    centered(c,'Edit transition',195,y,16.4,WHITE,TITLE,a)
    with about(c,359,y,save_scale):
        label(c,'Save',374,y+5.,14.2,GREEN,TITLE,a,1.)
def editor_body(c,f,p,settings=True,curve=1.,a=1.,rise=True,controls=True):
    header(c,-294,scale_press(f,2110,.13),a)
    mixer_header(c,'pool',-206,a)
    if controls:
        mixer_wave(c,p,prog=curve,rise=rise,a=a,hit=scale_press(f,1575,.12))
        touch(c,f,START,195,0,25,a)
    mixer_header(c,'arena',224,a)
    if settings:
        mixer_options(c,294,curve,a,scale_press(f,HIT_RISE,.09),auto=0.)
        touch(c,f,HIT_RISE,272,394,25,a)

def prelisten(c,f):
    """From the four-bar controls to a precisely aimed preview."""
    bg(c,SURFACE)
    q=out(HIT_RISE,HIT_RISE+28,f,3.)
    t=ease(1482,1549,f,2.1)
    h=smooth(1410,1504,f)
    z=lerp(3.29,3.34,h)*lerp(1,1.4,t)
    v=lerp(281.,280.,h)*(1.-t)+10*sin(pi*t)
    u=lerp(216.,195.,t)+7*sin(pi*t)
    with stage(c,u,v,z,960,545-9*t,lerp(.5,-1.3,t),lerp(-8,3,t),lerp(-4,1,t)):
        editor_body(c,f,-1,curve=q)
def first_bar(c,f):
    bg(c,SURFACE)
    p=(f-START)/(SWAP-START)
    # A withheld response. The camera leaves the contact once the first bar is audible.
    k=ease(1580,1647,f,2.1)
    z=4.675*(2.125/4.675)**k
    u=195-2.1*sin(k*pi)
    with stage(c,u,-7*sin(k*pi),z,960,536+6*seq(1575,1665,f),-1.3*(1-k),3*(1-k),1-1.7*k):
        editor_body(c,f,p)
def beat_macro(c,f):
    # The change of scale leaves the playhead a little to the left of center.
    p=(f-START)/(SWAP-START)
    bg(c,SURFACE)
    q=seq(1688,1772,f)
    w=out(1688,1772,f,2.05)
    u=157+35*q
    v=102.2-2.2*w
    with stage(c,u,v,7.36-.27*w,960,540,.82-1.42*q,-7+6*q,2-3*q):
        editor_body(c,f,p)

def travel(c,f,variant=0):
    """Stay on the incoming lane. Variant A makes a single cut to the automation view.
    Variant B carries the playback control along the curve without a scale cut."""
    bg(c,SURFACE)
    p=seq(START,SWAP,f)
    head=60+270*p
    ht=11.+127.*(1.-p*p*(2.85-1.85*p))
    pr=out(HIT_RISE,HIT_RISE+28,f,3.)
    if variant==0:
        if f<1631:
            t=ease(1482,1550,f,2.1)
            settle=smooth(1482,1631,f)
            z=lerp(3.30,2.085,t)+.046*settle
            u=lerp(216.,195.,t)+7*sin(pi*t)
            v=lerp(281,0,t)
            with stage(c,u,v,z,960,539-5*t,lerp(.5,-.35,t),lerp(-8,2,t),lerp(-4,1,t)):
                editor_body(c,f,p if f>=1575 else -1,curve=pr)
            return
        q=seq(1631,1772,f)
        t=ease(1658,1779,f,1.63)
        m=lerp(6.76,6.42,q)
        z=exp(lerp(log(m),log(3.187),t))
        u=lerp(head+61.-34.*q,195.,t)
        v=lerp(clamp(ht*.78,86.,102.),4.*cos((f-1773)*.016),t)
        roll=lerp(1.05,-.38,t)
        yaw=lerp(-8.,0.,t)
        pitch=lerp(2.2,0.,t)
        with stage(c,u,v,z,960,535-5*t,roll,yaw,pitch):
            mixer_wave(c,p)
        return
    if f<1575:prelisten(c,f);return
    q=seq(1575,1772,f)
    t=ease(1612,1774,f,1.96)
    lower=ease(1584,1653,f,1.88)
    z=exp(lerp(log(4.675),log(3.20),t))
    # Follow the trajectory with a lead that decays to zero at the next bar.
    u=lerp(195.,head+58.*(1.-q),sin(pi*q)**1.37)
    v=lerp(0.,ht*.82,lower)*(1.-t)+4.*t
    with stage(c,u,v,z,960,536-6*t,-1.3+.92*t,3-3*t,1.-t):
        mixer_wave(c,p,hit=scale_press(f,1575,.12))
        touch(c,f,1575,195,0,25)

@lru_cache(maxsize=2)
def contours(title):
    a=np.asarray(waves()[title]['amp'])
    b=.86*a.reshape(-1,4).max(1)+.14*a.reshape(-1,4).mean(1)
    x=np.linspace(-7.5,397.5,len(b))
    return x,b.astype('float32')
def window_path(n,amount,full,open_to=0.):
    """The actual peak magnitudes define both irregular, advancing boundaries."""
    x,y=contours('Arena' if n else 'Pool')
    center=74.5 if n else -73.5
    h=51*y
    if full:
        limit=198
        low=0 if n else -limit
        high=limit if n else 0
    else:
        low=center-69.
        high=center+69.
    y0=(center-h)*(1.-amount)+amount*low
    y1=(center+h)*(1.-amount)+amount*high
    if open_to:
        y0=y0*(1.-open_to)+open_to*(-.4 if n else -168.)
        y1=y1*(1.-open_to)+open_to*(168. if n else .4)
    return sk.Path().addPoly(list(zip(x.tolist(),y0.tolist()))+list(zip(x[::-1].tolist(),y1[::-1].tolist())),True)
def deck(c,k,y,amount,scale=1.):
    m=src('arena_wide.jpg' if k else 'pool_wide.jpg')
    w=450*scale
    xp=195.-w*.5
    yp=(y-w*(.22 if k else .229))
    photo(c,m,xp,yp,w,w*1080/1920,amount)
def color_waves(c,f,version=0):
    """A: projected sleeves inside the signal. B: an optical pass across the actual cursor."""
    bg(c,SURFACE)
    p=(f-START)/(SWAP-START)
    u0=out(1772,1842,f,2.25)
    u1=ease(1861,1927,f,2.5)
    z=(3.20-.16*u0)*(1.79**u1)
    v=4.*cos((f-1773)*.016)
    panel=1.-smooth(1859,1883,f)
    ui=1.-smooth(1865,1897,f)
    with stage(c,195.,v,z,960,530+68*u1,-.38*(1.-u1),0.,0.):
        if panel>0:mixer_wave(c,p,a=panel,curve_op=0.,head=False,controls=False)
        for i in [0,1]:
            show=out(1786+i*9,1836+i*9,f,2.)
            if show<=0:continue
            y=-73.5 if not i else 74.5
            amt=.62*smooth(1824,1868,f)+.38*u1
            q=window_path(i,amt,False)
            with save(c):
                c.clipPath(q,doAntiAlias=True)
                if version:
                    x=lerp(-8,398,smooth(1788+i*12,1863+i*8,f))
                    c.clipRect(R(-25,-166,x+25,337))
                deck(c,i,y,show,1.+.022*(f-1810)/60)
        if ui>0:
            mix_curves(c,a=ui)
            ticker(c,f,p,ui)
            if panel:bar_count(c,panel)
        if version:
            gx=lerp(-8,398,smooth(1788,1863,f))
            line(c,gx,-137,gx,139,WHITE,1.4,smooth(1788,1803,f)*(1.-smooth(1848,1863,f)))
def cover_window(c,f,version,raster):
    """Track each sleeve through one animated aperture, with no second cover underneath."""
    bg(c,SURFACE)
    k=ease(1856,1913,f,2.18)
    info=1.-smooth(1859,1883,f)
    details=1.-smooth(1865,1897,f)
    z=3.04*(1.79**k)
    v=4.*cos((f-1773)*.016)
    t=seq(1856,1913,f)
    hz=619.-16.2*smooth(1898,2025,f)
    cx=953.+8*smooth(1903,2014,f)
    yref=lerp(530-z*v,hz,k)
    p=(f-1575)/450
    if info:
        with stage(c,195,0,z,960,yref):mixer_wave(c,p,a=info,curve_op=0.,head=False,controls=False)
    for i in (0,1):
        amt=.62*smooth(1824,1868,f)
        aperture=window_path(i,amt,False,k)
        aperture.transform(sk.Matrix.MakeAll(z,0,960-z*195,0,z,yref,0,0,1))
        with save(c):
            c.clipPath(aperture,doAntiAlias=True)
            center=74.5 if i else -73.5
            wind=450.*(1.+.022*(f-1810)/60)
            initial=yref+z*(center+wind*((710 if i else 563)/1920-(.22 if i else .229)))
            h=lerp(initial,hz,k)
            x=lerp(960,cx,k)
            scale=lerp(z*wind/1920,1.151,k)
            day=1 if i else 0
            dot_params=None
            if not day:
                body=ease(1901,SWAP+6,f,1.9)
                dot_params=(lerp(x+140*scale,1119.-315.*body,k),
                            lerp(h-207*scale,360.-179.*body,k),
                            lerp(124*scale,148+6.78*body,k),smooth(1899,2024,f))
            swell.scenery(c,day,f,scale,x,h,0.,raster,disc=dot_params,railing=0.,glass=.94*k)
    if details:
        with stage(c,195,0,z,960,yref):
            mix_curves(c,a=details)
            ticker(c,f,p,details)
            if info:bar_count(c,info)
def shore(c,f,version=0,raster=1920):
    """Day and night are two camera passes with the same horizon and a moving sun."""
    q=seq(1884,SWAP,f)
    reveal=1.
    sky=ease(1901,SWAP+6,f,1.9)
    follow=seq(2025,2116,f)
    hz=619.-16.2*smooth(1898,2025,f)+9*follow
    x=953.+8*smooth(1903,2014,f)+12*follow
    r=148+6.78*sky+1.*follow
    z=1.151-.122*smooth(1924,2025,f)
    disc=(1119.-315.*sky+8*follow,360.-179.*sky+5*follow,r,smooth(1899,2024,f))
    glass=.94-.48*seq(1984,2100,f)
    if f<SWAP:
        swell.scenery(c,0,f,scale=z,x=x,horizon=hz,raster=raster,disc=disc,reflection=reveal,railing=0.,glass=glass)
        if version:
            t=ease(1968,SWAP,f,1.65)
            if t:
                with save(c):
                    c.clipRect(R(0,0,t*1920,1080))
                    swell.scenery(c,1,f,1.029,x,hz,0.,raster,disc=disc,glass=glass)
                    line(c,t*1920,0,t*1920,1080,0xf5f8ec,3.2,1.-smooth(.96,1,t))
    else:
        swell.scenery(c,1,f,1.029+follow*.006,x,hz,energy(f),raster,disc=disc,glass=glass)

def scene(c,f,version=0,raster=1920):
    if f<1772:travel(c,f,version)
    elif f<1856:color_waves(c,f,version)
    elif f<1913:cover_window(c,f,version,raster)
    else:
        bg(c,0x0b1633)
        shore(c,f,version,raster)
