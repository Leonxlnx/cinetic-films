"""Stand-alone offscreen host for the Anthesis WebGL specimen."""
from pathlib import Path
import sys, time, math, json, os
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import numpy as np
import moderngl as gl
import cv2 as cv
cv.setNumThreads(1)
from dataclasses import dataclass

# Indexed rectangular patches with deterministic per-organ phyllotaxis.
ORGANS=[
    (48,64,28), # four sepals and twenty-four petals
    (36,66,1),  # stem
    (106,57,1),  # receptacle
    (8,21,208), # stamens
    (19,13,22), # embedded stigmas
    (21,14,47), # drops
]
COARSE=[(24,36,28),(24,30,1),(56,21,1),(5,13,208),(12,8,22),(10,7,47)]
GL=P/'gl'

@dataclass
class Pose:
    open:float=.77
    yaw:float=0.
    elev:float=.63
    time:float=1.
    field:float=1.255
    target:float=.31
    distance:float=5.8
    cx:float=.5
    cy:float=.461
    focal:float=.068
    aperture:float=2.8
    sun:float=0.
    tissue:float=1.
    ivory:float=0.
    paper:float=0.
    matte:float=0.
    dusk:float=0.
    exhibit:tuple=(0.,0.,0.,0.)
    ink:tuple=(0.,0.,0.,0.)
    develop:tuple=(0.,0.,0.,0.)
    window:tuple=(0.,0.,0.,0.)
    iris:tuple=(0.,0.,0.,0.)
    orbit:tuple=(0.,0.,0.,0.)

def patches(nx,ny):
    i,j=np.meshgrid(np.arange(nx),np.arange(ny))
    l=j*(nx+1)+i
    return np.ascontiguousarray(np.stack([l,l+1,l+1+nx,l+1+nx,l+1,l+2+nx],axis=-1),dtype=np.uint16)

def shader(name,high=False,sun=False,browser=False):
    if browser:out='#version 300 es\nprecision highp float;\nprecision highp int;\n'
    else:out='#version 330\n'
    if high:out+='#define HIGH_QUALITY 1\n'
    if browser:out+='#define BROWSER 1\n'
    if sun:out+='#define SUN_PASS 1\n'
    if name.endswith('.frag'):out+='#define FRAGMENT_STAGE 1\n'
    if name not in {'sky.vert','shadow.frag','record.frag','combine.frag'}:out+=(GL/'common.glsl').read_text()+'\n'
    if name=='finish.frag':out+=(GL/'pond.frag').read_text()+'\n'
    body=(GL/name).read_text()
    if name=='record.vert':
        prefix=(GL/'plant.vert').read_text().split('void main(){',1)[0]
        body='\n'.join(row for row in prefix.splitlines() if not row.startswith('out '))+'\n'+body
    if name in ('plant.vert','record.vert'):
        code='' if browser else (GL/'exhibit.glsl').read_text()
        body=body.replace('#include_exhibit',code)
        collection='' if browser else (GL/'collect.glsl').read_text()
        body=body.replace('#include_collect',collection)
    out+=body+'\n'
    if not browser:out=out.replace('highp ','')
    return out

class Garden:
    def __init__(self,w=1920,h=1080,quality=2,debug=True,cached=False):
        self.w,self.h=w,h
        ctx=self.ctx=gl.create_standalone_context(require=330)
        if debug:print('garden',w,h,quality,ctx.info.get('GL_RENDERER'),flush=True)
        self.cached=cached
        self.stack=None
        self.quality=quality
        high=quality>=2
        shadow=1536 if high else 896
        self.shadow=shadow
        self.sun_z=ctx.depth_texture((shadow,shadow))
        self.sun_z.compare_func='<='
        self.sun_z.repeat_x=False
        self.sun_z.repeat_y=False
        self.sun_z.filter=gl.LINEAR,gl.LINEAR
        self.sun=ctx.framebuffer(depth_attachment=self.sun_z)
        sz=(w,h)
        self.capture=ctx.texture(sz,4,dtype='f2')
        self.capture.filter=gl.LINEAR,gl.LINEAR
        self.capture.repeat_x=False
        self.capture.repeat_y=False
        self.camera_z=ctx.depth_texture(sz)
        self.camera_z.compare_func=''
        self.camera_z.filter=gl.NEAREST,gl.NEAREST
        self.camera_z.repeat_x=False
        self.camera_z.repeat_y=False
        ms=4 if quality>=3 else (2 if quality else 0)
        self.resolved=ctx.framebuffer((self.capture,),self.camera_z)
        if ms:
            col=ctx.renderbuffer(sz,4,samples=ms,dtype='f2')
            depth=ctx.depth_renderbuffer(sz,samples=ms)
            self.lit=ctx.framebuffer((col,),depth)
        else:self.lit=self.resolved
        self.final=ctx.framebuffer((ctx.renderbuffer(sz,4,dtype='f1'),))
        def pair(a,b,sun=False):
            return ctx.program(vertex_shader=shader(a,high,sun),fragment_shader=shader(b,high,sun))
        self.veil=pair('sky.vert','finish.frag')
        vertex='mesh.vert' if cached else 'plant.vert'
        self.sun_plant=pair(vertex,'shadow.frag',True)
        self.plant=pair(vertex,'plant.frag')
        self.mesh={}
        self.organs=ORGANS if high else COARSE
        for proc in (self.sun_plant,self.plant):
            self.mesh[proc]=[ctx.vertex_array(proc,[],ctx.buffer(patches(x,y)),index_element_size=2)
                             for x,y,n in self.organs]
        if cached:
            self.record=pair('record.vert','record.frag')
            self.recorder=ctx.vertex_array(self.record,[])
            n=sum((x+1)*(y+1)*count for x,y,count in self.organs)
            shape=(512,math.ceil(n/512))
            self.shape_table=ctx.texture(shape,4,dtype='f4')
            self.shape_table.filter=gl.NEAREST,gl.NEAREST
            self.shape_target=ctx.framebuffer((self.shape_table,))
            self.record['shapeSize'].value=shape
            self.plant['shapeAtlas'].value=4
            self.sun_plant['shapeAtlas'].value=4
            self.last_model=None
        self.fx=ctx.vertex_array(self.veil,[])
        self.plant['extinction'].value=0
        self.veil['capture'].value=1
        self.veil['depthAtlas'].value=2
        if 'scriptAtlas' in self.plant:
            from code_ink import atlas,registration
            self.plant['scriptOrigin'].value=registration()
            pic=atlas()
            self.legend=ctx.texture((pic.shape[1],pic.shape[0]),4,pic,dtype='f1')
            self.legend.repeat_x=False
            self.legend.repeat_y=False
            self.legend.build_mipmaps()
            self.legend.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            self.legend.use(3)
            self.plant['scriptAtlas'].value=3
        self.last_shadow=None
        if debug:print('init',ctx.error,flush=True)

    def geometry(self,proc,exhibit):
        base=0
        record=self.cached and proc is self.record
        for organ,(x,y,total) in enumerate(self.organs):
            index=base
            size=(x+1)*(y+1)
            base+=size*total
            n=total
            if .5<exhibit[0]<2.5:
                if organ not in (0,5):continue
                if organ==0:n=1 if exhibit[0]<1.5 else 2
            proc['grid'].value=(x,y)
            if 'organ' in proc:proc['organ'].value=organ
            if self.cached:proc['baseIndex'].value=index
            if record:self.recorder.render(gl.POINTS,vertices=size,instances=n)
            else:self.mesh[proc][organ].render(gl.TRIANGLES,instances=n)

    def show(self,p,crop=None,integration=0.):
        c=self.ctx;w,h=self.w,self.h
        if crop is None:crop=(0,0,w,h)
        x,y,sx,sy=map(float,crop)
        site=(x,h-y-sy,sx,sy)
        # Match the user's exact fractional crop even on a fast camera move.
        rect=(math.floor(site[0]),math.floor(site[1]),math.ceil(site[0]+sx)-math.floor(site[0]),math.ceil(site[1]+sy)-math.floor(site[1]))
        sxp,syp=rect[2:]
        a=p.cx*sx+site[0]-rect[0]
        b=(1.-p.cy)*sy+site[1]-rect[1]
        settings=dict(pose=(p.open,p.yaw,p.elev,p.time),
                      lens=(p.field*syp/sy,p.target,p.distance,sxp/syp),
                      shift=(a/sxp-.5,b/syp-.5,p.focal,p.aperture),
                      sheet=site,size=(w,h),sunTurn=p.sun,
                      reveal=(p.tissue,p.ivory,p.paper,p.matte),exhibit=p.exhibit,ink=p.ink,windowBox=p.window,develop=p.develop,
                      iris=p.iris,orbit=p.orbit,dusk=p.dusk,integration=integration)
        programs=(self.plant,self.sun_plant,self.veil)
        if self.cached:programs+=(self.record,)
        for prog in programs:
            for k,val in settings.items():
                if k in prog:prog[k].value=val
        model=(p.open,p.time,p.exhibit)
        if .5<p.exhibit[0]<1.5:model+=(p.ink[2],)
        if p.exhibit[0]>2.5:model+=(p.target,p.yaw,p.elev)
        if self.cached:
            if model!=self.last_model:
                c.enable_only(gl.PROGRAM_POINT_SIZE)
                self.shape_target.use()
                self.geometry(self.record,p.exhibit)
                self.last_model=model
            self.shape_table.use(4)
        c.enable_only(gl.DEPTH_TEST)
        stamp=(model,p.sun)
        if stamp!=self.last_shadow:
            self.sun.use()
            self.sun.clear(depth=1.)
            self.geometry(self.sun_plant,p.exhibit)
            self.last_shadow=stamp
        self.lit.use()
        c.viewport=rect
        self.lit.clear(0.,0.,0.,0.,depth=1.)
        self.sun_z.use(0)
        self.geometry(self.plant,p.exhibit)
        if self.lit is not self.resolved:c.copy_framebuffer(self.resolved,self.lit)
        c.disable(gl.DEPTH_TEST)
        if integration>0:
            self.stack.use()
            c.enable(gl.BLEND)
            c.blend_func=gl.ONE,gl.ONE
        else:
            self.final.use()
            self.final.clear(1.,1.,1.,1.)
        c.viewport=rect
        self.capture.use(1)
        self.camera_z.use(2)
        self.fx.render(gl.TRIANGLES,vertices=3)
        if integration>0:
            c.disable(gl.BLEND)
            return self.stack
        return self.final

    def exposed(self,poses,crop=None):
        """Integrate deformed geometry, light and matte on the GPU."""
        if len(poses)==1:return self.show(poses[0],crop)
        if not poses or any(p.iris[2]>.01 for p in poses):raise ValueError('Check shutter')
        c=self.ctx
        if self.stack is None:
            self.integrated=c.texture((self.w,self.h),4,dtype='f2')
            self.integrated.filter=gl.NEAREST,gl.NEAREST
            self.stack=c.framebuffer((self.integrated,))
            self.present=c.program(vertex_shader=shader('sky.vert'),fragment_shader=shader('combine.frag'))
            self.present['exposureSum'].value=5
            self.resolve=c.vertex_array(self.present,[])
        self.stack.use()
        self.stack.clear(0.,0.,0.,0.)
        gain=1./len(poses)
        for pose in poses:self.show(pose,crop,integration=gain)
        rect=c.viewport
        self.final.use()
        self.final.clear(1.,1.,1.,1.)
        c.viewport=rect
        self.integrated.use(5)
        self.resolve.render(gl.TRIANGLES,vertices=3)
        return self.final

    def render(self,p,crop=None,alpha=False):
        frame=self.show(p,crop)
        buf=frame.read(components=4,alignment=1)
        pixels=np.frombuffer(buf,np.uint8).reshape(self.h,self.w,4)[::-1]
        return pixels if alpha else cv.cvtColor(pixels,cv.COLOR_RGBA2BGR)

    def close(self):
        self.ctx.release()

def proofs(label='a',width=1440,quality=2):
    out=P/'review'
    guard.budget(P,10)
    r=Garden(width,round(width*9/16),quality)
    settings=[
        Pose(.84,.24,.68,2.,1.139,.28),
        Pose(.033,.13,.48,1.,.819,.36),
        Pose(.46,.13,.33,1.,1.082,.27),
        Pose(1.,3.2,1.255,5.,1.365,.143),
        Pose(.99,.52,.52,3.8,.438,.25,focal=.149,aperture=14.),
        Pose(.71,-.9,.26,6.,1.039,.263),
    ]
    for i,sp in enumerate(settings):
        st=time.monotonic()
        result=r.render(sp)
        cv.imwrite(str(out/(label+str(i)+'.jpg')),result,[cv.IMWRITE_JPEG_QUALITY,97])
        print(i,round(time.monotonic()-st,3),r.ctx.error,flush=True)
    r.close()
    print(guard.report(P),flush=True)

if __name__=='__main__':
    proofs(sys.argv[1] if len(sys.argv)>1 else 'a',*(int(arg) for arg in sys.argv[2:]))
