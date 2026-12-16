"""Small OpenGL studio with dynamic shadowing and deterministic exposure."""
from paths import *
from math import *
from dataclasses import dataclass
import moderngl as gl
import skia as sk
from geometry import *
from clockwork import soft

VERT='''#version 430
out vec2 uv;
void main(){
 vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 uv=v;gl_Position=vec4(2.*v-1.,0.,1.);
}'''

DUST_MASK='''#version 430
void main(){
 vec2 d=(gl_PointCoord*2.-1.)*1.12;
 if(dot(d,d)>.91) discard;
}'''

def unit(a):
    a=np.asarray(a,'f')
    return a/max(np.linalg.norm(a),1.e-6)
def transform(pos=(0,0,0),rot=I,scale=1.):
    m=np.eye(4,dtype='f')
    m[:3,:3]=rot*scale
    m[:3,3]=pos
    return m
def look(pos,tar,roll=0,up=(0,0,1)):
    pos=np.array(pos,'f');tar=np.array(tar,'f')
    z=unit(pos-tar)
    x=unit(np.cross(up,z)); y=np.cross(z,x)
    axes=az(-roll)@np.array([x,y,z],'f')
    v=np.eye(4,dtype='f');v[:3,:3]=axes;v[:3,3]=-axes@pos
    return v
def projection(fov,ratio=16/9,n=.025,f=80):
    s=1./tan(radians(fov)*.5)
    return np.array([[s,0,0,0],[0,s*ratio,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1.,0]],'f')
def ortho(width,n=.2,f=11.):
    return np.array([[2/width,0,0,0],[0,2/width,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]],'f')
def matrix(m):return np.array(m,'f').T.tobytes()
def setvalues(program,values):
    for k,v in values.items():
        name='u_'+k
        if name in program:
            if isinstance(v,np.ndarray) and v.ndim==2:program[name].write(matrix(v))
            else:program[name].value=v

@dataclass
class Camera:
    pos: tuple=(0,-2.14,.91)
    aim: tuple=(0,0,.1)
    roll: float=0
    fov: float=39.
    iris: float=.049
    focus: float=0
    def lens(self):
        v=look(self.pos,self.aim,radians(self.roll))
        p=projection(self.fov)
        focus=self.focus or np.linalg.norm(np.subtract(self.aim,self.pos))
        return dict(cam=p@v,eye=self.pos,right=tuple(v[0,:3]),up=tuple(v[1,:3]),iris=self.iris,stop=focus)

@dataclass
class Exposure:
    gain:float=1.
    vignet:float=.52
    grain:float=2.2
    dimmer:float=1.
    background:tuple=(.0021,.0022,.0027,0)
    key:tuple=(-.76,.54,.79)
    target:tuple=(.0,.0,.0)
    extent:float=2.7
    flash:tuple=(.0,.0,.0)
    flat:float=0.
    profile:int=0
    def light(self):
        span=max(4.,self.extent*1.04)
        position=unit(self.key)*span+self.target
        return dict(light=ortho(self.extent,.15,span*2.+3.)@look(position,self.target),key=self.key,dimmer=self.dimmer,flash=self.flash,flat=self.flat,extent=self.extent,profile=self.profile)
@dataclass
class Sounding:
    hit:float=.051
    power:float=1.
    rise:float=.146
    gold:float=0.
    twist:float=0.
    b:float=0.
    dust:float=1.
    ink:tuple=(1.,.454,.008)
    harmonic:float=.0
    boost:float=.0
    compression:float=.0
@dataclass
class Item:
    name:str='head'
    obj:object=None
    ink:object=None
    shadow:bool=True
    count:int=0
    match:tuple=None

def destination(seed):
    """Sort transport by polar angle and then by radius, conserving density.
    The final locations exactly sample refs/mark.svg (45 by 21 viewBox).
    """
    s=np.floor(seed[:,4]*8)
    x=np.where(s<4,6*s+3*seed[:,1],24+21*seed[:,2])-22.5
    y=np.where(s<4,21*seed[:,2],6*(s-4)+3*seed[:,1])-10.5
    xy=np.stack((x,y),axis=1)*.0295
    start=np.argsort(seed[:,0]).reshape(328,500)
    r=np.argsort(np.take(seed[:,1],start),axis=1)
    start=np.take_along_axis(start,r,axis=1)
    end=np.argsort(np.arctan2(y,x)%(2*pi)).reshape(328,500)
    r=np.argsort(np.take(x*x+y*y,end),axis=1)
    end=np.take_along_axis(end,r,axis=1)
    coords=np.empty_like(xy)
    coords[start]=xy[end]
    return coords.astype('f')

class Studio:
    def __init__(self,width=960,quality=0):
        self.w=w=width;self.h=h=width*9//16
        self.q=quality
        ctx=self.ctx=gl.create_standalone_context(require=430)
        print(w,h,ctx.info['GL_RENDERER'],flush=True)
        self.flag=ctx.buffer(data=bytes(4))
        self.flag.bind_to_storage_buffer(1)
        def sh(name):
            return source(name).replace('#include stage',source('stage.glsl')).replace('#include bank',source('bank.glsl'))
        self.main=ctx.program(vertex_shader=sh('machinery.vert'),fragment_shader=sh('machinery.frag'))
        self.shad=ctx.program(vertex_shader=sh('machinery.vert'),fragment_shader='#version 430\nvoid main(){}')
        self.particles=ctx.program(vertex_shader=sh('sand.vert'),fragment_shader=sh('sand.frag'))
        self.cast=ctx.program(vertex_shader=sh('sand.vert'),fragment_shader=DUST_MASK)
        self.particles['u_shadow']=1
        self.lens=ctx.program(vertex_shader=VERT,fragment_shader=sh('lens.frag'))
        self.output=ctx.program(vertex_shader=VERT,fragment_shader=sh('print.frag'))
        self.iris=ctx.vertex_array(self.lens,[])
        self.print=ctx.vertex_array(self.output,[])
        self.mesh={}
        self.factories={'head':drumhead,'hoop':hoop,'beater':striker,'coil':solenoid}
        rng=np.random.default_rng(140615)
        grain=rng.random((164000,8),dtype='f')
        self.seeds=ctx.buffer(grain)
        self.final=ctx.buffer(destination(grain))
        bindings=[(self.seeds,'4f 4f','seed','aux'),(self.final,'2f','landing')]
        self.dust=ctx.vertex_array(self.particles,bindings)
        self.mask=ctx.vertex_array(self.cast,bindings)
        self.noise=ctx.texture((1024,1024),3,rng.integers(0,256,(1024,1024,3),dtype='u1'))
        self.noise.build_mipmaps();self.noise.anisotropy=4.
        map_res=2048 if quality else 1024
        self.shadow=ctx.depth_texture((map_res,map_res))
        self.shadow.repeat_x=self.shadow.repeat_y=False
        self.shadow.compare_func='<='
        self.shadow.filter=(gl.LINEAR,gl.LINEAR)
        self.light_pass=ctx.framebuffer([],self.shadow)
        def target(dtype='f2',depth=False):
            tex=ctx.texture((w,h),4,dtype=dtype)
            tex.repeat_x=tex.repeat_y=False
            return tex,ctx.framebuffer([tex],ctx.depth_renderbuffer((w,h)) if depth else None)
        self.stage,self.raw=target(depth=True)
        self.image,self.linear=target()
        self.out,self.screen=target('f1')
        self.overlay,self.ui=target('f1')
        self.main['u_noise']=0
        self.main['u_shadow']=1
        self.lens['studio']=2
        self.output['image']=3
        self.output['art']=4
        self.main['u_soft']=2.05 if quality else 1.13
        self.lens['u_tap']=24. if quality else 8.
        self.lens['u_gate']=(w,h)
        self.ui_data=np.zeros((h,w,4),'u1')
        info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.ui_data,w*4)
        self.c=self.surface.getCanvas()
        self.c.scale(w/1920,w/1920)
        self.ctx.blend_func=gl.ONE,gl.ONE
        self.identity=transform()
        self.last=Exposure()
    def dustlight(self,items,directions,glint):
        for obj in items:
            if obj.name!='dust' or not obj.shadow:continue
            self.ctx.enable(gl.PROGRAM_POINT_SIZE)
            height=self.shadow.size[0]
            args={**directions,'cam':glint['light'],'pixel':2.*height/glint['extent'],'shift':(0.,0.)}
            setvalues(self.cast,args)
            self.cast['u_obj'].write(matrix(obj.obj if obj.obj is not None else self.identity))
            self.mask.render(mode=gl.POINTS,vertices=obj.count or 108000)
            self.ctx.disable(gl.PROGRAM_POINT_SIZE)
    def load(self,name):
        if name in self.mesh:return
        m=self.factories[name](self.q)
        v,i=m.data()
        geom=self.ctx.buffer(v);index=self.ctx.buffer(i)
        solid=self.ctx.vertex_array(self.main,[(geom,'3f 3f 2f','position','normal','data')],index)
        depth=self.ctx.vertex_array(self.shad,[(geom,'3f 12x 2f','position','data')],index)
        self.mesh[name]=(solid,depth,geom,index)
    def start(self):
        guard.budget(ROOT)
        self.linear.use()
        self.linear.clear(0,0,0,0)
        self.c.clear(0)
    def sub(self,camera,exposure,sounding,items,weight=1.,jitter=(0,0)):
        ctx=self.ctx
        self.last=exposure
        glint=exposure.light()
        directions=camera.lens()
        directions.update(glint)
        directions.update(vars(sounding))
        directions['pixel']=self.w/tan(radians(camera.fov)*.5)
        directions['shift']=(jitter[0]*2/self.w,jitter[1]*2/self.h)
        for obj in items:
            if obj.name!='dust':self.load(obj.name)
        ctx.enable(gl.DEPTH_TEST)
        ctx.depth_func='<='
        self.light_pass.use();self.light_pass.clear(depth=1.)
        setvalues(self.shad,{**vars(sounding),'cam':glint['light'],'shift':(0,0)})
        for obj in items:
            if not obj.shadow or obj.name=='dust':continue
            self.shad['u_obj'].write(matrix(obj.obj if obj.obj is not None else self.identity))
            self.mesh[obj.name][1].render()
        self.dustlight(items,directions,glint)
        self.noise.use(0);self.shadow.use(1)
        self.raw.use();self.raw.clear(*exposure.background,depth=1.)
        setvalues(self.main,directions)
        for obj in items:
            if obj.name=='dust':continue
            self.main['u_obj'].write(matrix(obj.obj if obj.obj is not None else self.identity))
            self.main['u_ink'].value=sounding.ink if obj.ink is None else obj.ink
            if obj.match is not None:self.main['u_match'].value=obj.match
            self.mesh[obj.name][0].render()
        for obj in items:
            if obj.name!='dust':continue
            ctx.enable(gl.PROGRAM_POINT_SIZE)
            setvalues(self.particles,directions)
            self.particles['u_obj'].write(matrix(obj.obj if obj.obj is not None else self.identity))
            self.dust.render(mode=gl.POINTS,vertices=obj.count or 108000)
            ctx.disable(gl.PROGRAM_POINT_SIZE)
        ctx.disable(gl.DEPTH_TEST)
        self.stage.build_mipmaps(max_level=min(7,int(log2(self.h))))
        self.stage.use(2)
        self.linear.use()
        if 'u_azimuth' in self.lens:
            self.lens['u_azimuth']=jitter[1]*.924+jitter[0]*.183
        self.lens['u_weight']=weight
        self.lens['u_vignette']=exposure.vignet
        self.lens['u_flat']=exposure.flat
        ctx.enable(gl.BLEND)
        self.iris.render(vertices=3)
        ctx.disable(gl.BLEND)
    def finish(self,clock=0):
        self.image.use(3)
        self.overlay.write(self.ui_data);self.overlay.use(4)
        self.screen.use()
        self.output['u_gain']=self.last.gain
        self.output['u_time']=clock
        self.output['u_grain']=self.last.grain
        self.print.render(vertices=3)
        picture=self.screen.read(components=3,alignment=1)
        self.ctx.memory_barrier(gl.BUFFER_UPDATE_BARRIER_BIT)
        if self.flag.read()!=bytes(4):raise FloatingPointError(f'Bad lens sample at {clock}.')
        return picture
    def still(self,data,path):
        frame=np.frombuffer(data,'u1').reshape(self.h,self.w,3)
        cv.imwrite(str(path),cv.cvtColor(frame,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96] if str(path).lower().endswith('.jpg') else [])

def kit(s,mallet=True,count=104000):
    scene=[Item('head'),Item('hoop')]
    if mallet:
        wave=.011*sin(s.hit*94.+.6)*exp(-max(s.hit,0.)*14.)*soft(s.hit,-.02,.022)
        # Lower the collar as the felt yields. The vertex shader pushes
        # the contact patch back to the exact plane of the flexing skin.
        s.compression=s.power*soft(s.hit,-.006,.001)*(1.-soft(s.rise,.0,.064))*exp(-(s.hit/.024)**2)
        height=s.rise-.002+s.power*(wave-.042*exp(-(s.hit/.035)**2)*soft(s.hit,-.012,.003))
        height-=.021*s.compression
        scene.extend([Item('beater',transform((0,0,height))),Item('coil',transform((0,0,.601)))])
    if count:scene.append(Item('dust',count=count))
    return scene

