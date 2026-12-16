"""A three-sided, flexible shutter. Each face carries part of a moving print."""
from stage import *
from PIL import Image,ImageFont,ImageDraw
from dataclasses import dataclass
from functools import lru_cache
from math import tan

PAPER=32./9.
BANDS=13

def face_mask(label,family,width=.82,height=.67,stroke=0):
    # Trim to the ink and place in the same gate as the moving photograph.
    f=ImageFont.truetype(str(A/f'{family}.ttf' if (A/f'{family}.ttf').exists() else PROJECTS/'assets'/f'{family}.ttf'),520)
    left,top,right,bottom=f.getbbox(label)
    w=right-left+64;h=bottom-top+64
    raster=Image.new('L',(w,h))
    ImageDraw.Draw(raster).text((32-left,32-top),label,font=f,stroke_width=stroke,stroke_fill=255,fill=255)
    raster=raster.crop(raster.getbbox())
    W,H=2304,1296
    factor=min(W*width/raster.width,H*height/raster.height)
    target=round(raster.width*factor),round(raster.height*factor)
    image=Image.new('L',(W,H))
    printline=raster.resize(target,Image.Resampling.LANCZOS)
    image.paste(printline,((W-target[0])//2,(H-target[1])//2))
    return np.asarray(image).copy()

FACES=[('How do you','Anton',.79,.52,0),('catch','Shrikhand',.72,.59,0),('a song','Anton',.79,.68,0),
        ('before it','Display',.49,.28,12),('slips','Shrikhand',.71,.64,0),('away?','Anton',.76,.70,0)]
def atlas(g):
    images=np.stack([face_mask(*spec) for spec in FACES])
    d,h,w=images.shape
    tex=g.texture_array((w,h,d),1,images)
    tex.repeat_x=False;tex.repeat_y=False
    tex.build_mipmaps()
    return tex

def slat(g):
    rows=88
    # Interpolate each bevel around the corners instead of lighting an
    # optical edge as a solid flat stripe.
    ring=np.array([[-.5,.2886751],[.5,.2886751],[0.,-.5773502]])
    data=[];tri=[]
    for i,origin in enumerate(ring):
        limit=ring[(i+1)%3]
        delta=limit-origin
        normal=np.array([-delta[1],delta[0]])
        offsets=[0.,.0045,.011,.021,.5,.979,.989,.9955,1.]
        for k,r in enumerate(offsets):
            p=origin+delta*r
            bevel=max(0.,1.-min(r,1.-r)/.021)
            p-=normal*(bevel**2*.008)
            n=normal+delta*bevel*(1. if r>.5 else -1.)*.85
            start=len(data)
            for j in range(rows):
                y=2.*j/(rows-1.)-1.
                data.append([p[0],y,p[1],*n,r,i])
                if j>0 and k>0:
                    a=start+j
                    tri.extend([a-rows-1,a-1,a,a-rows-1,a,a-rows])
    return g.buffer(np.asarray(data,'f')),g.buffer(np.asarray(tri,'i'))
def arc(b,at,duration):
    x=clip((b-at)/duration)
    return 1.-(1.-x)**3.6
def gauss(b,mean,sigma):return math.exp(-((b-mean)/sigma)**2)
def knots(b,events):
    x,val=events[0]
    for end,v in events[1:]:
        if b<=end:return mix(val,v,soft(b,x,end))
        x,val=end,v
    return val
def hold(b,a,z):
    return soft(b,a,a+.18)*soft(b,z,z-.18)
def cardframe(b):
    def source(name,start,end,start_b,end_b):
        p=clip((b-start_b)/(end_b-start_b))
        return name,mix(start,end,p)
    return (source('spray',123.,162.,-.24,3.55),
            source('beam',235.,267.,1.24,5.72),
            source('sun',587.,622.,3.87,8.48))
@dataclass
class Print:
    b:float
    camera:tuple
    aim:tuple
    lens:float
    roll:float
    faces:tuple
    atmosphere:float
    spread:float
    volume:float
    phase:int=0
def layout(b,n=BANDS):
    # The sign extends beyond the lens. During the exchange it opens like shutters.
    start=1.-ease(b,-.47,.85)
    off=gauss(b,2.095,.43)
    new=gauss(b,4.52,.62)
    lift=gauss(b,6.77,.68)
    breakaway=ease(b,6.19,7.88)
    cam=(1.03*start-.52*off+.38*new,
          -.38*start+.29*new-.15*lift,
          3.01-1.42*start-.37*off-.31*new-2.78*breakaway+.11*sin(b*1.92))
    aim=(.09*start+.0*off,.03*sin(3*b),0.)
    roll=-14.*start+8.*off-6.*new+28.*breakaway
    return Print(b,cam,aim,60.+6.2*start,roll,cardframe(b),soft(b,1.7,2.85),
                   .42*off+.37*new+.38*start,.65*off+new*.79+start,0)
def state(b,n=BANDS):
    values=[]
    for j in range(-9,n+9):
        x=(j+.5)/n-.5
        d=x*2.
        start=1.-ease(b,-.56+x*.79,.94+x*.43)
        turn=soft(b,1.62+x*.96,2.52+x*.96)
        second=ease(b,3.79-x*.81,5.06-x*.81)
        first=gauss(b,2.05+x*.96,.39)
        flip=gauss(b,4.48-x*.81,.49)
        breakaway=ease(b,6.44-.51*x,7.86-.43*x)
        pulse=gauss(b,3.,.136)*.52+gauss(b,5.5,.24)*.51
        angle=1.46*start-turn*2.*pi/3.-second*2.*pi/3.
        angle+=first*.17*sin(5.*d+.64)+flip*.21*cos(d*4.6-.41)
        angle+=breakaway*1.78
        arcwave=sin(5.*d+1.86*b)*.18
        offset=-(first*.075+flip*.076)*d
        lift=(first*.13-flip*.32)*cos(d*2.7)+.09*pulse*sin(d*3.1)
        lift+=breakaway*(.88*sin(d*2.4)-.52)
        depth=first*.37*cos(d*3.73)+flip*.38*sin(d*3.14)+pulse*.064*(1.-d*d)
        depth+=start*.72*sin(d*1.41)-breakaway*.65*d*d
        bend=(first*.24-flip*.39)*cos(d*2.1)+start*.49
        twist=(first*.6+flip*.72+start*.83)*sin(d*1.86+.92)+breakaway*1.47
        values.append([d*.5,angle,twist,offset,lift,depth,bend,breakaway])
    return np.asarray(values,'f')

class Strip:
    def __init__(self,g,width):
        self.g=g
        self.width=min(1920,max(960,width))
        self.h=self.width*9//16
        self.pool=[self.create() for j in range(6)]
        self.keys=[None]*6
    def create(self):
        tex=self.g.texture((self.width,self.h),3)
        tex.repeat_x=False;tex.repeat_y=False
        return tex
    def bind(self,tabs):
        mixs=[]
        for i,(folder,v) in enumerate(tabs):
            k=int(v)
            a=v-k
            mixs.append(a)
            ids=(k,k+1)
            for j,idx in enumerate(ids):
                slot=i*2+(idx%2)
                tex=self.pool[slot]
                if self.keys[slot]!=(folder,idx):
                    path=C/folder/f'{idx}.jpg'
                    flags=cv.IMREAD_REDUCED_COLOR_2 if self.width==960 else cv.IMREAD_COLOR
                    x=cv.imread(str(path),flags)
                    if x is None:raise FileNotFoundError(path)
                    if x.shape[:2]!=(self.h,self.width):
                        x=cv.resize(x,(self.width,self.h),interpolation=cv.INTER_AREA)
                    tex.write(np.ascontiguousarray(x[:,:,::-1]))
                    tex.build_mipmaps()
                    self.keys[slot]=(folder,idx)
                tex.use(4+i*2+j)
        return tuple(mixs)
class Sheet:
    def __init__(self,studio):
        g=studio.g
        self.s=studio;self.g=g
        prefix=studio.common
        slit=g.program(vertex_shader=prefix.replace('#version 430','#version 430\n#define VERTEX')+source('shutter.vert'),
            fragment_shader=prefix+source('shutter.frag'))
        self.vbo,self.ibo=slat(g)
        self.stream=g.buffer(reserve=180*8*4,dynamic=True)
        self.slit=slit,g.vertex_array(slit,[(self.vbo,'3f 2f 2f','p','n','uv'),
                        (self.stream,'4f 4f/i','band','motion')],self.ibo)
        self.base=studio.screen('paper.frag',common=True)
        self.words=atlas(g)
        self.strip=Strip(g,studio.w)
        setup(slit,clouds=0,fields=1,ink=2,imageA=4,nextA=5,imageB=6,nextB=7,imageC=8,nextC=9)
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=layout,schedule=state,reveal=None):
        s=self.s;g=self.g
        shot=plan(b)
        s.base.use();s.base.clear(.012,.14,.82,1.,depth=1.)
        if reveal:
            reveal.sample(b,jitter,out=s.base)
        s.clouds.use(0);s.fields.use(1);self.words.use(2)
        fractions=self.strip.bind(shot.faces)
        info=dict(size=(s.w,s.h),shift=(jitter[0]*2./s.w,jitter[1]*2./s.h),
                  stage=look(shot.camera,shot.aim,shot.roll),eye=shot.camera,
                  lens=1./tan(radians(.5*shot.lens)),sec=b*BEAT,warmth=shot.atmosphere,
                  light=tuple(unit([-.51,.54,.93])),progress=b,volume=shot.volume,
                  spread=shot.spread,portion=fractions,phase=shot.phase)
        g.disable(gl.BLEND|gl.DEPTH_TEST|gl.CULL_FACE)
        if not reveal:
            setup(self.base[0],**info)
            self.base[1].render(vertices=3)
        g.enable(gl.DEPTH_TEST)
        slats=schedule(b)
        self.stream.write(slats)
        setup(self.slit[0],**info,bands=float(BANDS))
        self.slit[1].render(instances=len(slats))
        g.disable(gl.DEPTH_TEST)
        g.enable(gl.BLEND)
        g.blend_func=gl.ONE,gl.ONE
        s.blend.use();s.play.use(0)
        setup(s.add[0],frame=0,weight=weight)
        s.add[1].render(vertices=3)
        g.disable(gl.BLEND)
        s.gain=1.

