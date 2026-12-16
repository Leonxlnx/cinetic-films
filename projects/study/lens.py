"""Exposure at the final spatial and temporal resolution."""
from surface import *
from clockwork import *
import subprocess as sp
import time
def read(name):return (HERE/name).read_text(encoding='utf-8')
def program(ctx,vert,frag):
    return ctx.program(vertex_shader=read(vert),fragment_shader=read(frag))
class Press:
    def __init__(self,width=640,q=0,engine='gl'):
        self.w=w=width;self.h=h=width*9//16
        self.q=q
        self.engine=engine
        self.ctx=ctx=gl.create_standalone_context(require=430)
        self.vector=VectorSurface(ctx,(w,h),q) if engine=='gl' else None
        self.sheet=ctx.texture((w,h),4)
        # A long shutter may average 37 samples of one nearly white page.
        # Use full precision in the production pass so changing the number
        # of samples never quantises the stationary field a shade higher.
        self.variance=ctx.texture((w,h),4,dtype='f4' if q==2 else 'f2')
        self.collect=ctx.framebuffer([self.variance])
        self.finished=ctx.texture((w,h),4)
        self.out=ctx.framebuffer([self.finished])
        self.meter=program(ctx,'quad.vert','project.frag')
        self.meter['plate']=1
        self.window=ctx.vertex_array(self.meter,[])
        self.grade=program(ctx,'quad.vert','reveal.frag')
        self.grade['exposed']=2
        self.develop=ctx.vertex_array(self.grade,[])
        print('Ready',w,h,q,ctx.info['GL_RENDERER'],flush=True)
    def close(self):
        if self.vector is not None:self.vector.close()
    def draw(self,t,paint):
        if self.vector is None:
            surface,c=sheet(self.w)
            paint(c,t)
            buf=surface.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kPremul_AlphaType)
            self.sheet.write(buf)
        else:self.vector.draw(self.sheet,paint,t)
    def exposure(self,t,n,paint):
        guard.budget(PROJECT)
        self.collect.use();self.collect.clear()
        ctx=self.ctx
        self.meter['gain']=1./n
        for j in range(n):
            clock=t+((j+.5)/n-.5)*EXPOSURE/FPS
            self.draw(clock,paint)
            self.collect.use()
            self.sheet.use(1)
            ctx.enable_only(gl.BLEND)
            ctx.blend_func=gl.ONE,gl.ONE
            self.window.render(vertices=3)
        ctx.enable_only(gl.NOTHING)
        self.out.use();self.variance.use(2)
        self.develop.render(vertices=3)
        return self.out.read(components=3,alignment=1)
    def still(self,t,n=None):
        data=self.image(t,n)
        return np.frombuffer(data,np.uint8).reshape((self.h,self.w,3))[::-1].copy()
    def film(self,path,start,stop,crf=15,observe=None,deadline=None):
        if path.exists():raise FileExistsError(path)
        if self.w%32 or self.h%2:raise ValueError('For 16 by 9 4:2:0 use a width divisible by 32.')
        vf='vflip,scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
        cmd=['ffmpeg','-hide_banner','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{self.w}x{self.h}','-r',str(FPS),
             '-i','pipe:0','-an','-filter_threads','2','-vf',vf,'-c:v','libx264','-preset','fast','-threads','4','-crf',str(crf),
             '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
             # Use an integral frame count in both the edit list and the
             # media track, even for chapters lasting 1/3 of a second.
             '-movie_timescale','60000','-video_track_timescale','60000',
             '-movflags','+faststart',str(path)]
        begin=report=time.monotonic()
        if start<0 or stop<=start:raise ValueError((start,stop))
        p=sp.Popen(cmd,stdin=sp.PIPE)
        try:
            for i in range(start,stop):
                tick=time.monotonic()
                frame=self.image(i/FPS)
                p.stdin.write(frame)
                if observe is not None:observe(i,frame)
                time.sleep(min(.022,(time.monotonic()-tick)*.09))
                t=time.monotonic()
                if i in (start,start+10,stop-1) or t-report>30:
                    report=t
                    print(i,stop,round((i+1-start)/(t-begin),2),'fps',guard.report(PROJECT),flush=True)
                if deadline is not None and t>=deadline:break
        finally:
            p.stdin.close()
            if p.wait():raise IOError('Encoder exited early.')
        return i+1
