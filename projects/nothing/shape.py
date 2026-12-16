"""Small independent mesh utilities. Cartesian mm coordinates, +Y up, +Z to viewer."""
from common import *
import numpy as np
from math import sin,cos,pi,sqrt
from dataclasses import dataclass,replace
import moderngl as gl
import cv2
cv2.setNumThreads(1)
import skia as sk
from PIL import Image,ImageDraw
from functools import lru_cache

# Output-space sampling offset, set on each engineering exposure. All
# underlying geometry and motion still use frame units at exactly 60 Hz.
JITTER=np.zeros(2,dtype='f8')
# Temporal width represented by one evaluated sample. Used for analytic
# integration of the fastest sub-pixel pigment boundaries.
STRATUM=np.zeros(1,dtype='f8')

def normalize(a,axis=-1):
    return a/np.maximum(np.linalg.norm(a,axis=axis,keepdims=True),1e-10)
def rx(a):
    s,c=sin(a),cos(a)
    return np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
def ry(a):
    s,c=sin(a),cos(a)
    return np.array([[c,0.,s],[0.,1.,0.],[-s,0.,c]])
def rz(a):
    s,c=sin(a),cos(a)
    return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
def angle(a):return a*pi/180
def rotate(yaw=0.,pitch=0.,roll=0.):
    return rz(-angle(roll))@rx(angle(pitch))@ry(angle(yaw))
def mix(a,b,x):
    return a+(b-a)*x
def lim(x):
    return max(0.,min(x,1.))
def lin(a,b,t):
    return lim((t-a)/(b-a))
def soft(a,b,t):
    k=lin(a,b,t)
    return k*k*(3.-2.*k)
def move(a,b,t):
    k=lin(a,b,t)
    return k*k/(k*k+(1.-k)**2)
def out(a,b,t):
    return 1.-(1.-lin(a,b,t))**3
def power(a,b,t,p=2.3):
    q=lin(a,b,t)
    return q**p/(q**p+(1-q)**p)
def bump(a,b,t):
    return sin(pi*lin(a,b,t))**2
def lag(a,b,t,q=2):
    return 1.-(1.-lin(a,b,t))**q
def cubic(p0,p1,p2,p3,t):
    s=1-t
    return p0*s**3+3*p1*s**2*t+3*p2*s*t**2+p3*t**3
def key(t,*pairs,ease=move):
    if t<=pairs[0][0]:return pairs[0][1]
    for (a,x),(b,y) in zip(pairs,pairs[1:]):
        if t<=b:return mix(x,y,ease(a,b,t))
    return pairs[-1][1]
def setval(program,**items):
    for k,v in items.items():
        if k not in program:continue
        if isinstance(v,np.ndarray) and v.ndim>=2:
            program[k].write(np.float32(v.T).tobytes())
        else:program[k].value=tuple(float(s) for s in v) if isinstance(v,(list,tuple,np.ndarray)) else v
@dataclass
class Pose:
    a:tuple=(0.,0.,0.)
    xy:tuple=(960.,540.)
    s:float=6.
    yaw:float=0.
    pitch:float=0.
    roll:float=0.
    focal:float=4800.
    lamp:float=0.
    focus:float=0.
    matte:float=0.
    def mat(self):
        return rotate(self.yaw,self.pitch,self.roll)
    def point(self,p):
        v=(np.asarray(p)-self.a)@self.mat().T
        return np.asarray(self.xy)+v[...,:2]*np.array([self.s,-self.s])/(1-v[...,2:3]*self.s/self.focal)
    def write(self,program):
        setval(program,rot=self.mat(),a=self.a,xy=np.asarray(self.xy)+JITTER,s=self.s,focal=self.focal,lamp=self.lamp,matte=self.matte,focus=self.focus)

def tris(n,h):
    i=np.arange(n*h).reshape((n,h))[:-1,:-1].ravel()
    return np.r_[np.c_[i,i+h,i+1],np.c_[i+h,i+h+1,i+1]]

def vec(*a):
    return np.stack(np.broadcast_arrays(*a),axis=-1)
def vsize(v):
    return np.linalg.norm(v,axis=-1)
class Mesh:
    """Each vertex holds position, normal, custom vector, material identifier and two parameters."""
    def __init__(self):
        self.v=[];self.t=[];self.n=0
        self.R=np.eye(3);self.offset=np.zeros(3);self.id=0.
    def orient(self,R=None,offset=(0,0,0),id=0):
        self.R=R if R is not None else np.eye(3)
        self.offset=np.asarray(offset);self.id=id
    def add(self,v,n,q,mat,extra,j,attr=None):
        v=np.asarray(v).reshape(-1,3)
        nv=len(v)
        shape=np.zeros((nv,12),np.float32)
        shape[:,:3]=v@self.R.T+self.offset
        shape[:,3:6]=np.asarray(n).reshape(-1,3)@self.R.T
        shape[:,6:9]=np.asarray(q).reshape(-1,3)
        if attr is None:shape[:,9:]=[mat,extra,self.id]
        else:shape[:,9:]=np.asarray(attr).reshape(-1,3)
        self.v.append(shape); self.t.append(np.asarray(j,dtype='i4').reshape(-1,3)+self.n);self.n+=nv
    def grid(self,v,uv,mat,extra=0,n=None,attr=None,flip=False):
        if n is None:n=normalize(np.cross(np.gradient(v,axis=0),np.gradient(v,axis=1)))
        tri=tris(*v.shape[:2])
        if flip:tri=tri[:,::-1];n=-n
        self.add(v,n,uv,mat,extra,tri,attr)
    def orb(self,center,r,mat,extra=0,steps=24,local=False):
        p,b=np.meshgrid(np.linspace(-pi/2,pi/2,steps+1),np.linspace(0,pi*2,steps*2+1),indexing='ij')
        n=vec(np.cos(b)*np.cos(p),np.sin(p),np.sin(b)*np.cos(p))
        rr=np.array(r)
        self.grid(np.asarray(center)+n*rr,n if not local else n*rr,mat,extra,n=normalize(n/rr))
    def tube(self,pts,radii,mat,extra=0,steps=14):
        p=np.asarray(pts)
        t=normalize(np.gradient(p,axis=0))
        v=np.array([0.,0.,1.]) if abs(t[0,2])<.90 else np.array([0.,1.,0.])
        b=normalize(np.cross(t,v));c=normalize(np.cross(b,t))
        a=np.linspace(0,pi*2,steps+1)[None,:,None]
        n=b[:,None,:]*np.cos(a)+c[:,None,:]*np.sin(a)
        r=np.broadcast_to(radii,(len(p),))
        q=n*r[:,None,None]
        self.grid(p[:,None,:]+q,q,mat,extra,n=n)
    def assemble(self):
        return np.concatenate(self.v).astype('f4'),np.concatenate(self.t).astype('i4')

class Batch:
    def __init__(self,ctx,mesh,program):
        v,t=mesh.assemble() if isinstance(mesh,Mesh) else mesh
        self.n=len(v);self.count=len(t)
        self.vb=ctx.buffer(v.tobytes());self.ib=ctx.buffer(t.tobytes())
        self.va=ctx.vertex_array(program,[(self.vb,'3f 3f 3f 3f','position','normal','local','surface')],self.ib)
    def render(self):self.va.render(gl.TRIANGLES)
    def release(self):
        for obj in [self.va,self.ib,self.vb]:obj.release()
def tex(c,arr,mips=True,repeat=False,aniso=3.):
    h,w=arr.shape[:2]
    t=c.texture((w,h),arr.shape[-1] if arr.ndim>2 else 1,np.ascontiguousarray(arr).tobytes())
    t.repeat_x=t.repeat_y=repeat
    if mips:
        t.build_mipmaps()
        t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        t.anisotropy=min(aniso,c.max_anisotropy)
    return t
def material(text):
    for symbol in ['LAMP','EMULSION']:
        tag='// '+symbol
        if tag in text:
            text=text.replace(tag,(D/(symbol.lower()+'.glsl')).read_text(encoding='ascii'))
    return text
def program(ctx,name):
    return ctx.program(vertex_shader=(D/(name+'.vert')).read_text(encoding='ascii'),fragment_shader=material((D/(name+'.frag')).read_text(encoding='ascii')))
SPRITE="""#version 330
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID==1)?3.:-1.,(gl_VertexID==2)?3.:-1.);
    uv=.5*p+.5;
    gl_Position=vec4(p,.999999,1.);
}"""
class Pass:
    def __init__(self,c,frag):
        self.p=c.program(vertex_shader=SPRITE,fragment_shader=frag)
        self.va=c.vertex_array(self.p,[])
    def draw(self,**params):
        setval(self.p,**params)
        self.va.render(gl.TRIANGLES,vertices=3)
    def release(self):
        self.va.release();self.p.release()
class Target:
    def __init__(self,c,w,h=None,samples=4,depth=True):
        self.c=c;self.w=w;self.h=round(w*9/16) if h is None else h
        self.sz=(w,self.h)
        self.sample=min(c.max_samples,int(samples))
        if self.sample==1:self.sample=0
        self.out=c.texture(self.sz,4)
        self.out.repeat_x=self.out.repeat_y=False
        self.result=c.framebuffer([self.out])
        self.color=c.renderbuffer(self.sz,4,samples=self.sample) if self.sample else None
        self.depth=c.depth_renderbuffer(self.sz,samples=self.sample) if depth else None
        self.fb=c.framebuffer([(self.color or self.out)],self.depth) if (self.depth or self.color) else self.result
    def use(self,col=(0.,0.,0.,0.)):
        self.fb.use();self.c.viewport=(0,0,*self.sz)
        self.fb.clear(*col,depth=1.)
        self.c.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
    def resolve(self):
        if self.color:self.c.copy_framebuffer(self.result,self.fb)
        return self.out
    def read(self,rgba=False):
        self.resolve();n=4 if rgba else 3
        return np.frombuffer(self.result.read(components=n,alignment=1),np.uint8).reshape((self.h,self.w,n))[::-1].copy()
    def release(self):
        if self.fb!=self.result:self.fb.release()
        for x in [self.result,self.out,self.depth,self.color]:
            if x:x.release()
def write_jpg(arr,name,quality=96):
    Image.fromarray(arr[:,:,:3]).save(P/name,quality=quality,subsampling=0)
