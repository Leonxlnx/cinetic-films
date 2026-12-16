"""Before It Pops / render small, replayable optical scenes without a desktop.

All jobs that instantiate the OpenGL context must be admitted by queue_run.py.
Scenes are fragments in a common stage with analytical projection. Coordinates
are in 1920 x 1080 reference pixels, y down, +z toward the camera. The y axis
is reversed only at the API boundary, so arrays arrive in raster order.
"""
from machine import *
import numpy as np
from pathlib import Path
from PIL import Image
import moderngl as gl
import time,os,json,math
from functools import lru_cache
from lens import spectral_lut,flow
import queue_run
from math import sin,cos,pi,sqrt
from dataclasses import dataclass

def admitted():
    ticket=queue_run.active()
    ancestors=[os.getpid()]+[p.pid for p in guard.psutil.Process().parents()]
    return any(t['name']=='perplexity' and t.get('child',[None])[0] in ancestors for _,t in ticket)
def require_gate():
    if not admitted():raise RuntimeError('Queue this production from the workspace. See README.md.')
    guard.budget(P,10)
VERT="""#version 330
void main(){
    gl_Position=vec4((gl_VertexID==1)?3.:-1.,(gl_VertexID==2)?3.:-1.,0.,1.);
}"""
DEFAULTS=dict(center=(960.,540.),radius=415.,time=2.2,pose=.05,light=0.,
              dark=0.,seed=1,shift=0.,uniformity=0.,pop=0.,squeeze=0.,grain=1.,exposure=1.,
              aim=(-.19,-.49),control=(0.,0.,0.,0.),extra=(0.,0.,0.,0.), style=0, shutter=0.,
              thrust=(0.,0.,0.,0.),quality=1,backdrop=1.,polish=0., viewport=(1920.,1080.))
class Stage:
    def __init__(self,width=1920,height=1080):
        require_gate()
        self.ctx=c=gl.create_standalone_context(require=330)
        print(c.info["GL_RENDERER"],c.info["GL_VERSION"],flush=True)
        self.spectral=c.texture((1408,96),3,spectral_lut().tobytes(),dtype="f2")
        self.spectral.repeat_x=self.spectral.repeat_y=False
        self.field=c.texture((512,512),4,flow().tobytes(),dtype="f2")
        self.field.build_mipmaps()
        self.random=c.texture((512,512),4,np.random.default_rng(746).integers(0,256,(512,512,4),dtype='u1').tobytes())
        self.random.build_mipmaps()
        # Stable blue-leaning dither. Never animated. Only ± 0.6 levels peak.
        self.textures=[('spectrum',self.spectral),('field',self.field),('rng',self.random)]
        self.programs={}
        self.fb=None
        self.size=None
        self.resize(width,height)
        self.frames=0
    def resize(self,width,height):
        if self.size==(width,height):return
        if self.fb:
            self.fb.release();self.out.release()
        self.size=width,height
        self.out=self.ctx.texture(self.size,4)
        self.fb=self.ctx.framebuffer([self.out])
        self.fb.use()
    def load(self,name):
        if name not in self.programs:
            common=(P/'optics.glsl').read_text(encoding="utf-8-sig")
            frag=(P/(name+'.glsl')).read_text(encoding="utf-8-sig")
            prog=self.ctx.program(vertex_shader=VERT,fragment_shader=common+'\n#line 1\n'+frag)
            va=self.ctx.vertex_array(prog,[])
            self.programs[name]=(prog,va)
        return self.programs[name]
    def register(self,name,a):
        # Optional coverage mask, oriented identically to the optical world.
        if name in [n for n,_ in self.textures]:return
        t=self.ctx.texture((a.shape[1],a.shape[0]),1,np.ascontiguousarray(a).tobytes())
        t.repeat_x=False;t.repeat_y=False
        t.filter=(gl.LINEAR,gl.LINEAR)
        self.textures.append((name,t))
    def begin(self,name='orb',region=None,**kw):
        prog,va=self.load(name)
        self.fb.use()
        if region:self.ctx.scissor=region
        for i,(ident,tex) in enumerate(self.textures):
            if ident in prog:tex.use(location=i);prog[ident].value=i
        vals={**DEFAULTS,**kw,'resolution':self.size}
        for k,v in vals.items():
            if k in prog:prog[k].value=v
        va.render(mode=gl.TRIANGLES,vertices=3)
    def finish(self):
        w,h=self.size
        self.frames+=1
        if not self.frames%90:guard.budget(P,10)
        return np.frombuffer(self.fb.read(components=4,alignment=4),np.uint8).reshape(h,w,4)
    def snap(self,name='orb',**kw):
        self.begin(name,**kw)
        return self.finish()
    def partial(self,region,name,**kw):
        # Restrict tiny projected pieces to the part of the framebuffer
        # that can influence them. Every shader still uses world pixels.
        _,_,w,h=region
        try:
            self.begin(name,region=region,**kw)
            data=self.fb.read(viewport=region,components=4,alignment=4)
        finally:
            self.ctx.scissor=None
        self.frames+=1
        if not self.frames%90:guard.budget(P,10)
        return np.frombuffer(data,np.uint8).reshape(h,w,4)
    def copy(self,name='orb',**kw):return self.snap(name,**kw).copy()
    def shutdown(self):
        for p,v in self.programs.values():v.release();p.release()
        for _,q in self.textures:q.release()
        self.fb.release();self.out.release()
        self.ctx.release()

def board(name,items,width=800,cols=2,wh=(1920,1080),native=()):
    require_gate()
    s=Stage(*wh)
    h=int(round(width*wh[1]/wh[0]))
    out=Image.new("RGB",(width*cols,h*((len(items)+cols-1)//cols)),(19,22,22))
    for j,(scene,kw) in enumerate(items):
        t=time.monotonic()
        img=s.snap(scene,**kw)
        ms=1000*(time.monotonic()-t)
        if j in native:
            Image.fromarray(img).convert("RGB").save(P/'proofs'/f'{name}-{j}.png')
        out.paste(Image.fromarray(img).convert("RGB").resize((width,h),Image.Resampling.LANCZOS),(j%cols*width,j//cols*h))
        print(scene,j,round(ms,2),kw,flush=True)
    s.shutdown()
    out.save(P/'proofs'/f'{name}.jpg',quality=95,subsampling=0)
if __name__=="__main__":
    if len(sys.argv)>1:
        import ast
        for arg in sys.argv[1:]:
            kw=json.loads(Path(arg).read_text(encoding='utf-8-sig'));board(**kw)

