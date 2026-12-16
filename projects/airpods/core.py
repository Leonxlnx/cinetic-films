"""Shared transforms and GL device for AirPods Pro 3 • After Hours. Centimetres, linear RGB."""
from pathlib import Path
import math,sys,os
from math import sin,cos,tan,radians,pi,exp,sqrt
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget,report
gentle()
ASSETS=HERE.parent/'assets'
if (HERE/'source'/'airpods.npz').exists():ASSETS=HERE/'source'
def resource(name):
    for folder in (HERE/'source',HERE.parent/'assets'):
        path=folder/name
        if path.is_file():return path
    raise FileNotFoundError(f'{name} is missing. See the input preparation section of README.md.')
CHECK=HERE/'frames'
CHECK.mkdir(exist_ok=True)
import moderngl as gl
import numpy as np
from PIL import Image
import zipfile

def sat(x):return min(1.,max(0.,x))
def u(t,a=0,b=1):return sat((t-a)/(b-a))
def s(t,a=0,b=1):
    x=u(t,a,b)
    return x*x*(3-2*x)
def ease(t,a=0,b=1):
    x=u(t,a,b)
    return x*x/(x*x+(1-x)*(1-x))
def arrive(t,a=0,b=1,p=3):return 1-(1-u(t,a,b))**p
def mix(a,b,x):return a+(b-a)*x
def bez(a,b,c,d,x):return a*(1-x)**3+3*b*x*(1-x)**2+3*c*x*x*(1-x)+d*x*x*x
def vec(*a):return np.array(a,dtype='f4')
def T(x=0,y=0,z=0):
    a=np.eye(4,dtype='f4')
    a[:3,3]=(x,y,z)
    return a
def S(x,y=None,z=None):return np.diag(np.array([x,y if y is not None else x,z if z is not None else x,1],dtype='f4'))
def Rx(d):
    m=T();c=cos(radians(d));v=sin(radians(d))
    m[1:3,1:3]=[[c,-v],[v,c]]
    return m
def Ry(d):
    m=T();c=cos(radians(d));v=sin(radians(d))
    m[::2,::2]=[[c,v],[-v,c]]
    return m
def Rz(d):
    m=T();c=cos(radians(d));v=sin(radians(d))
    m[:2,:2]=[[c,-v],[v,c]]
    return m
def R(x=0,y=0,z=0):return Rz(z)@Ry(y)@Rx(x)
def project(height=5,d=16,n=.05,f=200):
    a=d*2/height
    return np.array([[a*9/16,0,0,0],[0,a,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]],'f4')
def lookat(eye,at=(0,0,0),roll=0):
    a=np.array(eye,'f4')-at
    a/=np.linalg.norm(a);x=np.cross(np.array([0.,1.,0.],'f4'),a);x/=np.linalg.norm(x)
    m=T();m[:3,:3]=np.stack([x,np.cross(a,x),a])
    return Rz(roll)@m@T(*(-np.array(eye)))

def shader(name):
    source=(HERE/name).read_text('utf-8')
    if '#include "' not in source:return source
    import re
    return re.sub(r'^#include "([\w.]+)"',lambda m:shader(m.group(1)),source,flags=re.MULTILINE)
def bind(p,**params):
    for k,v in params.items():
        if k not in p:continue
        if isinstance(v,np.ndarray):p[k].write(np.ascontiguousarray(v.T,dtype='f4'))
        else:p[k].value=v

class Lens:
    def __init__(self,width=960,samples=4):
        ctx=self.ctx=gl.create_standalone_context(require=430)
        self.w=width;self.h=round(width*9/16);self.size=(self.w,self.h)
        self.samples=samples
        self.bokeh_depth=False
        if samples>1:
            self.ms=ctx.framebuffer([ctx.renderbuffer(self.size,4,samples=samples,dtype='f2')],ctx.depth_renderbuffer(self.size,samples=samples))
        self.raw=ctx.texture(self.size,4,dtype='f2')
        self.raw.repeat_x=self.raw.repeat_y=False
        self.linear=ctx.framebuffer([self.raw],ctx.depth_renderbuffer(self.size) if samples<=1 else None)
        self.display=ctx.framebuffer([ctx.renderbuffer(self.size,4)])
        self.post,self.finish=self.fs(shader('grade.frag'))
        self.down,self.reduce=self.fs(shader('down.frag'))
        self.levels=[]
        for i in range(1,7):
            tx=ctx.texture((max(1,self.w>>i),max(1,self.h>>i)),4,dtype='f2')
            tx.repeat_x=tx.repeat_y=False
            self.levels.append((tx,ctx.framebuffer([tx])))
        self.surface,self.sky=self.fs(shader('back.frag'))
        self.transfer,self.focus=self.fs(shader('bokeh.frag'))
        self.plate=ctx.texture(self.size,4,dtype='f2')
        self.plate.repeat_x=self.plate.repeat_y=False
        self.snapshot=ctx.framebuffer([self.plate])
        self.accumulated=None
    def fs(self,frag):
        p=self.ctx.program(vertex_shader=shader('fs.vert'),fragment_shader=frag)
        return p,self.ctx.vertex_array(p,[])
    def begin(self,sky=0.,light=1.,time=0.):
        ctx=self.ctx
        target=self.ms if self.samples>1 else self.linear
        target.use()
        ctx.enable_only(0)
        ctx.clear(0.,0.,0.,1.,depth=1)
        bind(self.surface,mode=sky,strength=light,now=time)
        self.sky.render(vertices=3)
    def rack(self,radius=5.,distance=12.,boost=1.,silence=-1.,minimum=.18):
        ctx=self.ctx
        ctx.enable_only(0)
        target=self.ms if self.samples>1 else self.linear
        ctx.copy_framebuffer(self.snapshot,target)
        target.use()
        ctx.clear(0.,0.,0.,1.,depth=1.)
        self.plate.build_mipmaps(0,4)
        self.plate.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.plate.use(0)
        bind(self.transfer,src=0,aperture=radius*(self.w/1920),focus=distance,boost=boost,silence=silence,minimum=minimum,
             depthFilter=1. if self.bokeh_depth and minimum>=.17 and radius>4.5 else .0)
        self.focus.render(vertices=3)
    def open(self):
        ctx=self.ctx
        if self.accumulated is None:
            self.integrate,self.expose=self.fs(shader('shutter.frag'))
            self.accumulated=ctx.texture(self.size,4,dtype='f2')
            self.accumulated.repeat_x=self.accumulated.repeat_y=False
            self.emulsion=ctx.framebuffer([self.accumulated])
        self.emulsion.use()
        ctx.enable_only(0)
        ctx.clear(.0,.0,.0,.0)
    def deposit(self,weight):
        ctx=self.ctx
        if self.samples>1:ctx.copy_framebuffer(self.linear,self.ms)
        self.emulsion.use()
        ctx.enable_only(gl.BLEND)
        ctx.blend_func=gl.ONE,gl.ONE
        self.raw.use(0)
        bind(self.integrate,camera=0,weight=weight)
        self.expose.render(vertices=3)
        ctx.disable(gl.BLEND)
    def end(self,t=0.,bloom=.1,exposure=1.,noise=.75,bias=0.,overlay=None,multisample=False):
        ctx=self.ctx
        ctx.enable_only(0)
        if self.samples>1 and not multisample:ctx.copy_framebuffer(self.linear,self.ms)
        source=self.accumulated if multisample else self.raw
        prev=source
        for i,(tx,fb) in enumerate(self.levels):
            fb.use()
            prev.use(0)
            bind(self.down,src=0,threshold=1 if i==0 else 0)
            self.reduce.render(vertices=3)
            prev=tx
        self.display.use()
        source.use(0)
        for i,(tx,fb) in enumerate(self.levels):
            tx.use(i+1)
        bind(self.post,src=0,a=1,b=2,c=3,d=4,e=5,f=6,bloom=bloom,exposure=exposure,noise=noise,now=t,bias=bias)
        self.finish.render(vertices=3)
        if overlay:overlay()
        return np.frombuffer(self.display.read(components=4,alignment=1),dtype=np.uint8).reshape((self.h,self.w,4))[::-1,:,:3]
    def save(self,path,**kwargs):Image.fromarray(np.ascontiguousarray(self.end(**kwargs))).save(CHECK/path)

def texture(ctx,img,repeat=False,aniso=4):
    tx=ctx.texture(img.size,len(img.getbands()),img.tobytes(),alignment=1)
    tx.build_mipmaps();tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    tx.repeat_x=tx.repeat_y=repeat
    tx.anisotropy=aniso
    return tx

centers=np.array([[-1.475,2.60,.76],[1.475,2.60,.76],[0,-1.535,0],[0,.1128,-.9937]],'f4')
def ear(i,x=0,y=0,z=0,rx=0,ry=0,rz=0):
    return T(x,y,z)@R(rx,ry,rz)@T(*(-centers[i]))
def case(parent,open_angle=1.):
    hinge=centers[3]
    return {2:parent,3:parent@T(*hinge)@Rx(115*(1-open_angle))@T(*(-hinge))}

class Pods:
    def __init__(self,device,joined_edges=False):
        from contact import Contact
        from split_edges import joined
        self.ctx=ctx=device.ctx
        self.lens=device
        self.vehicle_gain=0.
        self.edge_filter=1.
        self.shade=.78
        self.atlas=None
        self.p=p=ctx.program(vertex_shader=shader('pod.vert'),fragment_shader=shader('pod.frag'))
        self.contact=Contact(ctx,p)
        self.gain=.93
        self.parts=[]
        self.indicator=True
        self.status=None
        def surface(mesh,ambient):
            v=ctx.buffer(np.ascontiguousarray(mesh))
            occ=ctx.buffer(np.ascontiguousarray(ambient))
            return ctx.vertex_array(p,[(v,'3f 3f 2f 1f','vert','norm','tex','mt'),(occ,'4f2','visibility')])
        with np.load(ASSETS/'airpods.npz') as data,np.load(HERE/'visibility.npz') as vis:
            assert str(data['sha'])==str(vis['sha'])
            for i in range(4):
                a=data['part'+str(i)]
                if joined_edges:a=joined(a)
                ambient=vis['part'+str(i)]
                if i==2:
                    lit=a[:,8]==17
                    self.status=surface(a[lit],ambient[lit])
                    a=a[~lit];ambient=ambient[~lit]
                self.parts.append(surface(a,ambient))
        self.tex=[]
        with zipfile.ZipFile(resource('airpods-pro.usdz')) as z:
            files={Path(x).stem:x for x in z.namelist()}
            for i,(k,name) in enumerate(dict(earAO='SuTPDjCqrfkwZka',caseAO='JOvJSQFKNecAeGS',grid='EnYaVhrvDFbOGdh',gridN='iYxuYDCRaSLZbvA',gridAO='WOqZjTwBQghhjUI',gridR='YprtGmORRxvYWBV',ledA='MMeYzndLbGoAXKl',ledC='sNQGtSjiJtXizCc').items()):
                self.tex.append(texture(ctx,Image.open(z.open(files[name]))))
                if k in p:p[k].value=i
    def road(self,t,view,radius,scale):
        if self.atlas is None:
            self.atlas=self.ctx.texture((384,2048),4,dtype='f2')
            self.atlas.repeat_x=self.atlas.repeat_y=False
            self.atlas.anisotropy=4
            self.pavement=self.ctx.framebuffer([self.atlas])
            self.ground,self.cars=self.lens.fs(shader('avenue.frag'))
        self.pavement.use()
        self.ctx.enable_only(0)
        bind(self.ground,now=t,unproject=T(),eye=(0.,1.,0.),daylight=1,speed=1.,radius=radius,color=0.,shape=0.,song=0)
        self.cars.render(vertices=3)
        self.atlas.build_mipmaps(0,8)
        self.atlas.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        target=self.lens.ms if self.lens.samples>1 else self.lens.linear
        target.use()
        self.atlas.use(12)
        return np.linalg.inv(view)@S(scale)
    def draw(self,poses,h=5,d=16,view=None,t=0.,key=1.,warm=0.,cool=0.,led=1.,rig=0.,contrast=1.,pulse=0.,wire=False,
             street=None,roadpower=1.,radius=-5.):
        if view is None:view=T(0,0,-d)
        from reflection import place_glint
        place_glint(self.p,poses,view,t)
        power=self.vehicle_gain*roadpower if warm>.0001 and street is not None else .0
        if power>.0001:
            transform=self.road(t,street,radius,12./d)
            bind(self.p,streetFromCamera=transform)
        bind(self.p,lamps=12,bulb=power,edgeFilter=self.edge_filter)
        self.ctx.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
        self.ctx.depth_func='<='
        self.ctx.front_face='ccw'
        for i,tx in enumerate(self.tex):tx.use(i)
        self.contact.use(view,poses,self.gain)
        angle=0.
        if 2 in poses and 3 in poses:
            angle=math.degrees(math.acos(np.clip(np.dot(poses[2][:3,1],poses[3][:3,1]),-1.,1.)))
            bind(self.p,opening=1.-s(angle,96.,114.8))
        bind(self.p,seal=self.shade*s(angle,60.,114.) if self.gain>0. and self.contact.live else .0)
        bind(self.p,P=project(h,d),key=key,warm=warm,cool=cool,led=led,rig=radians(rig),now=t,contrast=contrast,pulse=pulse,wire=int(wire))
        for i,m in poses.items():
            bind(self.p,MV=view@m,part=i)
            self.parts[i].render()
        if self.indicator and 2 in poses and self.status is not None:
            # The luminous aperture is an independent plane in the original
            # model. Blend it over the existing lacquer in linear light.
            target=self.lens.ms if self.lens.samples>1 else self.lens.linear
            bind(self.p,MV=view@poses[2],part=2)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            target.depth_mask=False
            self.status.render()
            target.depth_mask=True
            self.ctx.disable(gl.BLEND)
