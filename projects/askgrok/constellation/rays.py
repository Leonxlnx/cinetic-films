"""Optical detail carried by the actual moving connection between two replies.

Build the luminous crest, thinner strands and image-space light spread from the
same sampled world-space curve. Every wave converges on a real attachment point.
"""
from .space import *
from .exposure import bloom,screen

@dataclass(frozen=True)
class Ray:
    path:object
    q:float
    power:float
    width:float
    hero:bool=False

def normal(field):
    return field/np.maximum(np.linalg.norm(field,axis=1,keepdims=True),.00001)

def catch(v):
    u=np.clip(v,0.,1.)
    return (3.-2.*u)*u*u

def band(x,center,width):
    return np.exp(-.5*((x-center)/max(.00001,width))**2)

def interpolate_path(data,ts):
    k=np.clip(ts*(len(data)-1),0.,len(data)-1.)
    j=np.minimum(k.astype('int32'),len(data)-2)
    f=(k-j)[:,None]
    p0=data[np.maximum(j-1,0)]
    p1=data[j]
    p2=data[j+1]
    p3=data[np.minimum(j+2,len(data)-1)]
    return p1+.5*f*((p2-p0)+f*((2.*p0-5.*p1+4.*p2-p3)+f*(3.*(p1-p2)+p3-p0)))

@lru_cache(maxsize=256)
def triangles(count,bands):
    upper=np.arange((count-1)*bands).reshape(-1,bands)[:,:-1].ravel()
    lower=upper+bands
    return np.column_stack((upper,upper+1,lower,lower,upper+1,lower+1)).ravel().tolist()

@lru_cache(maxsize=32)
def section(profile):
    p=A([a for a,_,_ in profile])
    q=A([b for _,b,_ in profile],dtype='uint32')
    m=A([c for _,_,c in profile])
    return p,q,m

CENTER_PROFILE=(
 (-1.25,0x409FDE,0.),(-1.,0x4AD6FE,.71),(-.81,0xDFFFFF,.97),
 (-.70,0x8BFAFF,.74),(-.36,0x196C8D,.35),(.11,0x3CC6D1,.38),
 (.42,0xAAFBFF,.74),(.63,0xFCFFFF,1.),(.92,0xD0FFFF,.80),
 (1.21,0x53ECCD,0.))
LENS_PROFILE=(
 (-1.32,0x6CB7FF,0.),(-1.11,0x51BBFE,.24),(-1.,0x9FE8FF,.83),
 (-.94,0xFFFFFF,1.),(-.78,0xC5F6FF,.56),(-.52,0x4D89C5,.24),
 (-.39,0x2BB0D4,.56),(-.32,0x567BCC,.19),(-.03,0x2E6D92,.07),
 (.34,0x128683,.18),(.66,0x5EF7DD,.58),(.81,0xD5FFFF,.87),
 (.90,0xFFFFFF,1.),(.98,0x74FFE8,.75),(1.05,0x3CC6AC,.39),
 (1.25,0x3CC6AC,0.))
AQUA=((-1.,0x88FFFF,0.),(-.2,0x71FFE4,.95),(.3,0xB7FFFF,.96),(1.,0x69FFE5,0.))
PEARL=((-1.,0xD0FFFF,0.),(-.14,0xC5F8FF,.91),(.25,0xFFFFFF,1.),(1.,0xD0FFFF,0.))
BLUE=((-1.,0x50F0F6,0.),(-.25,0x46AEFF,.93),(.18,0xB2E6FF,.96),(1.,0x58C2FF,0.))

def render_strip(pg,xy,width,alpha,profile):
    """Make one antialiased cross-section mesh with no internal segment caps."""
    if len(xy)<2 or float(np.max(alpha))<.003:return
    off,tint,level=section(profile)
    tang=normal(np.gradient(xy,axis=0))
    n=np.column_stack((-tang[:,1],tang[:,0]))
    span=np.maximum(width,.85/pg.rate)
    brightness=alpha*np.minimum(1.,width/span)
    coords=xy[:,None,:]+n[:,None,:]*(span[:,None]*off[None,:])[:,:,None]
    rgb=(np.rint(np.clip(brightness[:,None]*level[None,:],0.,1.)*255.).astype('uint32')<<24)|tint[None,:]
    verts=sk.Vertices.MakeCopy(sk.Vertices.VertexMode.kTriangles_VertexMode,
        [tuple(p) for p in coords.reshape(-1,2).tolist()],None,rgb.ravel().tolist(),
        triangles(len(xy),len(profile)))
    paint=sk.Paint(AntiAlias=True,Color=0xFFFFFFFF)
    paint.setBlendMode(sk.BlendMode.kScreen)
    pg.canvas.drawVertices(verts,paint)

def visible_parts(xyz):
    # Clip only well beyond frame, retaining a neighbor for a continuous edge.
    good=(xyz[:,2]>NEAR)&(xyz[:,0]>-250.)&(xyz[:,0]<2170.)&(xyz[:,1]>-250.)&(xyz[:,1]<1330.)
    mask=np.flatnonzero(good)
    if not len(mask):return ()
    starts=np.flatnonzero(np.diff(mask)>1)+1
    return [slice(int(a[0]),int(a[-1]+1)) for a in np.split(mask,starts) if len(a)>1]

def glow_point(pg,x,y,radius,hue,alpha,xscale=1.,yscale=1.):
    if alpha<.004 or radius<=0.:return
    with pg.group(x,y):
        pg.canvas.scale(xscale,yscale)
        shader=sk.GradientShader.MakeRadial((0.,0.),radius,
            [tone(hue,s*alpha) for s in (1.,.61,.24,.076,0.)],[0.,.11,.29,.58,1.])
        paint=sk.Paint(AntiAlias=True,Shader=shader,BlendMode=sk.BlendMode.kScreen)
        pg.canvas.drawCircle(0.,0.,radius,paint)

def frame_axes(path):
    tang=normal(np.gradient(path,axis=0))
    axis=normal(np.cross(tang,A([.06,-.12,1.])))
    cross=normal(np.cross(tang,axis))
    return tang,axis,cross

class DrawnRay:
    def __init__(self,t,ray):
        self.t,self.ray=t,ray
        self.cam=camera(t)
        self.active=False
        if ray.q<=0. or ray.power<.003 or ray.q>=1.68:return
        a=max(0.,ray.q-.69)
        b=min(1.,ray.q)
        if b-a<.0005:return
        sample=round(465.*(b-a)) if ray.hero else min(231,round(len(ray.path)*(b-a)*2.))
        self.ts=np.linspace(a,b,max(16,sample))
        self.tail=ray.q-self.ts
        self.world=interpolate_path(ray.path,self.ts)
        self.pixels=self.cam.pixels(self.world)
        self.parts=visible_parts(self.pixels)
        if not len(self.parts):return
        self.active=True
        self.width=ray.width*(.54+.62*band(self.tail,.065,.114))
        self.distance=np.maximum(241.,self.pixels[:,2])
        self.magnification=F/self.distance
        limit=.675-.215*smooth(t,843.,895.)*(1.-smooth(t,930.,958.))
        self.opacity=(.40+.60*band(self.tail,.016,.119))*catch((limit-self.tail)/.205)*ray.power
        self.opacity*=catch((self.pixels[:,2]-NEAR)/200.)
        self.opacity*=catch((self.ts+.001)/.043)
        self.opacity*=catch((.009+self.tail)/.014)
        self.diam=self.width*self.magnification*(.10+.90*catch(self.tail/.021))
        self.hot=(1.-smooth(ray.q,1.,1.08))*ray.power*smooth(ray.q,0.,.09)
        self.point=self.pixels[-1]
    def strip(self,pg,xyz,w,level,profile):
        for sl in visible_parts(xyz):
            render_strip(pg,xyz[sl,:2],w[sl],level[sl],profile)
    def glow(self,pg):
        if not self.active:return
        for sl in self.parts:
            xy=self.pixels[sl,:2]
            width=self.diam[sl]
            alpha=self.opacity[sl]
            strength=.275 if self.ray.hero else .84
            render_strip(pg,xy,3.*width,alpha*.67*strength,BLUE)
            render_strip(pg,xy,1.51*width,alpha*.64*strength,AQUA)
    def render(self,pg):
        if not self.active:return
        ray=self.ray
        _,binormal,other=frame_axes(self.world)
        strong=1. if ray.hero else .65
        distance=self.tail
        arc=self.ts
        opening=catch(distance/.09)*catch((1.-arc)/.21)*catch(arc/.19)
        hot=band(distance,.076,.148)
        bed=(.55+.45*hot)*self.opacity
        z=self.pixels[:,2]
        detail=1.-.65*catch((self.cam.blur(z)-7.)/18.)
        r=self.width
        # The reveal has a finite clear aperture. Shape each side using depth and
        # longitudinal phase so the two ends never uncouple from the UI.
        branches=tuple(range(-8,9)) if ray.hero else (-3,-2,-1,1,2,3)
        for i in branches:
            if not i:continue
            u=abs(i)
            side=1. if i>0 else -1.
            radius=r*opening*(.65+(1.35 if ray.hero else .89)*u)
            phi=side*.37*u+.72*arc*math.pi+distance*6.28+.58*np.sin(arc*6.+u*.88)
            wave=np.cos(phi)*side
            forward=.68*np.sin(phi)
            if ray.hero:
                # Color and visibility travel around the bundle in the view,
                # creating a brief edge reflection at each change of orientation.
                phi=i*2.39996323+arc*4.85+distance*6.46+.33*np.sin(5.5*arc+i)
                wave=np.cos(phi)
                forward=np.sin(phi)
                radius=r*opening*(1.9+.85*u)
            offset=binormal*wave[:,None]+other*forward[:,None]
            xyz=self.cam.pixels(self.world+offset*radius[:,None])
            profile=(BLUE,AQUA,PEARL)[(i+5)%3]
            width=(.141 if u<3 else .085)*self.diam*(1.+.13*np.cos(phi))
            flash=.62+.38*(.5+.5*np.cos(arc*51.+i*.72-self.t*.19))**7
            alpha=bed*flash*detail*(1.-.054*u)*strong
            if ray.hero:alpha*=.82
            self.strip(pg,xyz,width,alpha,profile)
        # A continuous core and a much narrower reflection on its leading edge.
        if ray.hero:
            self.strip(pg,self.pixels,self.diam*1.39,self.opacity*.94,LENS_PROFILE)
        else:self.strip(pg,self.pixels,self.diam*.71,self.opacity,CENTER_PROFILE)
        spot=.66*band(distance,.025,.048)+.34*band(distance,.135,.049)
        if ray.hero:
            from .fibers import reflections
            reflections(self,pg)
        else:self.strip(pg,self.pixels,self.diam*.19,self.opacity*spot,PEARL)
        x,y,d=self.point
        if d>NEAR and -200.<x<2120. and -200.<y<1280.:
            surge=1. if ray.hero else .85
            halo=max(24.,min(180.,15.*float(np.max(self.diam[-9:]))))
            glow_point(pg,x,y,halo,0x53FDD9,self.hot*.37*surge,1.16,1.)
            glow_point(pg,x,y,halo*.47,0xD9FFFF,self.hot*.46*surge)
            glow_point(pg,x,y,halo*.16,0xFFFFFF,self.hot*.83*surge)

def lightmap(pg,rays):
    active=[r for r in rays if r.active]
    if not active:return
    low=Page(rate=.25,back=0)
    for r in active:r.glow(low)
    bloom(pg,low,[(1.3,.96),(4.1,1.45),(12.2,1.87),(27.,1.0)],.85)

def draw_rays(pg,t,descriptions):
    rays=[DrawnRay(t,r) for r in descriptions]
    lightmap(pg,rays)
    for spec in rays:spec.render(pg)

def flare(pg,x,y,amount,scale=1.):
    """Image-space glare from an actual bright edge, kept behind the sender."""
    if amount<.002:return
    r=scale
    low=Page(rate=min(pg.rate,.25),back=0)
    for radius,level,cold,xs,ys in [
        (705.,.19,0x3497C5,1.17,.82),(426.,.32,0x2BF4C5,.93,.95),
        (184.,.64,0x83FFFF,1.08,1.08),(86.,.82,0xF5FFFF,1.,1.),
        (463.,.34,0x4AB7FF,1.28,.032),(280.,.61,0xA1FFF4,1.07,.011),
        (106.,.89,0xEEFFFF,1.24,.021)]:
        glow_point(pg if ys<.08 else low,x,y,radius*r,cold,amount*level,xs,ys)
    screen(pg,low.ready())
