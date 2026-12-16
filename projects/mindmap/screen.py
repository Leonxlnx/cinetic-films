"""Premultiplied layers, power-law exposure blending and Rec.709 delivery."""
from glyph import *
from dataclasses import dataclass
import moderngl as gl
import math,subprocess as sp,time
from functools import lru_cache

VERTEX="""#version 430
out vec2 uv0;
void main(){
    vec2 q=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(q*2.-1.,0.,1.);uv0=q;
}"""
def settings(program,**values):
    for k,v in values.items():
        if k not in program:continue
        if isinstance(v,np.ndarray):program[k].write(np.ascontiguousarray(v.T,dtype='f'))
        else:program[k].value=v
def raw(ctx,data,mips=False):
    h,w=data.shape[:2]
    n=1 if data.ndim==2 else data.shape[2]
    tex=ctx.texture((w,h),n,np.ascontiguousarray(data),dtype='f2' if data.dtype==np.float16 else 'f1')
    tex.repeat_x=tex.repeat_y=False
    if mips:tex.build_mipmaps()
    return tex
def target(ctx,w,h,format='f2'):
    tex=ctx.texture((w,h),4,dtype=format)
    tex.repeat_x=tex.repeat_y=False
    return tex,ctx.framebuffer([tex])
class Stage:
    def __init__(self,width=960,precision='f2'):
        guard.budget(C,10)
        self.w=width;self.h=height=width*9//16
        self.ctx=ctx=gl.create_standalone_context(require=430)
        print(width,height,ctx.info['GL_RENDERER'],flush=True)
        self.base,self.play=target(ctx,width,height,precision)
        self.output,self.final=target(ctx,width,height,'f1')
        self.passes={}
        self.burn=self.pipeline(source('burn.frag'))
        self.photo={}
    def pipeline(self,fs):
        program=self.ctx.program(vertex_shader=VERTEX,fragment_shader='#version 430\n'+fs)
        return program,self.ctx.vertex_array(program,[])
    def load(self,name,blocks):
        if name not in self.passes:self.passes[name]=self.pipeline('\n'.join(source(f) for f in blocks))
        return self.passes[name]
    def texture(self,name,maker,mips=False):
        if name not in self.photo:self.photo[name]=raw(self.ctx,maker(),mips)
        return self.photo[name]
    def draw(self,fn,target,samplers={},**values):
        target.use()
        program,vao=fn
        for i,(name,tex) in enumerate(samplers.items()):
            tex.use(i)
            if name in program:program[name].value=i
        settings(program,size=target.size,**values)
        vao.render(gl.TRIANGLES,vertices=3)
    def begin(self):
        self.play.use()
        self.play.clear(0,0,0,0)
        self.ctx.enable_only(gl.BLEND)
        self.ctx.blend_func=gl.ONE,gl.ONE
    def finish(self,f):
        self.ctx.disable(gl.BLEND)
        self.draw(self.burn,self.final,{'film':self.base},frameID=int(f))
        return self.final.read()
    def still(self,samples,f):
        self.begin()
        for b,j,v in samples:self.sample(b,j,v)
        return np.frombuffer(self.finish(f),np.uint8).reshape((self.h,self.w,3))[:,:,::-1]
@lru_cache(maxsize=32)
def lattice(n):
    if n==1:return ((0.,0.,0.),)
    steps=[j for j in range(1,n) if math.gcd(j,n)==1]
    h=min(steps,key=lambda i:abs(i/n-.61803399))
    k=min(steps,key=lambda i:abs(i/n-.288675))
    def point(j):return (j+.5)/n-.5
    return tuple((point(j),point((j*h+n//3)%n),point((j*k+n//4)%n)) for j in range(n))
def encode(path,width=1920,height=1080,crf=16.,preset='fast',profile='high',level='4.2',fps=60):
    color='color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=limited'
    flags='accurate_rnd+full_chroma_int+full_chroma_inp'
    vf=f'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags={flags},format=yuv420p,setsar=1,setparams={color}'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','1','-filter_threads','2',
         '-f','rawvideo','-s',f'{width}x{height}','-pix_fmt','rgb24','-r',str(fps),'-i','-',
         '-vf',vf,'-an','-c:v','libx264','-preset',preset,'-threads:v','5','-crf',str(crf),
         '-profile:v',profile,'-level:v',level,'-fps_mode','passthrough',
         '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:force-cfr=1',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-video_track_timescale','60000','-movflags','+faststart+write_colr',str(path)]
    return sp.Popen(cmd,stdin=sp.PIPE)

