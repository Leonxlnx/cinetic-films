"""A deterministic projection and material pass for macro and editor shots.
Native raster with subframe camera exposure and subpixel footprint samples.
"""
from __future__ import annotations
from pathlib import Path
import math, bisect
from dataclasses import dataclass, field, replace
import time, json
from functools import cached_property, lru_cache
import numpy as np
from PIL import Image
import moderngl as gl
import camera as cam

BASE=Path(__file__).resolve().parent
PROJECT=BASE.parent
ORANGE=cam.linear('F65A18')
PAPER=cam.linear('E7E5E1')
ACT=(1.,.627451,.156863)

def vec(*x):return np.array(x,float)
def axis(az,el,bank=0):
    a,e,b=map(math.radians,(az,el,bank))
    ca,sa,ce,se=math.cos(a),math.sin(a),math.cos(e),math.sin(e)
    right=vec(ca,sa,0)
    radial=vec(sa*ce,-ca*ce,se)
    up=np.cross(radial,right)
    return (right*math.cos(b)+up*math.sin(b),
            -right*math.sin(b)+up*math.cos(b),radial)
def factory():
    w,x,y,z=.7123758793,.4410620928,.2873582542,.4641229212
    rot=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                  [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-w*x)],
                  [2*(x*z-y*w),2*(y*z+w*x),1-2*(x*x+y*y)]])
    r=rot[:,2]
    return math.degrees(math.atan2(r[0],-r[1])),math.degrees(math.asin(r[2]))
@dataclass
class Pose:
    az:float=-26.
    el:float=17.
    roll:float=0.
    aim:tuple=(0.,-5.,1.)
    dest:tuple=(960.,540.)
    span:float=184.
    dist:float=298.
    stage:float=9.
    shade:float=2.
    size:tuple=(56.,15.75,34.)
    bevel:float=1.
    segments:int=0
    form:int=0
    inset:float=0.
    extrude:float=0.
    grip:tuple=ORANGE
    rough:float=.43
    metal:float=.04
    ground:tuple=PAPER
    tone:float=0.
    key:float=1.
    fill:float=1.
    rim:float=1.
    swing:float=0.
    slide:float=cam.SLIDE_A
    cell:float=cam.SLIDE_B
    focus:float=0.
    iris:float=0.
    press:float=0.
    dial:float=0.
    array:float=25.
    chosen:int=0
    grid:float=32.
    gridOpacity:float=1.
    edit:float=0.
    lensEdit:float=0.
    ink:float=1.
    split:float=1.
    extend:float=1.
    unfold:float=0.
    ui:float=1.
    edge:float=1.16
    cavity:float=.65
    ridge:float=0.
    aperture:float=0.
    focusOff:float=0.
    lensSamples:int=18
    accent:tuple=ACT
    grain:float=.009
    vignette:float=.05
    glow:float=.015
    flash:float=0.
    exposure:float=0.
    tooth:float=1.
    leafLight:float=1.
    floor:float=-34.35
    tabletop:float=0.
    lightRail:float=.36
    opening:float=1.
    graphite:float=0.
    laminate:float=0.
    silkPower:float=0.
    thinLens:bool=False

    @cached_property
    def axes(self):return axis(self.az,self.el,self.roll)
    @property
    def position(self):return np.array(self.aim)+self.axes[2]*self.dist
    @property
    def focal(self):return self.dist*1920/self.span
    def project(self,loc):
        d=np.asarray(loc)-np.asarray(self.aim)
        x,y,z=d@np.asarray(self.axes).T
        return np.asarray(self.dest)+self.focal*vec(x,-y)/(self.dist-z)
    def depth(self,loc):
        return self.dist-np.dot(np.asarray(loc)-np.asarray(self.aim),self.axes[2])
    def pin(self,loc,to):
        x,y=np.asarray(to)-self.project(loc)+np.asarray(self.dest)
        return replace(self,dest=(x,y))
    def focus_on(self,loc,power):
        return replace(self,focusOff=self.depth(loc)-self.dist,aperture=power)

class Eye:
    def __init__(self,width=1920,verbose=True):
        self.w=width
        self.h=round(width*9/16)
        self.s=width/1920
        self.ctx=c=gl.create_standalone_context(require=430)
        self.verbose=verbose
        if verbose:print('Renderer',c.info['GL_RENDERER'],'format',self.w,self.h,flush=True)
        self.resources=[]
        def hold(x):
            self.resources.append(x)
            return x
        def tex(kind='f1',depth=False):
            t=hold(c.depth_texture((self.w,self.h)) if depth else c.texture((self.w,self.h),4,dtype=kind))
            t.repeat_x=t.repeat_y=False
            if depth:
                t.compare_func=''
                t.filter=(gl.NEAREST,gl.NEAREST)
            else:t.filter=(gl.LINEAR,gl.LINEAR)
            return t
        self.color=tex()
        self.depth=tex(depth=True)
        self.sum=tex('f2')
        self.answer=tex()
        self.graphics=tex()
        self.bounced=tex()
        self.bounceDepth=tex(depth=True)
        self.mirror=hold(c.framebuffer([self.bounced],self.bounceDepth))
        self.has_graphics=False
        self.geo=hold(c.framebuffer([self.color],self.depth))
        self.blend=hold(c.framebuffer([self.sum]))
        self.frame=hold(c.framebuffer([self.answer]))
        def load(file):
            return (BASE/file).read_text(encoding='utf-8-sig')
        shared=load('frame.glsl')
        lighting=load('light.glsl').replace('// PHOTOGRAPHIC',load('photographic.glsl'))
        laminate=load('laminate.glsl')
        def src(file):return load(file).replace('// SHARED',shared).replace('// LIGHT',lighting).replace('// LAMINATE',laminate)
        def pair(v,f):
            return hold(c.program(vertex_shader=src(v),fragment_shader=src(f)))
        self.objects=pair('object.vert','object.frag')
        self.ground=pair('quad.vert','ground.frag')
        self.post=pair('quad.vert','process.frag')
        self.output=pair('quad.vert','output.frag')
        self.full={p:hold(c.vertex_array(p,[])) for p in (self.ground,self.post,self.output)}
        data=np.asarray(Image.open(PROJECT/'source'/'markings.png').convert('L'))
        self.ink=hold(c.texture(data.shape[::-1],1,data.tobytes()))
        self.ink.build_mipmaps()
        self.ink.repeat_x=self.ink.repeat_y=False
        self.ink.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.ink.anisotropy=min(4.,c.max_anisotropy)
        self.objects['inkMap'].value=4
        self.post['source'].value=0
        self.post['depths'].value=1
        self.output['source'].value=0
        self.post['samples'].value=12
        self.post['graphics'].value=2
        self.ground['bounced'].value=5
        self.ground['bounceDepth'].value=6
        self.attrs={}
        self.color_table=np.zeros((32,4),dtype='f4')
        self.response_table=np.zeros((32,2),dtype='f4')
        for k,(_,html,r,m,t) in enumerate(cam.PALETTE):
            self.color_table[k]=[*cam.linear(html),r]
            self.response_table[k]=m,t
        self.objects['palette'].write(self.color_table)
        self.objects['response'].write(self.response_table)
        self.parts=cam.camera()
        self.operations={}
        ordered=sorted(self.parts,key=lambda a:(a.coat,a.phase,-a.param if a.coat else 0))
        data=[];tri=[];offset=0
        self.stages=[];self.ends=[0]
        self.glass0=None
        for p in ordered:
            if p.coat and self.glass0 is None:self.glass0=self.ends[-1]
            verts=np.empty((len(p.p),13),dtype='f4')
            verts[:,:3]=p.p;verts[:,3:6]=p.n
            verts[:,6:8]=cam.ink_uv(p) if p.label else p.grid
            verts[:,8:]=[p.mat,p.move,p.phase,p.feature,p.param]
            data.append(verts)
            idx=p.tri()+offset
            tri.append(idx)
            offset+=len(verts)
            if not p.coat:
                self.stages.append(p.phase);self.ends.append(self.ends[-1]+len(idx))
        self.total=sum(len(x) for x in tri)
        self.vbo=hold(c.buffer(np.concatenate(data)))
        self.ibo=hold(c.buffer(np.concatenate(tri)))
        self.obj=hold(c.vertex_array(self.objects,[(self.vbo,'3f 3f 2f 4f 1f','at','normal','grid','meta','param')],self.ibo))
        self.prgMaps={}
        for prg in [self.objects,self.ground,self.post,self.output]:
            self.prgMaps[prg]={k:prg[k] for k in prg if type(prg[k]).__name__=='Uniform'}
        c.front_face='cw'
        c.disable(gl.CULL_FACE)
        self.last=None
    def release(self):
        for r in reversed(self.resources):r.release()
        self.ctx.release()
    def __enter__(self):return self
    def __exit__(self,*args):self.release()
    def set(self,prg,d):
        for key,u in self.prgMaps[prg].items():
            if key in d:u.value=d[key]
    def evaluated(self,key):
        """Actual evaluated Bevel and Cylinder meshes from the 5.2 session."""
        if key in self.operations:return self.operations[key]
        source=PROJECT/'source'/'bevel-evaluated.npz'
        with np.load(source) as bundle:value=bundle[key]
        verts=np.zeros((len(value),13),dtype='f4')
        if key.startswith('relief'):
            verts[:,:6]=value
            verts[:,8:]=[cam.M['Chalk'],0,0,1,0]
        else:
            basis=np.asarray(cam.FRONT)
            pos=value[:,:3]@basis+np.array((8.5,-18.05,-1.45))
            verts[:,:3]=pos
            verts[:,3:6]=value[:,3:6]@basis
            verts[:,8:]=[cam.M['Bead blasted'],0,2.7,18,0]
            rad=np.linalg.norm(pos[:,[0,2]]-np.array((8.5,-1.45)),axis=1)
            radii=rad.reshape(-1,3)
            depths=pos[:,1].reshape(-1,3)
            ri=radii.max(axis=1)<28.
            front=depths.max(axis=1)<-20.1
            base=depths.min(axis=1)>-16.
            section=np.where(ri,np.where(base,1,3),np.where(front,2,np.where(base,5,4)))
            verts[:,12]=np.repeat(section,3)
        vbo=self.ctx.buffer(verts)
        obj=self.ctx.vertex_array(self.objects,[(vbo,'3f 3f 2f 4f 1f','at','normal','grid','meta','param')])
        self.resources.extend((vbo,obj))
        self.operations[key]=obj
        return obj
    def gui(self,frame=None):
        self.has_graphics=frame is not None
        if self.has_graphics:
            self.graphics.write(frame,alignment=1)
            self.graphics.use(2)
    def layer(self,p:Pose,weight,jitter):
        s=self.s
        c=self.ctx
        ex,ey,ez=p.axes
        uniforms=dict(res=(self.w,self.h),origin=(p.dest[0]*s+jitter[0],p.dest[1]*s+jitter[1]),
            target=tuple(p.aim),sx=s,focal=p.focal*s,dist=p.dist,eye=tuple(p.position),
            ex=tuple(ex),ey=tuple(ey),ez=tuple(ez),size=tuple(p.size),phase=p.stage,shade=p.shade,
            floorZ=p.floor,uiScale=p.ui,action=(p.slide,p.cell,math.radians(p.focus),p.press),
            timing=(math.radians(p.iris),math.radians(p.dial),p.array,p.bevel),
            surface=(p.key,p.fill,p.rim,p.rough),grip=tuple(p.grip),pitch=p.el,
            workflow=(p.split,p.edit,0.,p.swing),selected=p.chosen,extend=p.extend,
            unfold=p.unfold,operation=(float(p.segments),float(p.form),p.inset,p.extrude),
            gridScale=p.grid,fadeGrid=p.gridOpacity,ground=tuple(p.ground),
            solidTint=p.tone,editLens=p.lensEdit,gripMetal=p.metal,showInk=p.ink,
            spring=p.flash,edgeWidth=p.edge*s*p.ui if p.chosen else 0.,
            aperture=p.aperture,focalPlane=p.dist+p.focusOff,cavity=p.cavity,ridge=p.ridge,weight=weight,
            press=p.exposure,accent=p.accent,samples=p.lensSamples,grain=p.grain,
            vignette=p.vignette,glow=p.glow,grainDepth=p.tooth,
            leafLight=p.leafLight,uiActive=int(self.has_graphics),
            photo=(p.tabletop,p.lightRail,p.opening,p.graphite),laminate=p.laminate,
            railPower=p.silkPower)
        if p.laminate>.001 and p.tabletop>.001:
            # Reflection is rendered from the true mirrored optical center.
            # At the floor, the original and reflected rays meet exactly.
            mirror=dict(uniforms)
            for attr in ('eye','target','ex','ey','ez'):
                x,y,z=uniforms[attr]
                mirror[attr]=(x,y,(2.*p.floor if attr in ('eye','target') else 0.)-z)
            self.mirror.use()
            self.mirror.clear(0.,0.,0.,0.,depth=1.)
            c.disable(gl.BLEND)
            c.enable(gl.DEPTH_TEST)
            c.depth_func='<='
            self.ink.use(4)
            self.set(self.objects,mirror)
            count=self.ends[bisect.bisect_right(self.stages,p.stage+1e-6)]
            self.obj.render(vertices=count)
        self.bounced.use(5)
        self.bounceDepth.use(6)
        self.geo.use()
        c.disable(gl.BLEND | gl.DEPTH_TEST)
        self.geo.clear(0.,0.,0.,0.,depth=1.)
        self.set(self.ground,uniforms)
        self.full[self.ground].render(vertices=3)
        c.enable(gl.DEPTH_TEST)
        c.depth_func='<='
        self.ink.use(4)
        self.set(self.objects,uniforms)
        count=self.ends[bisect.bisect_right(self.stages,p.stage+1e-6)]
        if p.segments and p.stage==0:
            self.evaluated('relief'+str(int(p.segments))).render()
        elif count:self.obj.render(vertices=count)
        if p.form:self.evaluated('cylinder' if p.form==1 else 'socket').render()
        if p.stage>=6.65:
            if p.shade>.5:
                c.enable(gl.BLEND)
                c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE
                self.geo.depth_mask=False
            self.obj.render(vertices=self.total-self.glass0,first=self.glass0)
            self.geo.depth_mask=True
        c.disable(gl.DEPTH_TEST)
        self.blend.use()
        c.enable(gl.BLEND)
        c.blend_func=gl.ONE,gl.ONE
        self.color.use(0)
        self.depth.use(1)
        self.set(self.post,uniforms)
        self.full[self.post].render(vertices=3)
        self.last=uniforms
    def reset(self):
        self.blend.use()
        self.blend.clear(0.,0.,0.,0.)
        self.has_graphics=False
    def result(self,rgba=True):
        self.ctx.disable(gl.DEPTH_TEST | gl.BLEND)
        self.frame.use()
        self.sum.use(0)
        self.set(self.output,self.last)
        self.full[self.output].render(vertices=3)
        data=self.frame.read(components=4,alignment=1)
        arr=np.frombuffer(data,dtype='u1').reshape(self.h,self.w,4)
        return arr if rgba else arr[:,:,:3]
    def render(self,p,n=1,rgba=True):
        self.reset()
        states=p if isinstance(p,list) else [p]*n
        for state,jog in zip(states,jitters(len(states))):self.layer(state,1./len(states),jog)
        return self.result(rgba)
    def save(self,p,path,n=4):
        t=time.perf_counter()
        arr=self.render(p,n)
        Image.fromarray(arr).save(path,compress_level=2)
        print(path.name,f'{time.perf_counter()-t:.2f}s',flush=True)

@lru_cache(maxsize=32)
def jitters(n):
    if n==1:return ((0.,0.),)
    if n==2:return ((.25,-.25),(-.25,.25))
    if n==3:return ((-.32,.17),(.02,-.31),(.30,.14))
    if n==4:return ((-.375,-.125),(.125,-.375),(.375,.125),(-.125,.375))
    if n==8:return tuple((x/16,y/16) for x,y in [(1,-3),(-1,3),(5,1),(-3,-5),(-5,5),(-7,-1),(3,7),(7,-7)])
    a=np.asarray([(((i+.5)*.754877666)%1,((i+.5)*.569840296)%1) for i in range(n)])
    return tuple(map(tuple,a-np.mean(a,axis=0)))

