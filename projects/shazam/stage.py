from paths import *
import math,moderngl as gl
from dataclasses import dataclass
from math import sin,cos,pi,radians
import forms
def oriented(v):
    x,y,z=map(radians,v)
    X=np.array([[1.,0.,0.],[0.,cos(x),-sin(x)],[0.,sin(x),cos(x)]])
    Y=np.array([[cos(y),0.,sin(y)],[0.,1.,0.],[-sin(y),0.,cos(y)]])
    Z=np.array([[cos(z),-sin(z),0.],[sin(z),cos(z),0.],[0.,0.,1.]])
    return Z@Y@X
def unit(u):
    v=np.asarray(u,'d')
    return v/max(np.linalg.norm(v),1.e-10)
def look(pos,aim,roll=0.):
    b=unit(np.array(pos)-aim)
    side=unit(np.cross([0.,1.,0.],b))
    up=np.cross(b,side)
    stage=np.stack([side,up,b],axis=1)
    return stage@oriented([0.,0.,roll])
@dataclass
class Glyph:
    atom:int
    pos:tuple
    angle:tuple=(0.,0.,0.)
    size:tuple=(1.,1.,1.)
    stress:float=0.
@dataclass
class Scene:
    sec:float
    warmth:float
    pos:tuple
    target:tuple
    fov:float
    glyphs:list
    roll:float=0.
    breaker:float=0.
    splash:float=0.
    shade:float=1.
    frost:float=.77
    gain:float=1.
    light:tuple=(-.52,.40,-.74)
    spray:tuple=()
    feet:tuple=()
    streak:float=0.
    drops:tuple=()
def mesh(g,nx=224,ny=276):
    x,y=np.meshgrid(np.linspace(-1.,1.,nx),np.linspace(0.,1.,ny))
    uv=np.stack([x,y],axis=-1).astype('f')
    first=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()
    ids=first[:,None]+np.array([0,1,nx,nx,1,nx+1])
    return g.buffer(uv),g.buffer(ids.astype('i'))
def setup(program,**values):
    for k,v in values.items():
        if k not in program:continue
        if isinstance(v,np.ndarray):
            program[k].write(np.ascontiguousarray(v.T,dtype='f'))
        else:program[k].value=v
def target(g,w,h,format='f2',depth=True):
    tex=g.texture((w,h),4,dtype=format)
    tex.repeat_x=False;tex.repeat_y=False
    fb=g.framebuffer([tex],g.depth_renderbuffer((w,h)) if depth else None)
    return tex,fb
def raw(g,pixels):
    h,w,c=pixels.shape
    tex=g.texture((w,h),c,pixels,dtype='f2' if pixels.dtype==np.float16 else 'f1')
    tex.build_mipmaps()
    return tex
CORNERS=(np.array(np.meshgrid([-1.,1.],[-1.,1.],[-1.,1.])).reshape(3,-1))
class Studio:
    def __init__(self,width=960,square=False):
        self.w=width;self.h=height=width if square else width*9//16
        self.g=g=gl.create_standalone_context(require=430)
        print(width,height,g.info['GL_RENDERER'],flush=True)
        self.width=width
        self.play,self.base=target(g,width,height)
        self.average,self.blend=target(g,width,height,depth=False)
        self.mirror,self.reverse=target(g,width//2,height//2)
        self.behind,self.distort=target(g,width,height,depth=False)
        self.printout,self.out=target(g,width,height,'f1',False)
        self.passes={}
        self.common='#version 430\n'+source('studio.glsl')+'\n'
        if square:
            self.common=self.common.replace('16./9.','1.').replace('9./16.','1.')
        self.vbo,self.ibo=mesh(g)
        splash=g.program(vertex_shader=self.common.replace('#version 430','#version 430\n#define VERTEX')+source('splash.vert'),fragment_shader=self.common+source('splash.frag'))
        self.stream=g.buffer(reserve=2048*7*4,dynamic=True)
        self.splash=splash,g.vertex_array(splash,[(self.stream,'4f 3f/i','sphere','lean')])
        self.sky=self.screen('sky.frag',common=True)
        self.sign=self.screen('sign.frag',common=True)
        sea=g.program(vertex_shader=self.common.replace('#version 430','#version 430\n#define VERTEX')+source('sea.vert'),fragment_shader=self.common+source('sea.frag'))
        self.sea=sea,g.vertex_array(sea,[(self.vbo,'2f','uv')],self.ibo)
        self.add=self.screen('sum.frag')
        self.print=self.screen('print.frag')
        self.clouds=raw(g,forms.environment())
        self.fields=raw(g,forms.surface())
        atlas,layouts=forms.geometry()
        self.layouts=layouts
        self.glyphs=sum(layouts,[])
        import mist
        self.coast=raw(g,mist.distant())
        self.coast.repeat_x=False; self.coast.repeat_y=False
        self.breakers=mist.Breakers(self)
        count,h,w=atlas.shape
        self.letters=g.texture_array((w,h,count),1,atlas,dtype='f2')
        self.letters.repeat_x=False;self.letters.repeat_y=False
        for p,_ in [self.sky,self.sea,self.sign]:
            setup(p,clouds=0,fields=1,letters=2,mirror=3,coast=5)
    def screen(self,frag,common=False):
        g=self.g
        prefix=self.common if common else '#version 430\n'
        p=g.program(vertex_shader=source('screen.vert'),fragment_shader=prefix+source(frag))
        return p,g.vertex_array(p,[])
    def start(self):
        self.flatStock=.0
        self.g.disable(gl.BLEND)
        self.blend.use();self.blend.clear()
    def sub(self,shot,weight=1.,jitter=(0.,0.)):
        g=self.g
        sky=self.sky;sign=self.sign;sea=self.sea
        self.clouds.use(0);self.fields.use(1);self.letters.use(2);self.coast.use(5)
        lens=1./math.tan(radians(.5*shot.fov))
        camera=look(shot.pos,shot.target,shot.roll)
        light=tuple(unit(shot.light))
        jx=2.*jitter[0]/self.w;jy=2.*jitter[1]/self.h
        for side,fb in [(-1.,self.reverse),(1.,self.base)]:
            if side<0. and not shot.glyphs:continue
            w,h=fb.size
            flip=np.array([1.,side,1.])
            eye=np.array(shot.pos)*flip
            view=camera*flip[:,None]
            info=dict(eye=tuple(eye),stage=view,size=(w,h),flip=side,shift=(jx,jy),lens=lens,
                         sec=shot.sec,warmth=shot.warmth,light=light,streak=shot.streak)
            fb.use();fb.clear(.08,.14,.27,1.,depth=1.)
            g.disable(gl.BLEND|gl.DEPTH_TEST)
            setup(sky[0],**info)
            sky[1].render(vertices=3)
            g.enable(gl.DEPTH_TEST)
            if side>0.:
                self.mirror.use(3)
                setup(sea[0],**info,splash=shot.splash,shade=shot.shade,breaker=shot.breaker)
                feet=shot.feet or ((-30.,40.,0.,0.),)*4
                sea[0]['feet'].write(np.array(feet,dtype='f'))
                sea[1].render()
            setup(sign[0],**info,frost=shot.frost)
            for letter in shot.glyphs:
                layer,x,y,width,height,span=self.glyphs[letter.atom]
                vinyl=layer>=4
                bounds=(width*.5+.019,height*.5+.019,.175 if vinyl else .158)
                scale=np.array(letter.size)
                rotation=oriented(letter.angle)
                pos=np.array(letter.pos)
                points=view.T@(rotation@((np.array(bounds)*scale)[:,None]*CORNERS)+(pos-eye)[:,None])
                if points[2].min()>-.01:continue
                if points[2].max()<-.03:
                    pixel=(points[:2]*(-.5*w*lens/points[2]))+np.array([[w*.5],[h*.5]])
                    x0,y0=np.maximum(0,np.floor(pixel.min(axis=1)-3.)).astype(int)
                    x1,y1=np.minimum([w,h],np.ceil(pixel.max(axis=1)+3.)).astype(int)
                    if x0>=x1 or y0>=y1:continue
                    g.scissor=(int(x0),int(y0),int(x1-x0),int(y1-y0))
                setup(sign[0],origin=tuple(pos),box=bounds,toLocal=rotation.T/scale[:,None],
                          layer=float(layer),span=span,mode=float(vinyl),strain=letter.stress)
                sign[1].render(vertices=3)
                g.scissor=None
            if side>0.:
                self.breakers.draw(shot,info)
                if len(shot.drops):
                    g.copy_framebuffer(self.distort,self.base)
                    self.base.use();self.behind.use(6)
                    self.stream.write(np.asarray(shot.drops,dtype='f'))
                    setup(self.splash[0],**info,plate=6)
                    g.enable(gl.BLEND)
                    g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
                    self.splash[1].render(vertices=6,instances=len(shot.drops))
                    g.disable(gl.BLEND)
        g.disable(gl.DEPTH_TEST);g.enable(gl.BLEND)
        g.blend_func=gl.ONE,gl.ONE
        self.blend.use()
        self.play.use(0)
        setup(self.add[0],frame=0,weight=weight)
        self.add[1].render(vertices=3)
        g.disable(gl.BLEND)
        self.gain=shot.gain
    def finish(self,index):
        self.average.build_mipmaps()
        self.out.use();self.average.use(0)
        setup(self.print[0],exposed=0,scale=1.,timecode=float(index%64),gain=self.gain,flatStock=self.flatStock)
        self.print[1].render(vertices=3)
        return self.out.read(components=3,alignment=1)
    def rgb(self,index):
        return np.frombuffer(self.finish(index),'u1').reshape(self.h,self.w,3)[::-1].copy()

