"""Linear-light print camera. Film coordinates have positive y down."""
from pathlib import Path
import sys,time,re,json,os
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
sys.path.insert(0,str(ROOT))
from guard import gentle,budget
gentle()
from math import *
from functools import lru_cache
import numpy as np
import moderngl as gl
import cv2 as cv
cv.setNumThreads(1)
from PIL import Image,ImageDraw
from ink import clip,mix,step,curve,ramp,ease,pulse,arrival,zoom,mat,xf,paint,tint,rect,box,rr,line,disk,path,blit,frame,layer,sk
SRC=ROOT/'source'
TEX=ROOT/'cache'
TEX.mkdir(exist_ok=True)
OUT=ROOT/'frames'
OUT.mkdir(exist_ok=True)
def source(name):
    txt=(ROOT/name).read_text('utf8')
    return re.sub(r'^#include "(.*)"',lambda s:source(s[1]),txt,flags=re.MULTILINE)
def send(p,**opts):
    for k,v in opts.items():
        if k not in p:continue
        if isinstance(v,np.ndarray):p[k].write(np.ascontiguousarray(v.T,'f4'))
        else:p[k].value=v
def rx(a):
    s,c=sin(radians(a)),cos(radians(a));return np.array(((1.,0.,0.),(0.,c,-s),(0.,s,c)))
def ry(a):
    s,c=sin(radians(a)),cos(radians(a));return np.array(((c,0.,s),(0.,1.,0.),(-s,0.,c)))
def rz(a):
    s,c=sin(radians(a)),cos(radians(a));return np.array(((c,-s,0.),(s,c,0.),(0.,0.,1.)))
def camera(x=.5,y=.5,z=1.,yaw=0.,pitch=0.,roll=0.,d=7.85,f=4.36111111):
    aim=np.array([(x-.5)*d/f,(y-.5)*d/1.5/f,d])
    rot=rz(roll)@rx(pitch)@ry(yaw)
    return dict(camAim=tuple(aim),camRot=rot,camLens=(d/z,f))
FULL='''#version 430
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}'''
class Device:
    def __init__(self,gate=960,scale=1.):
        width=round(gate*scale)
        assert width%16==0 and gate%16==0
        c=self.ctx=gl.create_standalone_context(require=430)
        self.width=width;self.height=width*9//16
        shape=self.size=(width,self.height)
        self.buffers=[]
        for i in range(2):
            col=c.texture(shape,4,dtype='f2')
            col.repeat_x=col.repeat_y=False
            self.buffers.append(c.framebuffer([col],c.depth_renderbuffer(shape) if i==0 else None))
        self.plate,self.sum=self.buffers
        self.dense_sum=None
        self.screen=c.framebuffer([c.texture((gate,gate*9//16),3)])
        self.post,self.finish=self.program('grade.frag')
        self.collect,self.add=self.program('sum.frag')
        self.style={}
        self.grade={}
        self.mips=0
        self.scale=scale
    def program(self,frag,vert=None,n=1,m=1):
        ctx=self.ctx
        p=ctx.program(vertex_shader=source(vert) if vert else FULL,fragment_shader=source(frag))
        if not vert:return p,ctx.vertex_array(p,[])
        x,y=np.meshgrid(np.linspace(0,1,n+1,dtype='f4'),np.linspace(0,1,m+1,dtype='f4'))
        a=np.arange((n+1)*(m+1)).reshape(m+1,n+1)[:-1,:-1].ravel()
        ids=(a[:,None]+np.array([0,1,n+2,n+2,n+1,0])).astype('u4')
        xy=np.stack((x,y),axis=-1).astype('f4')
        return p,ctx.vertex_array(p,[(ctx.buffer(xy),'2f','st')],ctx.buffer(ids))
    def texture(self,a,mips=True):
        if isinstance(a,str):a=np.load(TEX/(a+'.npy'),mmap_mode='r')
        if a.ndim==2:a=a[:,:,None]
        h,w,d=a.shape
        data={np.dtype('u1'):'f1',np.dtype('f2'):'f2',np.dtype('f4'):'f4'}[a.dtype]
        tex=self.ctx.texture((w,h),d,np.ascontiguousarray(a),dtype=data)
        if mips:
            tex.build_mipmaps()
            tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
            tex.anisotropy=4
        tex.repeat_x=tex.repeat_y=False
        return tex
    def begin(self):
        self.plate.use()
        self.ctx.enable_only(gl.NOTHING)
        self.plate.depth_mask=True
        self.plate.clear()
    def output(self,expose,t,count=1,span=.48):
        ctx=self.ctx
        # Avoid accumulating long shutter windows in half precision.
        storage=self.sum
        if count>16:
            if self.dense_sum is None:
                light=ctx.texture(self.size,4,dtype='f4')
                light.repeat_x=light.repeat_y=False
                self.dense_sum=ctx.framebuffer([light])
            storage=self.dense_sum
        if count>1:storage.clear()
        for k in range(count):
            self.begin()
            tc=t+((k+.5)/count-.5)*span/60.
            expose(tc,t)
            if count>1:
                storage.use()
                ctx.enable_only(gl.BLEND)
                ctx.blend_func=gl.ONE,gl.ONE
                self.plate.color_attachments[0].use(0)
                send(self.collect,pic=0,weight=1./count)
                self.add.render(vertices=3)
        tex=(storage if count>1 else self.plate).color_attachments[0]
        self.screen.use()
        ctx.enable_only(gl.NOTHING)
        tex.use(0)
        if self.mips:tex.build_mipmaps(max_level=self.mips)
        opts=dict(pic=0,gate=self.screen.size,now=t,grain=.44,scale=self.scale)
        opts.update(self.grade)
        opts.update(self.style)
        send(self.post,**opts)
        self.finish.render(vertices=3)
        return np.frombuffer(self.screen.read(alignment=1,components=3),'u1').reshape(self.screen.height,self.screen.width,3)
