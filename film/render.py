"""Deterministic offscreen compositor for One Rotation. Times passed to the film are beats."""
from pathlib import Path
import cv2 as cv, numpy as np, moderngl as gl, skia, subprocess as sp
import sys, time, argparse, math
from design import frame, shutter
ROOT=Path(__file__).parent
A=ROOT/'assets'
sys.path.insert(0,str(ROOT.parent/'projects'))
import guard
guard.gentle()
cv.setNumThreads(3)
def read(p):return (ROOT/p).read_text(encoding="utf-8")
VERT='''#version 430
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p;gl_Position=vec4(p*2.-1.,0.,1.);
}'''
class Studio:
 def __init__(self,width=1920,quality=1):
    w,h=self.w,self.h=width,width*9//16
    self.q=quality
    ctx=self.ctx=gl.create_standalone_context(require=430)
    print(w,h,ctx.info['GL_RENDERER'],flush=True)
    self.diagnostic=ctx.buffer(data=bytes(4))
    self.diagnostic.bind_to_storage_buffer(0)
    self.pass1=ctx.program(vertex_shader=VERT,fragment_shader=read('scene.glsl').replace('#include hardware',read('hardware.glsl')).replace('#include watch',read('watch.glsl')))
    self.filaments=ctx.program(vertex_shader=read('filaments.vert'),fragment_shader=read('filaments.frag'))
    self.field=ctx.vertex_array(self.filaments,[])
    self.pass2=ctx.program(vertex_shader=VERT,fragment_shader=read('lens.glsl'))
    self.pass3=ctx.program(vertex_shader=VERT,fragment_shader=read('print.glsl'))
    self.draw1,self.draw2,self.draw3=[ctx.vertex_array(p,[]) for p in (self.pass1,self.pass2,self.pass3)]
    def target(dtype='f2'):
        tex=ctx.texture((w,h),4,dtype=dtype)
        tex.repeat_x=tex.repeat_y=False
        return tex,ctx.framebuffer([tex])
    self.im1,self.fb1=target()
    self.im2,self.fb2=target()
    self.im3,self.fb3=target('f1')
    self.pass2['stage']=3;self.pass3['exposed']=4
    self.pass1['res']=(w,h)
    self.pass3['res']=(w,h)
    self.textures=[]
    for i,(name,fn) in enumerate([('dayMap','earth'),('nightMap','night'),('vaporMap','clouds')]):
        if name not in self.pass1:continue
        n=1 if i==2 else 3
        mode=cv.IMREAD_GRAYSCALE if n==1 else cv.IMREAD_COLOR
        if quality==0:mode+=16 if i==2 else 32
        elif i==0:mode+=16
        data=cv.imread(str(A/(fn+'.jpg')),mode)
        if n==3:data=cv.cvtColor(data,cv.COLOR_BGR2RGB)
        tx=ctx.texture(data.shape[1::-1],n,data,alignment=1)
        tx.repeat_x=True;tx.repeat_y=False
        tx.build_mipmaps();tx.anisotropy=8 if quality else 2
        tx.use(i);self.pass1[name]=i;self.textures.append(tx)
        del data
    self.ui=ctx.texture((w,h),4)
    self.ui.filter=(gl.LINEAR,gl.LINEAR);self.ui.repeat_x=self.ui.repeat_y=False
    self.pass2['art']=5
    self.arr=np.zeros((h,w,4),np.uint8)
    info=skia.ImageInfo.Make(w,h,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType)
    self.surface=skia.Surface.MakeRasterDirect(info,self.arr,w*4)
    self.c=self.surface.getCanvas()
    self.c.scale(w/1920,w/1920)
    self.ctx.blend_func=gl.ONE,gl.ONE
 def sub(self,b,weight):
    c=self.c;c.clear(0);c.save()
    state=frame(c,b)
    c.restore()
    for k,v in state.items():
        if k in self.pass1:self.pass1[k].value=v
    self.fb1.use()
    self.draw1.render(vertices=3)
    if 34.15<b<39.46:
        for k in ('globe','axis','time'):self.filaments[k].value=state[k]
        self.ctx.enable(gl.BLEND)
        self.field.render(vertices=6,instances=216*108)
        self.ctx.disable(gl.BLEND)
    self.im1.build_mipmaps(max_level=7)
    self.im1.use(3)
    self.ui.write(self.arr);self.ui.use(5)
    self.fb2.use()
    self.pass2['weight']=weight
    self.ctx.enable(gl.BLEND)
    self.draw2.render(vertices=3)
    self.ctx.disable(gl.BLEND)
 def photo(self,t,n=0):
    b=t*13/6
    self.fb2.use();self.fb2.clear()
    if not n:n=shutter(b,self.q)
    for i in range(n): self.sub(b+((i+.5)/n-.5)*(.47*13/360),1/n)
    self.fb3.use()
    self.pass3['seed']=float(t*60)
    self.im2.use(4)
    self.draw3.render(vertices=3)
    picture=self.fb3.read(components=3,alignment=1)
    self.ctx.memory_barrier(gl.BUFFER_UPDATE_BARRIER_BIT)
    if self.diagnostic.read()!=bytes(4):
        raise FloatingPointError(f'Invalid highlight at {t:.7f} s before bloom')
    return picture
 def still(self,b,path,n=1):
    data=np.frombuffer(self.photo(b*6/13,n),np.uint8).reshape((self.h,self.w,3))
    cv.imwrite(str(path),cv.cvtColor(data,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
 def film(self,file,fps,start,end,crf,samples):
    p=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{self.w}x{self.h}','-r',str(fps),'-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','fast','-threads','6','-crf',str(crf),'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(file)],stdin=sp.PIPE)
    st=time.time()
    try:
        for i in range(start,end):
            beg=time.perf_counter()
            p.stdin.write(self.photo(i/fps,samples))
            time.sleep(min(.065,(time.perf_counter()-beg)*.12))
            if i==start or i%60==0:
                print(f' f {i}/{end}    {(i-start+1)/(time.time()-st):.2f} fps   '+guard.report(ROOT),flush=True)
    finally:
        p.stdin.close();e=p.wait()
        if e:raise RuntimeError('ffmpeg exited '+str(e))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('-w',type=int,default=960)
 p.add_argument('-q',type=int,default=0)
 p.add_argument('-b',type=float,nargs='+')
 p.add_argument('-o',default='work/test')
 p.add_argument('--fps',type=int,default=60)
 p.add_argument('--start',type=int,default=0)
 p.add_argument('--end',type=int,default=0)
 p.add_argument('--crf',type=int,default=14)
 p.add_argument('-n',type=int,default=0)
 a=p.parse_args()
 studio=Studio(a.w,a.q)
 if a.b:
    for b in a.b:studio.still(b,f'{a.o}{b:g}.jpg',a.n if a.n else 1)
 else:studio.film(a.o,a.fps,a.start,a.end or 40*a.fps,a.crf,a.n)

