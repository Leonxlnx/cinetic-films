"""Original short-form video, A lighting rehearsal.

No stock photographs or performers. Project a changing bank of real-scale
lamps into a shallow theatre. The recorded voice and these exact camera
positions are cut together by cut.py. This source is independent of the UI.
"""
from press import *
from cut import TAKES,locate

# X to stage right, Y above deck, Z from camera into stage. All units metres.
FOCAL=1540.
EYE=1.48
HORIZON=698.
REAR=13.2
FRONT=6.4
COLOURS=(None,
    (0xffff5c57,0xfffc866c,0xff40071f,0xff170716),
    (0xff9991ff,0xff99ddff,0xff1d1568,0xff090923),
    (0xffffb145,0xffffda8d,0xff70220a,0xff1c0717),
    (0xff54e2b8,0xffa3eecf,0xff073c40,0xff071022),
    (0xffff4c56,0xffff9a73,0xff5d0c28,0xff160717))
# Focus choices are deliberately different in still thumbnails.
KEY={'start':1,'next':2,'a':1,'one':1,'two':2,'three':3,'four':4,'show':5}
def project(x,y,z):
    return CX+FOCAL*x/z,HORIZON+(EYE-y)*FOCAL/z
def deck(x,z):return project(x,0,z)
YBACK=deck(0,REAR)[1]
YFRONT=deck(0,FRONT)[1]

def noise(w,h,rng,detail=1):
    """Octaves in scene space, sampled once. Shared between luminous and unlit surfaces."""
    z=np.zeros((h,w),np.float32)
    for k in range(detail):
        rx=round(8*(2**k));ry=round(6*(2**k))
        z+=cv2.resize(rng.standard_normal((ry,rx),dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)*(.57**k)
    return z/(np.std(z)+1e-5)

@lru_cache(maxsize=5)
def backdrop(index):
    """A velvet cyclorama and lightly worn painted deck under the dim house lights."""
    c0,c1,c2,c3=COLOURS[index]
    rng=np.random.default_rng(6251)
    w,h=1440,810
    v=np.arange(h,dtype='f')[:,None]/h
    u=np.arange(w,dtype='f')[None,:]/w
    u0=(u-.5)*2
    v0=v*(H/YBACK)
    x=u0+(.004*np.sin(17*u0+4*v0)+.0023*np.sin(53*u0+v0)+.0017*np.sin(10*v0-3*u0))*v0**2
    # Uneven gathering on a tensioned drape. No tied knots or drawn
    # silhouettes. The highlights follow the fabric normal.
    cycles=17*x+.09*np.sin(40*x)+.13*np.cos(12*x+v0)+.087*np.sin(5.1*x+1.6*v0)
    da=cycles*tau
    sheen=(np.maximum(np.cos(da+.55*np.sin(da+.73)),0)**1.37)
    folds=.27+.17*np.cos(da-.29)+.15*sheen+.23*sheen**6+.055*np.sin(da*2.7+.23)
    hem=np.exp(-((v0-1)/.032)**2)
    field=noise(w,h,rng,6)
    atmospheric=(.50-.18*np.cos((v0-.7)*pi))*(.67-.63*u0**2)
    silhouette=.25+.68*np.exp(-((v0-.65)/.54)**2)
    light=(.5*folds+.2*sheen+.1*hem)*silhouette*(.94-u0**2*.63)
    light+=.025*field+.01*np.sin(x*w*1.22)
    vignet=np.maximum(0,(1-.65*u0**2))*(.76+.18*np.sin(v*pi))
    floor=v*H>=YBACK
    floor_t=((v*H-YBACK)/(YFRONT-YBACK)).clip(0,1)
    grain=rng.standard_normal((h,w),dtype='f')
    rear=np.asarray(rgb(c2)[::-1],dtype='f')
    front=np.asarray(rgb(c3)[::-1],dtype='f')
    frame=np.full((h,w,4),255,'uint8')
    for ch in range(3):
        curtain=(front[ch]*.63+rear[ch]*(.2+light+.68*atmospheric))*vignet
        floorplane=(front[ch]*.70+rear[ch]*(.26-.16*floor_t+.025*field+.025*grain))*(1-.5*u0**2)
        plane=np.where(floor,floorplane,curtain)
        frame[:,:,ch]=np.clip(plane+grain*1.45+5,0,255)
    s,c=layer(w,h)
    c.drawImage(dataimg(frame),0,0)
    c.scale(w/W,h/H)
    # Receding planks and a narrow brass lip at the foot of the apron.
    seg(c,0,YBACK,W,YBACK,BLACK,6,.47)
    for i in range(-16,17):
        x=i*.515
        seg(c,*deck(x,REAR),*deck(x,FRONT),BLACK,1.45,.19)
    for z in [12.4,11.45,10.43,9.28,7.99,6.52]:
        x,y=deck(0,z)
        seg(c,0,y,W,y,c1,1.2,.060)
        seg(c,0,y+1.7,W,y+1.7,BLACK,1.6,.20)
    box(c,rect(0,YFRONT,W,H-YFRONT),BLACK,0,.54)
    # Latent grid of freshnel practicals, soft enough to read as atmosphere.
    for i in range(-18,19):
        x,y=project(i*.415,.12,12.6)
        disk(c,x,y,3.8,c0,.16 if i%2 else .25)
        disk(c,x,y,1.2,c1,.42)
    return s.makeImageSnapshot()

@lru_cache(maxsize=28)
def beam(index,travel=0):
    """Luminous chord through an expanding cone, including a scattered halo.

    At each height the projected radius follows a small aperture plus the
    tangent of the spread. Integrating a softened radial density through
    the chord gives a white core and a narrow, airy colored penumbra.
    """
    if travel>1:
        # A tracked lamp is a fan of different velocities. The shaft at
        # its fixed pivot has no travel. The end over the painted deck
        # sweeps through the full shutter. Interpolate odd-width exposure
        # kernels by projected height, preserving the beam's total energy.
        original=pixels(beam(index))
        w,h=original.shape[1],original.shape[0]
        result=original.copy()
        widths=np.linspace(0,travel,h,dtype='f')
        previous=original
        for n in range(3,travel+2,2):
            now=cv2.blur(original,(n,1),borderType=cv2.BORDER_REPLICATE)
            a,b=np.searchsorted(widths,(n-2,n),side='right')
            weight=((widths[a:b]-n+2)*.5)[:,None,None]
            result[a:b]=np.rint((1-weight)*previous[a:b]+weight*now[a:b]).astype('uint8')
            previous=now
        return dataimg(result,True)
    col,centre,_,_=COLOURS[index]
    w,h=512,830
    u=np.linspace(-2.2,2.2,w,dtype='f')[None,:]
    v=np.linspace(0,1,h,dtype='f')[:,None]
    radius=.087+.913*v
    r=u/radius
    vfreq=2*np.pi*(r+.09*np.sin(r*2))
    shaft=np.maximum((1-r*r),0)**.68
    scatter=np.exp(-r**2*.62)*.24
    band=np.exp(-((abs(r)-.9)/.018)**2)*.08
    fall=(.33+1.25/(1+v*5))
    k=.91+.045*np.cos(2.1*vfreq)+.028*np.sin(9*vfreq)+.024*np.cos(19*vfreq)
    body=(shaft+band+scatter)*fall*k
    edge=np.clip((1-v)*29,0,1)
    core=np.exp(-(r*1.4)**2)*np.exp(-v*5.9)
    frame=np.zeros((h,w,4),'uint8')
    for ch,(x,y) in enumerate(zip(rgb(col)[::-1],rgb(centre)[::-1])):
        out=(x*body*.89+y*core*.62+core**3*155)*edge
        frame[:,:,ch]=np.clip(out,0,255)
    frame[:,:,3]=np.max(frame[:,:,:3],axis=2)
    return dataimg(frame,True)
@lru_cache(maxsize=2)
def veil(n=0):
    """The haze is stationary in world space with a small convection drift."""
    w,h=1024,604
    rng=np.random.default_rng(29519+45*n)
    field=noise(w,h,rng,7)
    a=np.clip(222+20*field+6*rng.normal(size=field.shape),162,255).astype('uint8')
    rgba=np.broadcast_to(a[:,:,None],(h,w,4)).copy()
    return dataimg(rgba,True)

def radial_ellipse(c,x,y,rx,ry,col,a=1.,ang=0,mode=PLUS,styl='glow'):
    if rx<=0 or ry<=0 or a<.002:return
    if styl=='pool':
        cols=[col,tint(col,.87),tint(col,.62),tint(col,.20),tint(col,0)]
        stops=[0,.47,.68,.85,1]
    elif styl=='floor':
        cols=[col,tint(col,.53),tint(col,.16),tint(col,0)]
        stops=[0,.29,.62,1]
    else:
        cols=[col,tint(col,.66),tint(col,.22),tint(col,.048),tint(col,0)]
        stops=[0,.11,.29,.65,1]
    with posed(c,x,y,rx,ry,ang):
        disk(c,0,0,1,WHITE,a,shader=radial(0,0,1,cols,stops),mode=mode)

def angles(k,src):
    # A and the following word are one shot, with separate sound onsets.
    clip=TAKES['one' if k=='a' else k]
    t=(src-(82 if k in ['a','one'] else clip.a))/(clip.b-(82 if k in ['a','one'] else clip.a))
    t=bound(t)
    progress=t*.38+.62*smooth(t)
    if k=='start':
        return [(1,-2.16,4.87,8.6,mix(-.24,2.25,progress),8.06,1.01,1)]
    if k in ('one','a'):
        return [(1,-2.17,4.78,8.4,mix(.32,1.8,progress),8.32,1.04,1)]
    if k=='next' or k=='two':
        q=progress if k=='next' else .28+.46*progress
        return [(2,j*(2.5+.09*j),4.66,8.8,j*(.58+.97*q),8.7+j*.39,.79,.96) for j in [-1,1]]
    if k=='three':
        return [(3,j*2.38,4.72+.35*(j==0),9.2,j*(1.71+progress*.56)+(.20-progress*.42),8.4+(j==0)*.62,.76,.93) for j in [-1,0,1]]
    if k=='four':
        return [(4,j*1.26,4.7+(1 if abs(j)==1 else 0)*.34,9.1,j*(.76+.37*progress)-.38+.56*progress,8.75-j*.12,.58,.96) for j in [-3,-1,1,3]]
    raise ValueError(k)

def show_lights(t):
    # The lamp that closes the countdown stays on its original steel.
    # Four other heads come up on the brass. All five rotate about fixed
    # pivots. The air and flare clocks continue from the last red frame.
    p=out(t,0,26,2)
    result=[]
    for j in (-2,-1,0,1,2):
        col={-2:3,-1:1,0:2,1:3,2:1}[j]
        x,y,z={0:(0.,5.08,9.14),1:(2.17,4.78,8.4),2:(3.76,4.76,8.88)}[abs(j)]
        target=(col,math.copysign(x,j),y,z,
                j*(.26+1.36*p)+sin(t*.032+j)*.74,8.78-.24*cos(t*.06+j),
                .76+.16*sin(.053*t-j),(.67+.16*sin(t*.071+j))*(.48+.52*out(t,0,8)))
        if j==-1:
            a=angles('one',105)[0]
            q=out(t,0,23,2)
            target=a[:4]+tuple(mix(u,v,q) for u,v in zip(a[4:],target[4:]))
        result.append(target)
    return result

def lens(c,x,y,col,brt,phase):
    # Small area light and two spread functions. Keep the optical center on
    # the fixture even while the floor spot slides sideways.
    radial_ellipse(c,x,y,180,118,col,.18*brt)
    radial_ellipse(c,x,y,88,83,col,.55*brt)
    radial_ellipse(c,x,y,40,43,WHITE,.76*brt)
    radial_ellipse(c,x,y,91+20*sin(phase),4.3,col,.38*brt)
    radial_ellipse(c,x,y,4.4,64,WHITE,.22*brt,-31)
    oval(c,x,y,22,14,col,.77*brt,mode=PLUS)
    oval(c,x,y,18,11,WHITE,.95*brt,mode=PLUS)
    # Curved screen-space flare from a real flare ghost across the optical axis.
    radial_ellipse(c,CX-(x-CX)*.53,CY-(y-CY)*.53,39,35,col,.048*brt)

def paint_lamp(c,state,src,phase,travel=0):
    colour,x,y,z,X,Z,r,intensity=state
    col,centre,shade,deep=COLOURS[colour]
    ax,ay=project(x,y,z)
    bx,by=deck(X,Z)
    # The visible width of a horizontal disk as projected onto the deck.
    width=FOCAL*r/Z
    height=(EYE/Z)*width
    tilt=degrees(atan2(-X*EYE,Z*Z+X*X))
    power=(.986+.014*sin(src*.24+phase))*intensity
    # Light spilling onto the backdrop and specular paint of the stage.
    radial_ellipse(c,bx,YBACK-128,width*4.4,422,col,.19*power)
    radial_ellipse(c,(ax+bx)*.5,(ay+by)*.5,403,925,col,.155*power)
    radial_ellipse(c,bx,by,width*2.46,height*2.7,col,.35*power,tilt,styl='floor')
    radial_ellipse(c,bx,by,width*1.29,height*1.5,col,.83*power,tilt,styl='pool')
    radial_ellipse(c,bx,by,width*1.04,height*1.2,centre,.66*power,tilt,styl='pool')
    radial_ellipse(c,bx,by+35,width*1.07,146,col,.25*power,tilt,styl='floor')
    # Integrate a tapered shaft through the projected pool center.
    with posed(c,ax,ay):
        h=by-ay
        dw=width*4.4
        c.concat(sk.Matrix.MakeAll(1,(bx-ax)/h,0,0,1,0,0,0,1))
        image(c,beam(colour,travel),rect(-dw*.5,0,dw,h+1),power,PLUS)

def rig(c,index,lights,time,show):
    for i,light in enumerate(lights):
        tag,x,y,z,X,Z,r,v=light
        ax,ay=project(x,y,z)
        seg(c,ax,-3,ax,ay-30,BLACK,3,.77)
        edge=blend(COLOURS[tag][3],BLACK,.6)
        a=degrees(atan2(ax-deck(X,Z)[0],deck(X,Z)[1]-ay))
        with posed(c,ax,ay,rot=a):
            box(c,rect(-15,-38,30,32),edge,6)
            box(c,rect(-17,-18,34,16),BLACK,5)
            seg(c,-13,-23,14,-23,COLOURS[tag][0],1.3,.22)
            seg(c,-14,-19,14,-19,COLOURS[tag][0],1.3,.18)

def sparkle(c,lights,t):
    # A few particles are visible only inside illuminated air. World-locked.
    for i in range(122):
        x=((3461.33*i+94.42*sin(i)+t*(.86+.34*sin(i*.94)))%1856)+32
        y=((173.55*i+41.32*cos(i)-t*(.73+.40*cos(i)))%752)+123
        for tag,lx,ly,lz,px,pz,rad,bright in lights:
            ax,ay=project(lx,ly,lz)
            bx,by=deck(px,pz)
            g=(y-ay)/(by-ay)
            if not 0<g<1:continue
            u0=abs(x-mix(ax,bx,g))/(rad*FOCAL/pz*(g+.08))
            if u0<1:
                mag=bound(1-u0*u0)*(.52+.28*sin(.084*t+i))*bright
                disk(c,x,y,.54+.9*(i%9)/9,COLOURS[tag][1],mag*.69,mode=PLUS)
                break

def between_cues(t):
    """Direct the outgoing blue pair off the set before the first red cue.

    The lamp heads remain fixed in space. Only the centers of the projected
    spots travel, and the practicals dim in physically separate exposures.
    """
    a=ease(t,.06,.93)
    outgoing=angles('two',119)
    incoming=angles('one',86)
    merged=[]
    for state in outgoing:
        col,x,y,z,X,Z,r,v=state
        outX=X+math.copysign(a*5.45,X)
        outZ=Z-.7*sin(pi*a)
        brt=v*(1-ease(t,.47,.95))
        if brt>.001:
            merged.append((col,x,y,z,outX,outZ,r*(1+.23*a),brt))
    for state in incoming:
        col,x,y,z,X,Z,r,v=state
        brt=v*ease(t,.47,.95)
        if brt>.001:
            merged.append((col,x,y,z,X-.71*(1-ease(t,.48,.99)),Z,r,brt))
    return merged

def exposures(k,src,lights,transition):
    def at(offset):
        if transition is not None:rig=between_cues(bound(transition+offset/36))
        elif k=='show':rig=show_lights(max(0.,src+offset))
        else:rig=angles(k,src+offset)
        return {state[:4]:deck(*state[4:6])[0] for state in rig}
    early,late=at(-.5),at(.5)
    result=[]
    for light in lights:
        tag=light[:4]
        center=deck(*light[4:6])[0]
        speed=abs(late.get(tag,center)-early.get(tag,center))
        projected=FOCAL*light[6]/light[5]*4.4
        n=min(16,round(speed*.31*512/projected))
        result.append(n if n>1 else 0)
    return result
def render(k,src,w=960,transition=None,copy=True):
    """Single exact exposure, also used to sample a filmstrip thumbnail."""
    h=round(w*9/16)
    z=w/W
    t=src
    isshow=k=='show'
    if isshow:t+=105
    lights=show_lights(src) if isshow else angles(k,src)
    index=KEY[k]
    if transition is not None:
        lights=between_cues(transition)
        t=mix(119,86,transition)
    s,c=layer(w,h,BLACK)
    c.scale(z,z)
    image(c,backdrop(index),FULLRECT)
    if transition is not None:
        image(c,backdrop(1),FULLRECT,ease(transition,.27,.87))
    rig(c,index,lights,t,isshow)
    # Keep one low-frequency scattering surface. The projected sources,
    # airborne detail and silhouette of each fixture stay at full precision.
    m=min(w,1056)
    cloud,air=layer(m,round(m*9/16))
    air.scale(m/W,m/W)
    travel=exposures(k,src,lights,transition)
    for j,state in enumerate(lights):
        phase=j-1 if isshow else j
        paint_lamp(air,state,t,phase,travel[j])
    delta=18*math.sin(t*.023)
    image(air,veil(),rect(-94+t*.32,-52+delta,W+151,H+110),1,IN)
    image(c,cloud.makeImageSnapshot(),FULLRECT,1,PLUS)
    for j,(tag,x,y,z0,*rest) in enumerate(lights):
        ax,ay=project(x,y,z0)
        lens(c,ax,ay,COLOURS[tag][1],rest[-1],t*.18+j-int(isshow))
    sparkle(c,lights,t)
    if isshow and copy:slate(c,src)
    return s.makeImageSnapshot()

def slate_ink(c,t):
    from words import sentence
    sentence(c,t,('Live','tonight'),182,(1,18),y=490,weight=490,track=-.022,
             col=WHITE,active=0xffffdebe,mode=('split','focus'),lead=11,slot=22,
             duration=(13,16),alpha=out(t,1,10))

SHADE=(0,3.8,12.5,13.8,tint(PLUM,.53))
def slate(c,t):
    """Keep title edges legible where a bright spotlight passes behind."""
    if t<1:return
    p=sk.Paint()
    p.setImageFilter(sk.ImageFilters.DropShadow(*SHADE))
    c.saveLayer(center(CX,490,1286,372),p)
    slate_ink(c,t)
    c.restore()

@lru_cache(maxsize=32)
def sample(k,n,w):return render(k,n,w)
@lru_cache(maxsize=12)
def still(k,w=240):
    t=(TAKES[k].a+TAKES[k].b)*.5
    return sample(k,round(t),w)
def video(order,n,w):
    k,src=locate(order,n)
    return sample(k,floor(src),w)

if __name__=='__main__':
    import time
    k=sys.argv[1]
    t0=time.perf_counter()
    img=render(k,int(sys.argv[2]),int(sys.argv[3]))
    jpg(PROOF/f'light-{k}.jpg',img,97)
    print(k,time.perf_counter()-t0)

