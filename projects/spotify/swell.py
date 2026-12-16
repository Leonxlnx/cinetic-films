"""Motion and light in two original Canvas studies.

The horizon is the camera reference. Wind-driven wave slopes determine the ray
into an overscanned skyline plate. The surface extends below the still sleeves.
"""
from common import *
from ui import haze
from art import W,B,POOL,ARENA
from dataclasses import dataclass

def pm(a):
    return sk.Image.fromarray(cv.cvtColor(a,cv.COLOR_RGBA2BGRA),colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
@lru_cache(maxsize=2)
def strip(name):
    """Linear vertical shading as full-height premultiplied samples."""
    h=1232
    if name=='metadata':
        shader=linear((0,0),(0,h),[(0x020817,0.),(0x010616,.23),(0x030619,.36),(0x070817,.77),(0x02030a,.92)],[0,.26,.45,.69,1])
    else:
        shader=linear((0,21.*h/558),(0,h),[(0x010919,0.),(0x000715,.3)])
    c,a=new_canvas(4,h)
    box(c,0,0,4,h,shader)
    return pm(a)
@dataclass
class Vista:
    sky:object
    city:object
    rail:object
    reflection:np.ndarray
    h:float
    clear:object
@lru_cache(maxsize=2)
def vista(night):
    with np.load(H/'cache'/f'coast{int(night)}.npz') as ar:
        return Vista(pm(ar['sky']),pm(ar['city']),pm(ar['rail']),ar['reflection'],710 if night else 563,pm(ar['solstice']))
WATER=558.
@lru_cache(maxsize=4)
def coords(k,width,height):
    x=np.arange(width,dtype=np.float32)[None,:]+.5
    y=np.arange(height,dtype=np.float32)[:,None]+.5
    d=(y/height).astype('float32')
    x0=np.ascontiguousarray(np.repeat((x*2880/width),height,axis=0))
    y0=np.ascontiguousarray(np.repeat((710 if k else 563)*1.5-y*WATER/height*(1.38 if k else 1.53),width,axis=1))
    # Water itself is lit by a band of underwater lights near the end wall.
    depth=np.array([0.,.31,.65,1.],dtype=np.float32)
    cols=np.array([(20,20,78),(5,54,151),(0,32,93),(0,14,39)] if k else [(8,101,168),(34,233,221),(7,143,170),(11,43,84)],'float32')
    rgba=np.stack([np.interp(d[:,0],depth,r) for r in cols.T],axis=-1).astype('float32')[:,None,:]
    nc=np.random.default_rng(409+int(k)).standard_normal((height,width),dtype=np.float32)*2.65
    clear=(rgba+nc[:,:,None]).clip(0,255).astype('uint8')
    dimx=max(1,int(width/3.6))
    dimy=max(1,int(height/2.42))
    xx=(np.arange(dimx,dtype='float32')+.5)[None,:]*1920/dimx-460.
    yy=(np.arange(dimy,dtype='float32')+.5)[:,None]/dimy
    z=np.log(yy+.13)*365
    glow=np.exp(-((xx-643)/(145+60*yy))**2-1.6*yy)
    spec=(.16+.84*yy**.6).astype('float32')
    lam=(.77-.26*yy+.075*np.exp(-yy*20)) if k else (.58-.45*yy**.35+.64*glow+.125*np.exp(-yy*18))
    phase=(xx*.022+z*.088,xx*.031-z*.143,xx*.073+z*.252,xx*.132-z*.32,z*.04,xx*.023+z*.12,xx*.048,z*.146,z*.029,xx*.018)
    return x0,y0,clear,spec,lam,phase
@lru_cache(maxsize=3)
def rain_field(h,w):
    """Local radial slope in a foreshortened patch of the reflected stadium."""
    dx=(np.arange(w,dtype=np.float32)[None,:]+.5)*(W/w)-460.-823.
    dy=((np.arange(h,dtype=np.float32)[:,None]+.5)*(WATER/h)-186.)*2.85
    r=np.sqrt(dx**2+dy**2+.4)
    return r,dx/r,dy/r
def slope(n,shape):
    r,x,y=rain_field(*shape)
    # A short impulse. The low-amplitude second crest follows the main one.
    d=4.+249.*(max(.0,n/60))**.81
    q=d-r
    influence=out(0,4,n,1.7)*(1.-smooth(18.,97.,n))
    spread=11.+.22*n
    field=np.exp(-((q-5.)/spread)**2)*np.sin(q*.182)
    field+=.36*np.exp(-((q-23.)/spread)**2)*np.sin((q-22.)*.28)
    field*=influence*.69
    return field*x,field*y,field
@lru_cache(maxsize=5)
def wave_img(k,frame,width,glass=0.):
    """Native reflected-light layer. One state per exposed frame, registered across samples."""
    h=round(width*WATER/1920)
    x0,y0,clear,q,lam,phase=coords(k,width,h)
    a,b,c,d,e,g,i,j,m,p=phase
    u=2*pi*frame/420
    # Analytic wind and crosswind waves. The smaller crests move more quickly.
    v=1.75*np.sin(a+u)+.81*np.sin(b+u*2)
    v+=.43*np.sin(c-u*3)
    v+=.29*np.sin(d-u)
    y=e+np.cos(g+v*.54-u*2)
    wr=(np.sin(i+y+v+u)+np.cos(y*.86+p-v))*q
    ripple=(np.sin(v*.91+y*1.35+j)+.6*np.cos(v*.63+m)+v*.52)*q
    if k and 1913<=frame<2010:
        tx,ty,light=slope(frame-1913,wr.shape)
        wr+=tx*2.
        ripple+=ty*2.24
        lam=lam+.39*light
    xmap=cv.add(x0,cv.resize(wr*lerp(29.,9.,glass),(width,h),interpolation=cv.INTER_CUBIC))
    ymap=cv.add(y0,cv.resize(ripple*lerp(77.,16.,glass),(width,h),interpolation=cv.INTER_CUBIC))
    tex=vista(k).reflection
    reflected=cv.remap(tex,xmap,ymap,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    fl=cv.resize((lam+ripple*.08+glass*.12).clip(.05,.98),(width,h),interpolation=cv.INTER_CUBIC)
    alpha=np.clip(fl*255.,0,255).astype('uint8')
    alpha=cv.cvtColor(alpha,cv.COLOR_GRAY2RGB)
    rgb=cv.cvtColor(reflected,cv.COLOR_RGBA2RGB)
    cv.multiply(rgb,alpha,rgb,1./255)
    cv.add(rgb,cv.multiply(clear,cv.bitwise_not(alpha),scale=1./255),rgb)
    col=cv.cvtColor(rgb,cv.COLOR_RGB2RGBA)
    return pm(col)
@lru_cache(maxsize=2)
def points(night):
    rng=random.Random(479+night)
    u=rng.uniform
    q=[]
    for i in range(960):
        x=u(-448,1458)
        y=WATER*u(0,1)**1.27
        if night:k=rng.choice([0x2d99ff,0xa9d9ff,0x283cb6,0x090d30]) if y>97 else rng.choice([0xffaf3c,0xc3ebff,0xff653f])
        else:k=rng.choice([0xfef690,0xffac5e,0xffe98a]) if abs(x-648)<u(120,196) else rng.choice([0xa3f6e8,0x4ef1ff,0x18a5af,0x1955ab])
        q.append((x,y,k,u(1,21)*(.48+y*.0018),u(.54,2.4),u(0,2*pi),rng.choice([2,3,4,5])))
    return q
def waterline(c,k,f,raster=1920,glass=0.):
    shore=vista(k).h
    img=wave_img(k,int(floor(f+.5)),raster,round(glass,3))
    photo(c,img,-460,shore-.42,W,WATER+.42)
    phase=2*pi*f/420.
    with save(c):
        c.translate(0,shore)
        for x,y,col,w,h,u,n in points(k):
            a=.5+.5*cos(u+phase*n)
            if a<.26:continue
            v=sin(u-phase)
            d=a*(.8 if k else .71)
            px=x+v*5.3
            py=y+sin(u+phase*2)*(1.+y*.009)
            line(c,px,py,px+w*a,py,col,h*a,d)
            if h>2.3 and a>.55:
                haze(c,px,py,13,col,d*.69,6.8)
                line(c,px,py-2.8,px,py+2.8,col,.85,d*.86)
        if k and 1906<=f<1934:
            dt=f-1913.
            if dt<0:
                # The last few pixels of a falling bead. Its reflection touches the surface.
                a=smooth(-7.,-1.,dt)
                y=186+dt*9.54
                line(c,823.,y-6,823.,y,0xbfe9ff,1.82,.81*a)
                line(c,823.,372-y,823.,373-y,0x81d8ff,1.5,.4*a)
            for j in range(5):
                t=dt-j*.55
                d=t/(8.+1.9*j)
                if 0<=d<1.:
                    u=823.+(j-2.4)*t*.55
                    v=186.-(12.+j*1.8)*4*d*(1.-d)+(j%2-1.)*4*d
                    haze(c,u,v,13,0x8dc9ff,.5*(1.-d),7.)
                    oval(c,u,v,1.5,2.1,0xc0eaff,.88*(1.-d))
        photo(c,strip('water'),-460,0,W,WATER)
def architecture(c,k,f,energy=0.):
    if k:
        # Light sweeps the tension ring. Timing follows the incoming falling bass.
        with save(c):
            c.translate(497,429);c.rotate(-3.2)
            for i in [0,3,4,8,11,12]:
                a=i*pi/13
                x=-424*cos(a);y=-15-97*sin(a)-69
                bright=.2+.8*(.5+.5*cos(f*.036+i*.57))**4
                a=clamp(bright*.49+energy*.75)
                haze(c,x,y,145,0xa6e1ff,.52*a)
                haze(c,x,y,79,0xdbfbff,.92*a,21)
                haze(c,x,y-1,199,0xe3fcff,.79*a,2.4)
                box(c,x-11,y-4,22,6,0xf5ffff,a)
            x=348*cos(f*.012)
            y=-34+19*sin(f*.013)
            haze(c,x,y,177,0x54f7fb,.35+.21*energy,61)
            for i in range(20):
                ax=-362+37*i
                ay=202-48*(ax/379)**2
                b=(.5+.5*cos(f*.061-i*.34))**5
                haze(c,ax,ay,38,0xff804a,b*.42,16)
        for x,y in [(842,86),(-98,9),(1320,294)]:
            pulse=(.5+.5*cos(.081*f+x))**6
            dot(c,x,y,1.6,0xff3d1c,pulse)
            haze(c,x,y,15,0xff5d35,pulse*.8)
    else:
        t=.5+.5*cos(f*.025)
        haze(c,642,368,150,0xffffb9,.06+.05*t)
        for x in (-34,263,476,896):
            blink=.32+.5*(.5+.5*cos(.021*f+x))**6
            haze(c,x,430,54,0xffd792,.54*blink,24)
            haze(c,x,428,38,0xfff4dd,.45*blink,3.)
        haze(c,344,179,49,0xffcfad,.29*t,12)
        haze(c,344,179,27,0xffdf8a,.63*t,1.)
def scenery(c,k,f=0.,scale=None,x=960,horizon=614,energy=0.,raster=1920,animate=True,disc=None,reflection=None,railing=1.,glass=0.,land_only=False,railx=0.):
    """Draw a world around a constant waterline. The city base and water never drift."""
    if scale is None:scale=1.035 if k else 1.135
    if not animate:
        h=710 if k else 563
        z=scale
        photo(c,src('arena_wide.jpg' if k else 'pool_wide.jpg'),x-960*z,horizon-h*z,1920*z,1080*z)
        return
    v=vista(k)
    with save(c):
        c.translate(x,horizon)
        c.scale(scale,scale)
        c.translate(-500,-v.h)
        dx=(960.-x)*.41/scale
        if disc is not None:
            photo(c,v.clear,-460+dx,-51,W,v.h+51.5)
            tx,ty,rr,color=disc
            x0=(tx-x)/scale+500
            y0=(ty-horizon)/scale+v.h
            rr/=scale
            tint=mix(POOL.haze,ARENA.haze,color)
            colors=[mix(p,q,color) for p,q in zip(POOL.sun_color,ARENA.sun_color)]
            haze(c,x0,y0,rr*2.7,tint,.38)
            dot(c,x0,y0,rr,linear((x0,y0-rr),(x0,y0+rr),colors))
            haze(c,x0,y0+rr*.3,rr*1.38,0xffffbf,.35*(1.-color))
        else:
            photo(c,v.sky,-460+dx,0,W,v.h+.5)
        photo(c,v.city,-460,0,W,v.h+.5)
        architecture(c,k,f,energy)
        if land_only:return
        if reflection is None or k:waterline(c,k,f,raster,glass)
        else:
            if reflection<1:waterline(c,k,f,raster)
            if reflection>0:
                # The incoming reflection precedes the skyline, on the same shoreline.
                with save(c):
                    c.translate(0,v.h-710)
                    if reflection<1:
                        z=wave_img(1,int(floor(f+.5)),raster,glass)
                        photo(c,z,-460,710-.42,W,WATER+.42,reflection)
                    else:waterline(c,1,f,raster,glass)
        if not k and railing>0.:
            photo(c,v.rail,-460-dx*.81+railx,640,W,440,railing)
def shade(c,amount=1.,metadata=665):
    photo(c,strip('metadata'),0,metadata-286.,1920,1366.-metadata,amount)
    # A gentle local falloff centered on the title row rather than the whole scene.
    haze(c,734,metadata,479,0x00000a,.47*amount,161)
    haze(c,1292,metadata,236,0x00030c,.43*amount,140)
