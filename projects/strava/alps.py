"""Cinematic isolated terrain pass for Strava. 1 metre = 1 world unit."""
from prep import ROOT,C,A
import sys
import moderngl as gl
import cv2 as cv
import numpy as np
from math import *
from dataclasses import dataclass
from guard import budget, report
from time import perf_counter as clock
def norm(a):
    a=np.asarray(a,dtype='float64')
    return a/max(1e-8,np.linalg.norm(a))
@dataclass
class Camera:
    eye:tuple=(-520.,-685.,3090.)
    target:tuple=(445.,158.,2480.)
    vfov:float=36.
    bank:float=0.
    relief:float=1.
    stone:float=0.
    width:float=12.
    distance:float=24651.
    weather:float=1.0
    light:float=1.
    app:float=0.
    locator:float=0.
    finish:float=0.
    grid_anchor:tuple=None
    frame_crop:tuple=(0.,0.,1.)
    def basis(self):
        F=norm(np.array(self.target)-np.array(self.eye))
        R=norm(np.cross(F,[0.,0.,1.]))
        U=norm(np.cross(R,F))
        a=radians(self.bank)
        return R*cos(a)+U*sin(a),U*cos(a)-R*sin(a),F
    def uniforms(self):
        R,U,F=self.basis()
        return dict(eye=tuple(self.eye),rightAxis=tuple(R),upAxis=tuple(U),forward=tuple(F),
                lens=1/tan(radians(self.vfov*.5)),relief=self.relief,stone=self.stone,
                widthPx=self.width*self.frame_crop[2],journey=self.distance,veil=self.weather,light=self.light,
                frameCrop=self.frame_crop)
    def project(self,xyz):
        a,b,d=np.array(self.basis())@(np.asarray(xyz)-self.eye).T
        return np.array([960.+540.*a/d/tan(radians(self.vfov*.5)),540.-540.*b/d/tan(radians(self.vfov*.5))]).T
def bind(p,values):
    for k,v in values.items():
        if k in p:p[k].value=v
def load_grain(ctx):
    f=np.random.default_rng(349).integers(0,256,(512,512),dtype='uint8')
    tex=ctx.texture((512,512),1,f.tobytes())
    tex.build_mipmaps()
    return tex
class Alps:
    def __init__(self,width=960,sun=(.86,.40,.22),ctx=None,n=560,samples=0):
        self.ctx=ctx or gl.create_standalone_context(require=430)
        self.w,self.h=width,width*9//16
        self.size=self.w,self.h
        ctx=self.ctx
        self.sun=tuple(norm(sun))
        self.start=clock()
        src=(ROOT/'alps.glsl').read_text('utf8')+'\n'+(ROOT/'lodges.glsl').read_text('utf8')
        def prog(v,f):
            def s(stage):
                return '#version 430\n#define '+stage+'\n'+src
            geo='#version 430\nuniform vec2 res; uniform float widthPx,journey;\n'+(ROOT/'ribbon.glsl').read_text('utf8') if v=='ROUTE_VERTEX' else None
            return ctx.program(vertex_shader=s(v),fragment_shader=s(f),geometry_shader=geo)
        self.programs={
            'sky':prog('QUAD','SKY'),
            'ground':prog('GROUND_VERTEX','GROUND'),
            'lodges':prog('LODGE_VERTEX','LODGE'),
            'route':prog('ROUTE_VERTEX','ROUTE'),
            'fin':prog('QUAD','POST'),
            'sun':prog('QUAD','SUNMAP'),
        }
        self.quads={k:ctx.vertex_array(self.programs[k],[]) for k in ('sky','sun','fin')}
        self.colour=ctx.texture(self.size,4)
        self.depth=ctx.depth_renderbuffer(self.size)
        self.raw=ctx.framebuffer([self.colour],self.depth)
        self.ms=None
        if samples>0:
            self.ms=ctx.framebuffer([ctx.renderbuffer(self.size,4,samples=samples)],
                                    ctx.depth_renderbuffer(self.size,samples=samples))
        self.output=ctx.framebuffer([ctx.texture(self.size,4)])
        self.tex={}
        def add(name,value,channels=1,dtype='f1',mips=False):
            shape=value.shape[:2]
            tx=ctx.texture(shape[::-1],channels,value.tobytes(),dtype=dtype)
            tx.repeat_x=tx.repeat_y=False
            if mips:
                tx.build_mipmaps()
                tx.anisotropy=4
            self.tex[name]=tx
        add('ele',np.load(C/'height.npy').astype('float32')*(1/16)+768,dtype='f4')
        add('hemisphere',np.load(A/'horizon.npy'),dtype='f4')
        add('sumAO',np.load(C/'ao.npy'),mips=True)
        for label,nx,name in (('pass',3,'valley'),('outer',2,'outerPlate')):
            size=nx*1920
            tx=ctx.texture((size,size),3)
            for i,f in enumerate(sorted(A.glob(label+'-*.jpg'))):
                row,col=divmod(i,nx)
                tx.write(cv.cvtColor(cv.imread(str(f)),cv.COLOR_BGR2RGB).tobytes(),viewport=(col*1920,row*1920,1920,1920))
            tx.build_mipmaps()
            tx.anisotropy=4
            tx.repeat_x=tx.repeat_y=False
            self.tex[name]=tx
        self.tex['grain']=load_grain(ctx)
        self.tex['sunmap']=ctx.texture((1792,1792),1)
        self.tex['sunmap'].repeat_x=self.tex['sunmap'].repeat_y=False
        self.tex['baseColour']=self.colour
        self.tex['titlePlate']=ctx.texture(self.size,4)
        self.typeDepth=0.
        # A nonuniform grid gives the tunnel of detail around the hero camera.
        axis=np.linspace(-1,1,n+1,dtype='float32')
        uv=np.dstack(np.meshgrid(axis,axis)).reshape((-1,2))
        ids=np.arange((n+1)**2,dtype='uint32').reshape((n+1,n+1))
        tri=ids[:-1,:-1,None]+np.array([0,1,n+1,n+2,n+1,1],dtype='uint32')
        self.surface=ctx.vertex_array(self.programs['ground'],[(ctx.buffer(uv.tobytes()),'2f','xy')],ctx.buffer(tri.tobytes()))
        from lodges import mesh
        v,shadow,depth=mesh(self.sun)
        add('passShadow',shadow,mips=True)
        self.roofHeight=depth
        self.inns=ctx.vertex_array(self.programs['lodges'],[(ctx.buffer(v.tobytes()),'3f 3f 2f 3f 1f 1f',
            'location','normal_','uv0','pigment','materialID','serial')])
        self.track=np.load(C/'registration.npy')
        from scipy.ndimage import gaussian_filter1d
        track=gaussian_filter1d(self.track,.92,axis=0)
        # Reproduce the vertex elevation sample on a sub-metre focus curve.
        texHeight=np.load(C/'height.npy',mmap_mode='r')
        u=((track[:,0]+4000.)/2.5-.5).astype('float32')
        v=((5040.-track[:,1])/2.5-.5).astype('float32')
        hz=cv.remap(texHeight,u,v,cv.INTER_LINEAR).ravel().astype('float32')/16.+768.
        pilot=track.copy()
        pilot[:,2]=.34*pilot[:,2]+.66*hz
        self.pilotTrack=pilot
        params=np.column_stack([track,np.arange(len(self.track))]).astype('float32')[::2]
        self.ribbon=ctx.vertex_array(self.programs['route'],[(ctx.buffer(params.tobytes()),'3f 1f','here','positionArc')])
        self.tex['routeMask']=ctx.texture(self.size,1)
        self.tex['routeMask'].repeat_x=self.tex['routeMask'].repeat_y=False
        self.mask=ctx.framebuffer([self.tex['routeMask']],self.depth)
        self.uniforms={k:i for i,k in enumerate(self.tex)}
        self.uniforms.update(res=self.size,sun=self.sun)
        for p in self.programs.values():bind(p,self.uniforms)
        for i,tx in enumerate(self.tex.values()):tx.use(i)
        sfb=ctx.framebuffer([self.tex['sunmap']])
        sfb.use()
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        self.quads['sun'].render(gl.TRIANGLES,vertices=3)
        sfb.release()
        self.ctx.finish()
    def pilot(self,cam):
        s=min(24649.9999,max(0.,cam.distance))
        k=2*int(s/2.)
        loc=(self.pilotTrack[k]+(self.pilotTrack[k+2]-self.pilotTrack[k])*((s-k)*.5)).copy()
        loc[2]=2450.+cam.relief*(loc[2]-2450.)+max(.29,.00022*np.linalg.norm(loc-cam.eye))
        return cam.project(loc)
    def draw(self,cam,t=0.,post=True):
        ctx=self.ctx
        for i,tx in enumerate(self.tex.values()):tx.use(i)
        surface=self.ms or self.raw
        surface.use()
        surface.clear(0.,0.,0.,1.,depth=1.)
        params=cam.uniforms()
        dist=np.linalg.norm(np.array(cam.eye)-cam.target)
        ctr=np.array(cam.eye[:2])*.23+np.array(cam.target[:2])*.77
        pinUV=(-5.,-5.)
        if cam.locator>0:
            uv=self.pilot(cam)
            x,y,z=cam.frame_crop
            pinUV=float(.5+(uv[0]/1920.-.5-x)*z),float(.5+(.5-uv[1]/1080.-y)*z)
        density=min(3000.,max(250.,.96*dist))
        if cam.grid_anchor is not None:
            ctr,density=cam.grid_anchor[:2],cam.grid_anchor[2]
        params.update(pilot=pinUV,markRadius=cam.locator*cam.frame_crop[2],finish=cam.finish,appView=cam.app,
                typeDepth=self.typeDepth,field=tuple(ctr),grid=(density,7400.),rollTime=t)
        for p in self.programs.values():bind(p,params)
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        self.quads['sky'].render(gl.TRIANGLES,vertices=3)
        ctx.enable(gl.DEPTH_TEST)
        self.surface.render(gl.TRIANGLES)
        self.inns.render(gl.TRIANGLES)
        if self.ms:
            ctx.copy_framebuffer(self.raw,self.ms)
        self.mask.use()
        self.mask.depth_mask=False
        self.mask.clear(0.,0.,0.,0.)
        if cam.width>0:
            ctx.enable(gl.BLEND)
            ctx.blend_equation=gl.MAX
            ctx.blend_func=gl.ONE,gl.ONE
            self.ribbon.render(gl.LINE_STRIP)
            ctx.blend_equation=gl.FUNC_ADD
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        self.mask.depth_mask=True
        self.tex['routeMask'].build_mipmaps()
        if post:
            self.output.use()
            self.quads['fin'].render(gl.TRIANGLES,vertices=3)
            return self.output
        return self.raw
    def frame(self,cam,t=0.):
        f=self.draw(cam,t)
        return np.frombuffer(f.read(components=3,alignment=1),'uint8').reshape((self.h,self.w,3))[::-1].copy()
    def still(self,fn,cam,t=0.):
        image=self.frame(cam,t)
        cv.imwrite(str(ROOT/'review'/fn),cv.cvtColor(image,cv.COLOR_RGB2BGR))
if __name__=='__main__':
    budget(ROOT)
    start=clock()
    a=Alps(int(sys.argv[1]) if len(sys.argv)>1 else 960)
    print('Load',clock()-start,report(ROOT),flush=True)
    for i,camera in enumerate([Camera(),Camera((-615.,-155.,2850.),(680.,310.,2470.),32.,-3),
                      Camera((302.,-954.,2980.),(-100.,100.,2490.),33.,5.),
                      Camera((10.,-203.,2600.),(-75.,127.,2495.),38.,-5.,width=18.),
                      Camera((-314.,-100.,3370.),(15.,102.,2510.),56.,-18.,stone=1.)]):
        budget(ROOT)
        start=clock()
        a.still(f'test{i}.png',camera)
        print(i,clock()-start,flush=True)
