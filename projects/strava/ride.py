"""Macro cinematography for the Felt Climb sequence."""
from mechanics import ROOT, budget, np, build,links,glsl_defs,FRONT_TEETH,PITCH,normalize
from mechanics import r as rear_r,SPOKE,VALVE,GRAPHITE,BLACK
from math import *
from dataclasses import dataclass
import cv2 as cv
cv.setNumThreads(2)
import moderngl as gl
from time import perf_counter as clock
def bind(p,values):
    for k,v in values.items():
        if k in p:p[k].value=v
@dataclass
class Camera:
    eye:tuple=(245.,147.,241.)
    target:tuple=(4.,16.,59.)
    fov:float=22.
    bank:float=0.
    aperture:float=3.
    shift:float=0.
    grade:float=1.
    def params(self):
        toTarget=np.asarray(self.target)-self.eye
        F=normalize(toTarget)
        R=normalize(np.cross(F,[0.,1.,0.]))
        U=normalize(np.cross(R,F))
        a=radians(self.bank)
        return dict(eye=self.eye,forward=tuple(F),
               rightAxis=tuple(R*cos(a)+U*sin(a)),upAxis=tuple(U*cos(a)-R*sin(a)),
               lens=1./tan(radians(self.fov/2.)),focus=float(np.linalg.norm(toTarget))+self.shift,
               iris=self.aperture,grade=self.grade)
def samples():
    return [
        Camera((-106.,75.,161.),(-16.,34.,51.),32.,-9.,4.,-4.,1.14),
        Camera((96.,121.,125.),(71.,43.,51.),24.,8.,6.,-1.,1.06),
        Camera((185.,120.,227.),(16.,13.,42.),30.,-10.,3.,5.,1.25),
        Camera((265.,-268.,134.),(41.,-310.,10.),26.,-8.,3.,-4.,1.23),
        Camera((-168.,-197.,213.),(-78.,-260.,9.),35.,-14.,2.,6.,1.17),
        Camera((252.,209.,251.),(338.,-26.,60.),22.,13.,3.,0.,1.13),
        Camera((121.,-301.,194.),(9.,-305.,15.),30.,-5.,4.,-11.,1.21),
        Camera((-255.,65.,176.),(-167.,245.,10.),26.,7.,2.,-7.,1.3)]
class Bicycle:
    def __init__(self,width=768,ctx=None,bgtex=None,samples=0,source=None):
        self.w=width
        self.h=width*9//16
        self.size=self.w,self.h
        ctx=self.ctx=ctx or gl.create_standalone_context(require=430)
        self.ext=bgtex
        if bgtex is None:
            img=cv.imread(str(ROOT/'review'/'test1.png'))
            bgr=cv.resize(img,(512,288),interpolation=cv.INTER_AREA)
            self.ext=ctx.texture((512,288),3,cv.cvtColor(bgr,cv.COLOR_BGR2RGB).tobytes())
            self.ext.build_mipmaps()
            self.ext.repeat_x=self.ext.repeat_y=False
        pore=np.random.default_rng(77).integers(0,256,(512,512),dtype='uint8')
        self.pore=ctx.texture((512,512),1,pore.tobytes())
        self.pore.build_mipmaps()
        src=source if source is not None else (ROOT/'ride.glsl').read_text('utf8')
        def prog(v,f):
            def s(stage):
                return '#version 430\n#define '+stage+'\n'+glsl_defs()+src
            return ctx.program(vertex_shader=s(v),fragment_shader=s(f))
        self.bg=prog('QUAD','WORLD')
        self.main=prog('CYCLE','SHADE')
        self.shadow=prog('CYCLE','SUN_DEPTH')
        self.shadowMap=ctx.depth_texture((1664,1664))
        self.shadowMap.repeat_x=self.shadowMap.repeat_y=False
        self.shadowMap.compare_func='<='
        self.shadowMap.filter=(gl.LINEAR,gl.LINEAR)
        self.shadowFbo=ctx.framebuffer([],self.shadowMap)
        self.casters=[]
        self.grade=prog('QUAD','GRADE')
        self.back=ctx.vertex_array(self.bg,[])
        self.post=ctx.vertex_array(self.grade,[])
        self.geo=[]
        cached=ROOT/'cache'/'cycle2.npz'
        if cached.exists():
            z=np.load(cached)
            models=[(z[f'v{i}'],z[f'f{i}']) for i in range(3)]
        else:
            models=build()
            np.savez(cached,**{f'{k}{i}':m for i,mesh in enumerate(models) for k,m in zip(('v','f'),mesh)})
        for v,f in models:
            vbo=ctx.buffer(v.tobytes())
            ibo=ctx.buffer(f.tobytes())
            vao=ctx.vertex_array(self.main,[(vbo,'3f 3f 1f 1f','xyz','norm','material','bone')],ibo)
            caster=ctx.vertex_array(self.shadow,[(vbo,'3f 16x 1f','xyz','bone')],ibo)
            self.casters.append(caster)
            self.geo.append(vao)
            if len(self.geo)==1:
                # Sweep only the fast, narrow wheel parts during a tyre macro.
                # Preserve actual lacing, including nipple and valve silhouettes.
                points=v[f]
                radial=np.linalg.norm(points[:,:,:2],axis=2).mean(axis=1)
                mat=points[:,0,6]
                moving=(points[:,0,7]==1.)&((mat==SPOKE)|(mat==VALVE)|
                    (((mat==GRAPHITE)|(mat==BLACK))&(radial>225.)&(radial<262.4)))
                def subset(idx):
                    return ctx.vertex_array(self.main,[(vbo,'3f 3f 1f 1f','xyz','norm','material','bone')],ctx.buffer(f[idx].tobytes()))
                self.opaque=subset(~moving)
                self.spokes=subset(moving)
        self.colour=ctx.texture(self.size,4,dtype='f2')
        self.colour.repeat_x=self.colour.repeat_y=False
        self.fbo=ctx.framebuffer([self.colour],ctx.depth_renderbuffer(self.size))
        self.ms=None
        if samples>0:self.ms=ctx.framebuffer([ctx.renderbuffer(self.size,4,dtype='f2',samples=samples)],ctx.depth_renderbuffer(self.size,samples=samples))
        self.output=ctx.framebuffer([ctx.texture(self.size,4)])
        self.motion=ctx.texture(self.size,4,dtype='f2')
        self.motion.repeat_x=self.motion.repeat_y=False
        self.motion_fbo=ctx.framebuffer([self.motion],self.fbo.depth_attachment)
    def kit(self,turns):
        from shoe import equipment,rider
        if not hasattr(self,'boot'):
            v,f=equipment()
            vbo=self.ctx.buffer(v.tobytes())
            ibo=self.ctx.buffer(f.tobytes())
            self.boot=self.ctx.vertex_array(self.main,[(vbo,'3f 3f 1f 1f','xyz','norm','material','bone')],ibo)
            self.bootShadow=self.ctx.vertex_array(self.shadow,[(vbo,'3f 16x 1f','xyz','bone')],ibo)
        (c,F),(a,S)=rider(turns)
        return dict(cleatAxis=(*c,*F[:,0]),shinAxis=(*a,*S[:,0]))
    def draw(self,camera,t,pace=69.,angle=None,exposure=0.,offset=0.,solar=(0.,0.,0.,0.),shod=False):
        path=(angle if angle is not None else t*pace/60.)*PITCH*FRONT_TEETH
        ctx=self.ctx
        self.ext.use(0)
        self.pore.use(1)
        self.colour.use(2)
        count=max(3,min(42,1+ceil(abs(exposure)*PITCH*FRONT_TEETH*263./(rear_r*.38))))
        integrate=abs(exposure)>1.e-6
        params=camera.params()
        if shod:params.update(self.kit(path/(PITCH*FRONT_TEETH)))
        params.update(motion=4,motionOn=float(integrate),spin=0.,slices=float(count),solar=solar)
        params.update(res=self.size,clockTime=t,pathPos=path,pore=1,raw=2,exterior=0,zOnly=0.,occluders=3)
        for p in (self.bg,self.main,self.grade):bind(p,params)
        self.shadowFbo.use()
        self.shadowFbo.clear(depth=1.)
        params['zOnly']=1.
        bind(self.shadow,params)
        ctx.enable(gl.DEPTH_TEST)
        self.casters[0].render(gl.TRIANGLES)
        if shod:self.bootShadow.render(gl.TRIANGLES)
        for i in [0,1]:
            self.shadow['chainSide'].value=float(i)
            self.casters[1+i].render(gl.TRIANGLES,instances=links//2)
        self.shadowMap.use(3)
        f=self.ms or self.fbo
        f.use()
        f.clear(0,0,0,1,depth=1.)
        ctx.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
        self.back.render(gl.TRIANGLES,vertices=3)
        ctx.enable(gl.DEPTH_TEST)
        (self.opaque if integrate else self.geo[0]).render(gl.TRIANGLES)
        if shod:self.boot.render(gl.TRIANGLES)
        for i in (0,1):
            self.main['chainSide'].value=float(i)
            self.geo[1+i].render(gl.TRIANGLES,instances=links//2)
        ctx.disable(gl.DEPTH_TEST)
        if self.ms:ctx.copy_framebuffer(self.fbo,self.ms)
        self.colour.build_mipmaps()
        if integrate:
            self.motion_fbo.use()
            self.motion_fbo.depth_mask=False
            self.motion_fbo.clear(.0,.0,.0,.0)
            self.main['spin'].value=exposure*PITCH*FRONT_TEETH/rear_r
            self.main['spokeOffset'].value=offset*PITCH*FRONT_TEETH/rear_r
            ctx.enable(gl.DEPTH_TEST|gl.BLEND)
            ctx.blend_equation=gl.FUNC_ADD
            ctx.blend_func=gl.ONE,gl.ONE
            self.spokes.render(gl.TRIANGLES,instances=count)
            ctx.disable(gl.DEPTH_TEST|gl.BLEND)
            self.motion_fbo.depth_mask=True
            self.motion.build_mipmaps()
            self.motion.use(4)
        self.output.use()
        self.post.render(gl.TRIANGLES,vertices=3)
        return self.output
    def frame(self,*args,**kwargs):
        f=self.draw(*args,**kwargs)
        return np.frombuffer(f.read(components=3,alignment=1),'uint8').reshape((self.h,self.w,3))[::-1].copy()
if __name__=='__main__':
    budget(ROOT)
    import sys
    start=clock()
    a=Bicycle(int(sys.argv[1]) if len(sys.argv)>1 else 768,samples=2)
    print('Load seconds',clock()-start,flush=True)
    for i,c in enumerate(samples()):
        budget(ROOT)
        start=clock()
        output=a.frame(c,.172+.167*i)
        cv.imwrite(str(ROOT/'review'/f'cycle{i}.png'),cv.cvtColor(output,cv.COLOR_RGB2BGR))
        print(i,clock()-start,flush=True)

