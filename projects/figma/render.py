"""Offline compositor for Court No. 1 · Skia print, GL felt, linear-shutter accumulation."""
from common import *
import moderngl as gl
import time, argparse, subprocess as sp, uuid
from dataclasses import dataclass

def read(name):return (HERE/name).read_text(encoding="utf-8")
def source(f):return read(f).replace('#include ball',read('ball.glsl'))
VERT='''#version 430
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p;gl_Position=vec4(p*2.-1.,0.,1.);
}'''
BASE='''#version 430
uniform sampler2D canvas;
uniform sampler2D textile;
uniform vec2 res;
uniform vec4 paperA;
uniform vec4 paperB;
uniform vec2 depth;
in vec2 uv;
out vec4 outColor;
vec3 printTexture(vec3 c,vec4 sheet,float h){
    if(sheet.z<=.0)return c;
    vec2 p=(uv*vec2(1920.,1080.)-sheet.xy)/sheet.z;
    vec2 dx=vec2(1920./res.x/(sheet.z*1024.),0.);
    vec2 dy=dx.yx;
    float ink=textureGrad(textile,p/1024.,dx,dy).g-.496;
    float gain=.38*sheet.w*clamp(pow(1024.*dx.x,.29),1.,1.61);
    if(p.x<0.||p.y<0.||p.x>1920.||p.y>h)return c;
    return mix(c,vec3(step(0.,ink)),gain*abs(ink));
}
void main(){
    outColor=texture(canvas,uv).bgra;
    outColor.rgb=printTexture(outColor.rgb,paperA,depth.x);
    outColor.rgb=printTexture(outColor.rgb,paperB,depth.y);
}'''
COMPOSE='''#version 430
uniform sampler2D photo;
uniform sampler2D art;
uniform int overlay;
uniform float weight;
uniform float rack;
in vec2 uv;
out vec4 outColor;
void main(){
    vec3 a=texture(photo,uv).rgb;
    if(rack>.002){
        float s=max(1.,16.*rack*float(textureSize(photo,0).x)/1920.);
        float level=log2(s);
        vec2 shift=s/vec2(textureSize(photo,0))*.54;
        vec3 b=textureLod(photo,uv,level).rgb*.24;
        b+=textureLod(photo,uv+shift,level).rgb*.19;
        b+=textureLod(photo,uv-shift,level).rgb*.19;
        b+=textureLod(photo,uv+shift*vec2(1.,-1.),level).rgb*.19;
        b+=textureLod(photo,uv-shift*vec2(1.,-1.),level).rgb*.19;
        a=mix(a,b,min(1.,rack*3.));
        a=mix(a,vec3(.959),.23*rack);
    }
    if(overlay==1){
        vec4 b=texture(art,uv).bgra;
        a=b.rgb+(1.-b.a)*a;
    }
    outColor=vec4(a*(.45+.55*a)*weight,1.);
}'''
FINISH='''#version 430
uniform sampler2D image;
uniform float seed;
in vec2 uv;
out vec4 outColor;
layout(std430,binding=0)buffer Flags{uint err;};
void main(){
    vec3 a=texture(image,uv).rgb;
    if(any(isnan(a))||any(isinf(a)))atomicAdd(err,1u);
    a=(sqrt(max(vec3(.0),.2025+2.2*a))-.45)/1.1;
    float d=fract(52.982*fract(dot(vec3(gl_FragCoord.xy,seed),vec3(.06711056,.00583715,.0000332))));
    a+=(d-.50)*.0053;
    outColor=vec4(a,1.);
}'''
@dataclass
class Sphere:
    x:float
    y:float
    rx:float
    ry:float
    ax:float=11.
    ay:float=-18.
    az:float=5.
    blue:float=1.
    lift:float=1.
    pitch:float=0.
    lens:float=6.
    crop:tuple=(-9999.,-9999.,9999.,9999.)
    squash:float=1.
    up:tuple=(0.,-1.,0.)
    key:tuple=(-.535,-.73,.426)
    def uniforms(self):
        return dict(sphere=(self.x,self.y,self.rx,self.ry),
                    spin=tuple(mat(self.ax,self.ay,self.az).T.ravel()),
                    lens=self.lens,pitch=radians(self.pitch),inkBlue=self.blue,lift=self.lift,crop=self.crop,
                    squash=self.squash,up=self.up,light=self.key)
    def visible(self):
        r=max(self.rx,self.ry)*1.08*max(self.squash,1/sqrt(self.squash))
        return r>.03 and self.x+r>0 and self.y+r>0 and self.x-r<1920 and self.y-r<1080
    def bounds(self,scale,width,height):
        z=max(self.rx,self.ry)*1.08*max(self.squash,1/sqrt(self.squash))
        a,b,d,e=self.crop
        l=max(0,floor(max(a,self.x-z)*scale)-1)
        t=max(0,floor(max(b,self.y-z)*scale)-1)
        r=min(width,ceil(min(d,self.x+z)*scale)+1)
        f=min(height,ceil(min(e,self.y+z)*scale)+1)
        return l,t,r-l,f-t

class Layer:
    def __init__(self,w,h):
        self.pixel=np.zeros((h,w,4),np.uint8)
        info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.pixel,w*4)
        self.c=self.surface.getCanvas()
        self.c.scale(w/1920,w/1920)
    def begin(self):
        self.c.save()
        self.c.clear(0)
    def end(self):
        self.c.restoreToCount(1)

class Plate:
    """Render a vector plate in the current GL context, with explicit ownership."""
    def __init__(self,ctx,gr,tex,w,h,samples):
        self.ctx=ctx
        self.resolved=ctx.framebuffer([tex])
        self.buffer=ctx.renderbuffer((w,h),4,samples=samples)
        self.msaa=ctx.framebuffer([self.buffer])
        # 0x8058 is GL_RGBA8. A top-left Skia surface writes row zero into
        # the first row of the texture, just like our RGB output pipe.
        info=sk.GrGLFramebufferInfo(self.msaa.glo,0x8058)
        self.target=sk.GrBackendRenderTarget(w,h,samples,0,info)
        self.surface=sk.Surface.MakeFromBackendRenderTarget(
            gr,self.target,sk.kTopLeft_GrSurfaceOrigin,sk.kRGBA_8888_ColorType,None)
        if self.surface is None:raise RuntimeError('Skia could not wrap the vector plate.')
        self.c=self.surface.getCanvas()
        self.c.scale(w/1920,w/1920)
    def begin(self):
        self.c.save()
        self.c.clear(0)
    def end(self):
        self.c.restoreToCount(1)
        self.surface.flushAndSubmit()
    def resolve(self):
        self.ctx.copy_framebuffer(self.resolved,self.msaa)
    def close(self):
        self.c=None;self.surface=None;self.target=None
        self.msaa.release();self.buffer.release();self.resolved.release()

class Stage:
    def __init__(self,width=960,quality=0,vectors='raster'):
        w,h=self.w,self.h=width,width*9//16
        self.q=quality
        self.scale=w/1920.
        ctx=self.ctx=gl.create_standalone_context(require=430)
        print(w,h,ctx.info['GL_RENDERER'],flush=True)
        self.gr=None
        if vectors=='gl':
            self.gr=sk.GrDirectContext.MakeGL()
            if self.gr is None:raise RuntimeError('Skia GL is unavailable. Use --vectors raster.')
            self.gr.setResourceCacheLimit(144*1024*1024)
        self.flag=ctx.buffer(data=bytes(4));self.flag.bind_to_storage_buffer(0)
        self.draws={}
        def p(k,fs,vs=VERT,**keys):
            prog=ctx.program(vertex_shader=vs,fragment_shader=fs)
            for name,val in keys.items():
                if name in prog:prog[name].value=val
            self.draws[k]=(prog,ctx.vertex_array(prog,[]))
        p('base',BASE.replace('.bgra','.rgba') if self.gr else BASE,canvas=0,textile=1,res=(w,h))
        p('court',source('court.frag'),textile=1)
        p('ball',source('ball.frag'),res=(w,h),textile=1)
        p('fiber',source('fiber.frag'),source('fiber.vert'),res=(w,h))
        p('compose',COMPOSE.replace('.bgra','.rgba') if self.gr else COMPOSE,photo=2,art=3)
        p('finish',FINISH,image=4)
        def tex(k,dtype='f1',data=None,detail=False):
            tex=ctx.texture((w,h) if data is None else data.shape[1::-1],4,data=data,dtype=dtype)
            tex.repeat_x=tex.repeat_y=detail
            tex.filter=(gl.NEAREST,gl.NEAREST)
            if detail:
                tex.build_mipmaps();tex.anisotropy=4 if self.q else 2
            tex.use(k)
            return tex
        self.base=tex(0)
        self.textile=tex(1,data=textures(),detail=True)
        self.one=tex(2);self.fb=ctx.framebuffer([self.one])
        self.overlay=tex(3)
        self.accum=tex(4,dtype='f2');self.ab=ctx.framebuffer([self.accum])
        self.final=tex(5);self.out=ctx.framebuffer([self.final])
        if self.gr:
            samples=min(ctx.info['GL_MAX_SAMPLES'],8 if self.q>=2 else 4 if self.q else 2)
            self.layers=tuple(Plate(ctx,self.gr,tex,w,h,samples) for tex in (self.base,self.overlay))
        else:self.layers=(Layer(w,h),Layer(w,h))
        self.c=self.layers[0].c
        self.top=self.layers[1].c
        self.has_top=False
        self.balls=[]
        self.prints=[]
        self.ground=None
        self.rack=0.
        self.center=0.
        self.bench={k:0. for k in ('budget','vector','paint','readback','pipe','yield')}
        self.observed=0
        self.rig=None
        self.racquet=None
    def close(self):
        if self.gr:
            self.c=None;self.top=None
            for plate in self.layers:plate.close()
            self.gr.releaseResourcesAndAbandonContext()
            self.gr=None
    def resume(self):
        """Take the GL context back from Ganesh, then resolve the vector plates."""
        ctx=self.ctx
        ctx.enable_only(gl.NOTHING)
        ctx.disable_direct(0x0B90) # Stencil test
        ctx.disable_direct(0x8DB9) # sRGB conversion
        ctx.scissor=None
        ctx.multisample=True
        if self.ground is None or self.chalk:self.layers[0].resolve()
        if self.has_top:self.layers[1].resolve()
        for i,k in enumerate([self.base,self.textile,self.one,self.overlay,self.accum]):k.use(i)
        self.flag.bind_to_storage_buffer(0)
    def elapsed(self,label,a):
        b=time.perf_counter()
        self.bench[label]+=b-a
        return b
    @property
    def fg(self):
        if not self.has_top:
            self.layers[1].begin()
            self.has_top=True
        return self.top
    def ball(self,x,y,r,ry=None,ax=11.,ay=-18.,az=5.,studio=0.,**args):
        if self.ground is not None:
            p=self.ground
            basis=np.asarray(p['basis']).reshape(3,3)
            basis=basis*np.array([[1.],[-1.],[-1.]])
            # A moderate fill on the camera side keeps the neon legible in shade.
            key=(basis@p['sun'])*.61+np.array((-.535,-.73,.426))*.39
            key=key/np.linalg.norm(key)
            if studio:key=mix(key,np.array((-.535,-.73,.426)),studio)
            args.update(squash=p['squish'][1],up=tuple(basis[:,1]),key=tuple(key))
        ball=Sphere(x,y,r,ry if ry is not None else r,ax=ax,ay=ay,az=az,**args)
        if ball.visible():self.balls.append(ball)
    def paper(self,x,y,z,o=.44,h=1080.):
        self.prints.append(((x,y,z,o),h))
    def draw(self,k,vertices=3,instances=1,**keys):
        prog,obj=self.draws[k]
        for name,val in keys.items():
            if name in prog:prog[name].value=val
        obj.render(vertices=vertices,instances=instances)
    def sub(self,fn,b,weight):
        tick=time.perf_counter()
        self.balls=[]
        self.prints=[]
        self.ground=None
        self.chalk=False
        self.rack=0.
        self.racquet=None
        self.has_top=False
        if self.gr:self.gr.resetContext()
        self.layers[0].begin()
        fn(self,b)
        self.layers[0].end()
        if self.has_top:self.layers[1].end()
        if self.gr:self.resume()
        tick=self.elapsed('vector',tick)
        glx=self.ctx
        if self.racquet is not None:
            if self.rig is None:
                from racquet import Rig
                self.rig=Rig(glx,self.w,self.h,self.q)
            self.rig.buffer.use()
            self.rig.buffer.clear()
        else:self.fb.use()
        if self.ground is None:
            if not self.gr:self.base.write(self.layers[0].pixel)
            forms=self.prints+[((0.,0.,0.,0.),0.)]*2
            self.draw('base',paperA=forms[0][0],paperB=forms[1][0],depth=(forms[0][1],forms[1][1]))
        else:
            self.draw('court',**self.ground)
            if self.chalk:
                # The receding chips sit between the painted line and the ball.
                if not self.gr:self.base.write(self.layers[0].pixel)
                glx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
                glx.enable(gl.BLEND)
                self.draw('base',paperA=(0.,)*4,paperB=(0.,)*4,depth=(0.,0.))
                glx.disable(gl.BLEND)
        if self.racquet is not None:self.rig.draw(self.racquet,self.fb)
        if self.balls:
            glx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            glx.enable(gl.BLEND)
            for ball in self.balls:
                region=ball.bounds(self.scale,self.w,self.h)
                if min(region[2:])<=0:continue
                glx.scissor=region
                u=ball.uniforms()
                self.draw('ball',**u)
                r=(ball.rx+ball.ry)*.5*self.scale
                if r>36.:
                    fibers=round(min(320000,91000+max(0.,r-100.)*232.)*(1 if self.q else .24))
                    self.draw('fiber',vertices=6,instances=fibers,**u)
            glx.disable(gl.BLEND);glx.scissor=None
        if self.has_top and not self.gr:self.overlay.write(self.layers[1].pixel)
        if self.rack>.002:self.one.build_mipmaps(max_level=5)
        self.ab.use()
        glx.blend_func=gl.ONE,gl.ONE
        glx.enable(gl.BLEND)
        self.draw('compose',weight=weight,overlay=int(self.has_top),rack=float(self.rack))
        glx.disable(gl.BLEND)
        self.elapsed('paint',tick)
    def photo(self,fn,b,n=1,spread=None):
        self.center=b
        if spread is None:
            from edit import exposure
            spread=exposure(b)
        self.ab.use();self.ab.clear()
        for i in range(n):
            self.sub(fn,b+((i+.5)/n-.5)*(spread/FPS/B),1/n)
        tick=time.perf_counter()
        self.out.use();self.draw('finish',seed=float(b*FPS*B))
        picture=self.out.read(components=3,alignment=1)
        if self.gr:
            status=self.ctx.error
            if status!='GL_NO_ERROR':raise RuntimeError(f'{status} at beat {b:.5f}')
        self.ctx.memory_barrier(gl.BUFFER_UPDATE_BARRIER_BIT)
        if self.flag.read()!=bytes(4):raise FloatingPointError(f'Invalid highlight at beat {b:.5f}')
        self.elapsed('readback',tick)
        return picture
    def still(self,fn,b,path,n=1):
        p=np.frombuffer(self.photo(fn,b,n),np.uint8).reshape((self.h,self.w,3))
        if not cv.imwrite(str(path),cv.cvtColor(p,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,97]):raise IOError(path)
    def film(self,fn,shutter,file,fps,start,end,crf,samples,cap=0.,observe=None):
        if Path(file).exists():raise FileExistsError(file)
        p=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{self.w}x{self.h}','-r',str(fps),'-i','pipe:0','-an','-filter_threads','2','-vf','scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','fast','-threads','5','-crf',str(crf),'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(file)],stdin=sp.PIPE)
        st=time.time()
        cpu0=time.process_time()
        last_report=st
        def report(frame):
            now=time.time()
            n=frame-start+1
            averages=' '.join(f'{k}={v*1000/n:.1f}' for k,v in self.bench.items())
            print(f' f {frame}/{end}    {n/max(.001,now-st):.2f} fps   '+guard.report(ROOT)+
                  f' | avg ms {averages} CPU={(time.process_time()-cpu0)*1000/n:.1f}',flush=True)
        try:
            for i in range(start,end):
                tick=time.perf_counter()
                guard.budget(ROOT)
                beg=self.elapsed('budget',tick)
                b=i/fps/B
                n=samples or shutter(b,self.q)
                data=self.photo(fn,b,n)
                if observe is not None:observe(i,data)
                tick=time.perf_counter()
                p.stdin.write(data)
                tick=self.elapsed('pipe',tick)
                time.sleep(min(.065,(time.perf_counter()-beg)*.12))
                self.elapsed('yield',tick)
                now=time.time()
                stop=cap>0 and now-st>=cap
                if i in (start,start+9,end-1) or now-last_report>35 or stop:
                    report(i)
                    last_report=now
                if stop:break
        finally:
            p.stdin.close();e=p.wait()
            if e:raise RuntimeError('ffmpeg exited '+str(e))
        return i+1

def checkpoints(stage,fn,shutter,args):
    """Render independent shots on the same clock, committing verified parts.

    The first and last two pictures of every shot plus selected critical
    frames are retained before 4:2:0 conversion. Each source image can be
    compared with its actual decoded presentation frame after assembly.
    """
    from collections import deque
    sys.path.append(str(ROOT))
    from segments import inspect
    dest=Path(args.o).resolve()
    proof=dest/'witness'
    proof.mkdir(exist_ok=True)
    hot={8,58,60,180,214,314,421,518,584,707,722,760,821,844,918,963,1032,
         1069,1181,1183,1218,1235,1417,1519,1521,1524,1632,1717,1825,
         2013,2033,2034,2035,2036,2037,2038,2040,2204,2262,2349,2468,2516}
    recent=deque(maxlen=2)
    def save(i,raw):
        image=np.frombuffer(raw,np.uint8).reshape((stage.h,stage.w,3))
        if not cv.imwrite(str(proof/f'{i:04d}.png'),image[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,1]):
            raise IOError(f'Cannot write the reference for frame {i}.')
    def observe(i,raw):
        recent.append((i,raw))
        if i<start+2 or i in hot:save(i,raw)
    timer=time.monotonic()
    start=args.start
    for stop in args.checkpoints:
        if stop<=start:raise ValueError('Checkpoint boundaries must increase.')
        left=args.cap-(time.monotonic()-timer) if args.cap else 0.
        if args.cap and left<15. and start>args.start:break
        path=dest/f'frame-{start:04d}.mp4'
        if path.exists():raise FileExistsError(path)
        pending=dest/f'pending-{start:04d}-{uuid.uuid4().hex[:8]}.mp4'
        recent.clear()
        stage.bench={k:0. for k in stage.bench}
        end=stage.film(fn,shutter,str(pending),args.fps,start,stop,args.crf,args.n,left,observe)
        for i,raw in recent:save(i,raw)
        if inspect(pending,args.w,args.fps)!=end-start:raise ValueError('Checkpoint count differs from the renderer.')
        if path.exists():raise FileExistsError(path)
        pending.rename(path)
        print(f'Verified frames {start} through {end-1}',flush=True)
        if end<stop:break
        start=end

def test(g,b):
    c=g.c
    c.clear(color(COURT))
    line(c,0,500,1920,970,146,CHALK)
    g.paper(0,0,1.8,.85)
    oval(c,1080,818,628,214,0x000010,.65,6)
    g.ball(948,493,415,ax=18.,ay=b,az=-24.)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('-w',type=int,default=960)
    p.add_argument('-q',type=int,default=0)
    p.add_argument('-b',type=float,nargs='+')
    p.add_argument('-o',default=str(S/'still'))
    p.add_argument('--fps',type=int,default=FPS)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int,default=0)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('-n',type=int,default=0)
    p.add_argument('--study',action='store_true')
    p.add_argument('--vectors',choices=['gl','raster'],default='raster')
    p.add_argument('--cap',type=float,default=0.,help='Finish this part on a frame boundary after this many seconds')
    p.add_argument('--checkpoints',nargs='+',type=int,help='Exclusive ends for a group of independently encoded shots')
    a=p.parse_args()
    if a.study:
        frame=test
        shutter=lambda b,q:1
    else:from edit import frame,shutter
    studio=Stage(a.w,a.q,a.vectors)
    try:
        if a.b:
            for b in a.b:
                guard.budget(ROOT)
                studio.still(frame,b,f'{a.o}{b:g}.jpg',a.n or 1)
        elif a.checkpoints:checkpoints(studio,frame,shutter,a)
        else:studio.film(frame,shutter,a.o,a.fps,a.start,a.end or round(LENGTH*a.fps),a.crf,a.n,a.cap)
    finally:studio.close()
