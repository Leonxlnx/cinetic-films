"""Small OpenGL stage for the Lens travel film.
Coordinates are measured in millimetres. Positive Y is down, positive Z toward us.
The view at distance 1400 and focal 1400 covers 1920 by 1080 at the focal plane.
"""
from pathlib import Path
import math,sys,functools,os
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from PIL import Image
import moderngl as gl
from contextlib import contextmanager
from dataclasses import dataclass
cache=functools.lru_cache(None)
PI=np.pi
TAU=PI*2
def a(x):return np.asarray(x,dtype='f4')
def v(*x):return a(x)
def unit(q,axis=-1):return q / np.maximum(np.linalg.norm(q,axis=axis,keepdims=True),.000001)
def mix(a,b,x):return a+(b-a)*x
def sat(x):return min(1.,max(0.,x))
def sm(x):return x*x*(3.-2.*x)
def sm5(x):return x*x*x*(x*(x*6.-15.)+10.)
def step(s,e,x):return sm(sat((x-s)/(e-s)))
def ee(s,e,x):return sm5(sat((x-s)/(e-s)))
def remap(t,poses):
    if t<poses[0][0]:return poses[0][1]
    for (b,x),(c,y) in zip(poses,poses[1:]):
        if t<=c:return mix(x,y,step(b,c,t))
    return poses[-1][1]
def matrix(rx=0,ry=0,rz=0):
    x,y,z=np.deg2rad([rx,ry,rz])
    s,c=math.sin,math.cos
    return (a([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@
            a([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@
            a([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]))
def trs(x=0,y=0,z=0,rx=0,ry=0,rz=0,scale=1):
    m=np.eye(4,dtype='f4')
    m[:3,:3]=matrix(rx,ry,rz)*scale
    m[:3,3]=x,y,z
    return m
def apply(points,m):return points@m[:3,:3].T+m[:3,3]
@cache
def uv(nx,ny):
    x,y=np.meshgrid(np.linspace(0,1,nx+1,dtype='f4'),np.linspace(0,1,ny+1,dtype='f4'))
    return np.stack((x,y),axis=-1)
@cache
def ix(nx,ny):
    n=np.arange((nx+1)*(ny+1),dtype=np.int32).reshape(ny+1,nx+1)
    return np.stack((n[:-1,:-1],n[:-1,1:],n[1:,:-1],n[1:,:-1],n[:-1,1:],n[1:,1:]),-1).ravel()
@dataclass
class Eye:
    center:tuple=(0.,0.,0.)
    distance:float=1450.
    lens:float=1450.
    angles:tuple=(0.,0.,0.)
    stop:float=18.
    focus:float=0.
    @property
    def rotation(self):return matrix(*self.angles)
    @property
    def position(self):return a(self.center)+self.rotation[2]*self.distance
    def project(self,p):
        q=(a(p)-a(self.center))@self.rotation.T
        return q[...,:2]*self.lens/(self.distance-q[...,2:3])+v(960,540)

SCREEN="""#version 430
out vec2 st;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    st=p;
    gl_Position=vec4(p*2.-1.,0.,1.);
}"""
LIB="""
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
vec2 rand2(vec2 p){return vec2(hash(p),hash(p+917.4));}
float noise(vec2 p){
 vec2 u=fract(p),k=floor(p);u*=u*(3.-2.*u);
 return mix(mix(hash(k),hash(k+vec2(1.,0)),u.x),mix(hash(k+vec2(0,1)),hash(k+1.),u.x),u.y);
}
float sq(float x){return x*x;}
vec2 spin(vec2 p,float a){return mat2(cos(a),sin(a),-sin(a),cos(a))*p;}
"""
@dataclass
class Shot:
    seconds:float=0.
    exposure:float=1.
    glare:float=1.
    rain:float=1.
    heat:float=0.
    grain:float=1.
    focus:float=1.
    fade:float=1.
    clean:float=0.

VERT="""#version 430
in vec3 vertex;
in vec3 tangent;
in vec2 texcoord;
in vec3 swatch;
in vec3 parameters;
uniform mat3 turn;
uniform vec3 center;
uniform vec2 gate;
uniform vec4 eye;
uniform vec2 jitter;
uniform int atlas;
out vec3 P;
out vec3 N;
out vec2 uv;
out vec3 ink;
out vec3 style;
out float blur;
out float distanceToLens;
void main(){
 P=vertex;N=tangent;uv=texcoord;ink=swatch;style=parameters;
 if(atlas==2){
     P.y=730.-P.y;
     N.y=-N.y;
 }
 vec3 q=turn*(P-center);
 float d=eye.x-q.z;
 distanceToLens=d;
 blur=clamp(eye.z*(1.-(eye.x+eye.w)/d),-48.,48.);
 if(atlas==3){
    vec2 floor=P.xy+P.z*vec2(.148,.318);
    gl_Position=vec4(floor/vec2(495.,297.5),0.,1.);
 }else if(atlas==1){
    gl_Position=vec4(P.xy/vec2(960.,480.),0.,1.);
 }else{
    gl_Position=vec4(q.xy*eye.y/gate,d*1.0001-6.,d);
    gl_Position.xy+=jitter*d;
 }
}"""
def set_uniform(p,name,value):
    if name not in p:return
    if isinstance(value,np.ndarray) and value.ndim==2:p[name].write(np.ascontiguousarray(value.T,dtype='f4'))
    else:p[name].value=value
def configure(p,**values):
    for k,arg in values.items():set_uniform(p,k,arg)
class Stage:
    def __init__(self,width=960,fine=False):
        self.w=width;self.h=width*9//16;self.size=(self.w,self.h)
        self.fine=fine
        self.ctx=ctx=gl.create_standalone_context(require=430)
        self.bank={};self.fullscreens={}
        self.gate=(960.,540.)
        self.after_light=None
        self.temporal=0.
        self.hdr=self.target(self.size,z=True)
        self.bloom=self.target(self.size)
        self.flux=self.target((1024,512))
        self.mirror=self.target((max(512,self.w//2),max(288,self.h//2)),z=True)
        self.negative=self.target(self.size)
        self.out=self.target(self.size,dtype='f1')
        self.surface=self.program('surface.glsl',VERT)
        self.vbo=ctx.buffer(reserve=4*1024*1024,dynamic=True)
        self.ibo=ctx.buffer(reserve=2*1024*1024,dynamic=True)
        self.vao=ctx.vertex_array(self.surface,[(self.vbo,'3f 3f 2f 3f 3f','vertex','tangent','texcoord','swatch','parameters')],self.ibo)
        self.vertices=[];self.indices=[]
        self.batches=[]
        self.finished=False
    def program(self,filename,vert=SCREEN):
        body=(D/filename).read_text('utf8')
        return self.ctx.program(vertex_shader=vert,fragment_shader='#version 430\n'+('#define FINE\n' if self.fine else '')+LIB+body)
    def target(self,size,z=False,dtype='f2'):
        tex=self.ctx.texture(size,4,dtype=dtype)
        tex.repeat_x=tex.repeat_y=False
        tex.filter=(gl.LINEAR,gl.LINEAR)
        return self.ctx.framebuffer(tex,self.ctx.depth_renderbuffer(size) if z else None)
    def photo(self,name,filename,limit=2600,mip=True):
        if name not in self.bank:
            im=Image.open(D/'source'/filename)
            if im.width>limit:im.thumbnail((limit,limit),Image.Resampling.LANCZOS,reducing_gap=3)
            tex=self.texture(np.asarray(im.convert('RGB')),mip)
            self.bank[name]=tex
        return self.bank[name]
    def texture(self,source,mip=True):
        data=np.ascontiguousarray(source)
        tex=self.ctx.texture(data.shape[1::-1],data.shape[2],data.tobytes(),dtype=('f4' if data.dtype==np.float32 else 'f1'))
        tex.repeat_x=tex.repeat_y=False
        if mip:self.mipmap(tex)
        return tex
    def mipmap(self,tex,levels=9):
        tex.build_mipmaps(0,max_level=min(levels,int(math.log2(max(tex.size)))))
        tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    def use(self,p,inputs):
        for i,(name,tex) in enumerate(inputs.items()):
            if name in p:
                tex.use(location=i);p[name].value=i
    def screen(self,f,program,inputs=None,additive=False,**params):
        if program not in self.fullscreens:
            p=self.program(program)
            self.fullscreens[program]=(p,self.ctx.vertex_array(p,[]))
        p,q=self.fullscreens[program]
        f.use()
        self.ctx.disable(gl.DEPTH_TEST|gl.CULL_FACE)
        if additive:
            self.ctx.enable(gl.BLEND);self.ctx.blend_func=gl.ONE,gl.ONE
        else:self.ctx.disable(gl.BLEND)
        self.use(p,inputs or {})
        configure(p,**self.frame_params())
        configure(p,**params)
        q.render(gl.TRIANGLES,vertices=3)
        if additive:self.ctx.disable(gl.BLEND)
    def frame_params(self):
        cam=self.cam
        return dict(gate=self.gate,clock=self.shot.seconds,turn=cam.rotation,center=cam.center,
            camera=cam.position,eye=(cam.distance,cam.lens,cam.stop,cam.focus),
            outputSize=self.size,jitter=self.jitter,cleanPass=self.shot.clean,
            optics=(self.shot.exposure,self.shot.glare,self.shot.rain,self.shot.heat),
            film=(self.shot.grain,self.shot.focus,self.shot.fade))
    def frame(self):
        self.negative.clear()
    def start(self,cam,shot,jitter=(0,0)):
        self.cam=cam;self.shot=shot;self.after_light=None
        self.hdr.clear();self.flux.clear()
        self.jitter=(jitter[0]*2/self.w,jitter[1]*2/self.h)
        self.L=np.eye(4,dtype='f4')
        self.n=0;self.m=0;self.batches.clear();self.vertices.clear();self.indices.clear()
    @contextmanager
    def group(self,mat):
        old=self.L;self.L=old@mat
        try:yield self
        finally:self.L=old
    def add(self,xyz,normal,tc,colour,style,index=None,world=False):
        p=a(xyz);k=p.reshape(-1,3)
        if index is None:index=ix(p.shape[1]-1,p.shape[0]-1)
        n=a(normal)
        combined=np.empty((len(k),14),dtype='f4')
        combined[:,:3]=k if world else apply(k,self.L)
        tn=n.reshape(-1,3)
        combined[:,3:6]=tn if world else tn@self.L[:3,:3].T
        combined[:,6:8]=a(tc).reshape(-1,2)
        combined[:,8:11]=a(colour).reshape(-1,3)
        combined[:,11:14]=a(style).reshape(-1,3)
        self.vertices.append(combined)
        self.indices.append(np.asarray(index,dtype=np.int32)+self.n)
        self.n+=len(k);self.m+=len(index)
    def panel(self,x,y,z,w,h,colour,style=(0,0,0),nx=1,ny=1):
        m=uv(nx,ny)
        p=np.empty(m.shape[:2]+(3,),dtype='f4')
        p[...,:2]=(m-.5)*v(w,h)+v(x,y)
        p[...,2]=z
        self.add(p,(0,0,1),m,colour,style)
    def cuboid(self,center,size,color,style=(1,0,0)):
        x,y,z=np.array(size)*.5
        p=v((-x,-y,z),(x,-y,z),(-x,y,z),(x,y,z),(-x,-y,-z),(x,-y,-z),(-x,y,-z),(x,y,-z))+a(center)
        faces=[[0,1,2,3],[5,4,7,6],[1,5,3,7],[4,0,6,2],[4,5,0,1],[2,3,6,7]]
        q=p[faces].reshape(-1,3)
        n=np.repeat(a([[0,0,1],[0,0,-1],[1,0,0],[-1,0,0],[0,-1,0],[0,1,0]]),4,axis=0)
        index=(ix(1,1)[None,:]+4*np.arange(6,dtype='i4')[:,None]).ravel()
        self.add(q,n,np.tile(uv(1,1).reshape(4,2),(6,1)),color,style,index)
    def tube(self,path,radius,colour,style=(2,0,0),sides=12,dist=None):
        p=a(path)
        v0=np.empty_like(p)
        v0[1:-1]=p[2:]-p[:-2];v0[0]=p[1]-p[0];v0[-1]=p[-1]-p[-2]
        v0=unit(v0)
        axis=v(0,0,1) if abs(v0[:,2]).mean()<.94 else v(0,1,0)
        side=unit(np.cross(v0,axis))
        top=unit(np.cross(side,v0))
        tex=uv(sides,len(p)-1)
        theta=TAU*tex[0,:,0]
        normal=side[:,None,:]*np.cos(theta)[None,:,None]+top[:,None,:]*np.sin(theta)[None,:,None]
        if np.ndim(radius):radius=a(radius).reshape(-1,1,1)
        pos=p[:,None,:]+normal*radius
        if dist is not None:
            tex=tex.copy();tex[...,1]=dist[:,None]
        self.add(pos,normal,tex,colour,style)
    def send(self):
        if not self.n:return
        vtx=np.concatenate(self.vertices,axis=0);idx=np.concatenate(self.indices)
        for obj,data in ((self.vbo,vtx),(self.ibo,idx)):
            if obj.size<data.nbytes:obj.orphan(data.nbytes*2)
            else:obj.orphan()
            obj.write(data)
        self.vertices.clear();self.indices.clear()
        self.n=0;self.m=0
    def emit(self,ranges,**params):
        p=self.surface
        self.flux.use();self.ctx.disable(gl.DEPTH_TEST|gl.CULL_FACE|gl.BLEND)
        configure(p,**self.frame_params())
        configure(p,atlas=1,**params)
        for start,count in ranges:
            self.vao.render(gl.TRIANGLES,count,start)
        self.mipmap(self.flux.color_attachments[0])
        self.mirror.use();self.mirror.clear()
        self.ctx.enable(gl.DEPTH_TEST)
        configure(p,atlas=2,**params)
        for start,count in ranges:
            self.vao.render(gl.TRIANGLES,count,start)
        self.ctx.disable(gl.DEPTH_TEST)
        self.mipmap(self.mirror.color_attachments[0])
    def cast(self):
        # A directional projection into the horizontal table plane. The
        # same vertices are replayed in the camera pass after the table.
        if not self.n:return None
        vertices=np.concatenate(self.vertices,axis=0)
        indices=np.concatenate(self.indices,axis=0)
        self.send()
        self.flux.use();self.ctx.disable(gl.DEPTH_TEST|gl.CULL_FACE|gl.BLEND)
        p=self.surface
        self.use(p,dict(flux=self.out.color_attachments[0],art=self.out.color_attachments[0]))
        configure(p,**self.frame_params())
        configure(p,atlas=3,event=(.0,.0,.0,.0))
        self.vao.render(gl.TRIANGLES,len(indices))
        self.mipmap(self.flux.color_attachments[0])
        return vertices,indices
    def replay(self,batch):
        vertices,indices=batch
        self.vertices=[vertices];self.indices=[indices]
        self.n=len(vertices);self.m=len(indices)
        self.draw(event=(.0,.0,.0,.0))
    def background_focus(self):
        # Blur the table before the suspended strand occludes it. Otherwise
        # defocused points gather part of the unblurred foreground contour.
        original=self.hdr.color_attachments[0]
        self.mipmap(original,levels=5)
        self.screen(self.bloom,'collect.glsl',dict(image=original))
        self.screen(self.hdr,'focused.glsl',dict(image=self.bloom.color_attachments[0]))
    def draw(self,textures=None,emission=None,background=None,**params):
        if not self.n:return
        p=self.surface;count=self.m
        self.send()
        # The projection shader never samples the flux buffer while writing it.
        if emission:
            self.use(p,dict(flux=self.out.color_attachments[0],**(textures or {})))
            self.emit(emission,**params)
        if background:background()
        self.hdr.use()
        self.ctx.enable(gl.DEPTH_TEST);self.ctx.disable(gl.CULL_FACE|gl.BLEND)
        self.use(p,dict(flux=self.flux.color_attachments[0],**(textures or {})))
        configure(p,**self.frame_params())
        configure(p,atlas=0,**params)
        self.vao.render(gl.TRIANGLES,count)
        self.ctx.disable(gl.DEPTH_TEST)
    def resolve(self,weight):
        scene=self.hdr.color_attachments[0]
        self.mipmap(scene,levels=5)
        self.screen(self.bloom,'collect.glsl',{'image':scene})
        glow=self.bloom.color_attachments[0]
        self.mipmap(glow)
        if self.after_light:
            if 'matte' not in self.bank:self.bank['matte']=self.target(self.size)
            world=self.bank['matte']
            self.screen(world,'finish.glsl',{'image':glow},weight=1.)
            self.after_light(world.color_attachments[0],weight)
        else:
            self.screen(self.negative,'finish.glsl',{'image':glow},additive=True,weight=weight)
    def read(self):
        self.screen(self.out,'print.glsl',{'image':self.negative.color_attachments[0]})
        return np.frombuffer(self.out.read(components=3,alignment=1),dtype=np.uint8).reshape((self.h,self.w,3))

