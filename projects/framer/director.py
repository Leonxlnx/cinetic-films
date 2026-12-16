"""Native 60 fps, beat-referenced exposure and graded spatial render."""
from journal import *
from timing import SHUTTER_FRACTION
from quarry import *
from argparse import ArgumentParser
import subprocess as sp
def track(t):
    x=step(t,2.1,4.35)
    first=ramp(t,2.4,3.8)
    base=V(.74-.24*x,.71-.30*first,6.86+.84*x)
    center=V(-.014,.68,9.72)
    s=ramp(t,4.07,5.94)
    # Pass beneath the lintel with the left cliff still framing the A.
    a=step(t,4.1,5.625)
    z=base[2]+2.31*a*a
    xo=mix(base[0],-.828,ramp(t,4.48,5.60))
    yo=mix(base[1],.219,ramp(t,4.98,5.59))+.18*pulse(t,5.02,.37)
    if t>5.625:
        u=t-5.625
        z+=3.046*u
        xo-=1.11*ramp(t,5.71,6.43)
        yo+=.6*ramp(t,5.71,6.44)
    eye=V(xo,yo,z)
    q=ramp(t,4.07,5.44)
    aim=V(-.83-.34*ramp(t,5.81,6.4),.192+.46*ramp(t,5.82,6.54),10.175+max(0.,z-9.5))
    # Ease the optical axis independently of the travelling dolly.
    through=unit(aim-eye)
    look=unit(center-base)
    cam=camera(eye,eye+mix(look,through,q),71.+6.2*x+8.8*s,9.5*(1.-first)-1.4-5.8*pulse(t,5.27,.35))
    return cam
def samples(t,q):
    if q==0:
        if 1.85<t<3.12 or 4.65<t<5.74 or 7.07<t<7.36:return 3
        return 1
    if 1.81<t<3.1 or 5.1<t<6.12 or 7.03<t<7.4:return 7 if q==1 else 12
    if 4.28<t<5.1 or .62<t<1.17:return 4 if q==1 else 7
    return 2 if q==1 else 4
@lru_cache(None)
def disc(n):
    # Rotate a uniform pixel grid. The same zero-centroid footprint is
    # exposed every frame, so the contours do not sparkle as they settle.
    if n<=1:return [(0.,0.)]
    rot=pi*(3.-sqrt(5.))
    xy=np.array([(cos(j*rot),sin(j*rot)) for j in range(n)])*np.sqrt((np.arange(n)+.5)/n)[:,None]*.576
    xy-=xy.mean(axis=0)
    return list(map(tuple,xy))
class Scene:
    def __init__(self,width=640,q=0):
        self.w=w=width;self.h=h=width*9//16
        self.q=q
        self.offset=(0.,0.)
        ctx=self.ctx=gl.create_standalone_context(require=430)
        self.valley=Canyon(ctx,q);self.words=Works(self.valley)
        self.land=ctx.texture((w,h),4)
        self.depth=ctx.depth_texture((w,h))
        self.depth.compare_func=''
        self.depth.repeat_x=False;self.depth.repeat_y=False
        self.fb=ctx.framebuffer([self.land],self.depth)
        self.hard=ctx.framebuffer([self.land],ctx.depth_renderbuffer((w,h)))
        self.batch=ctx.texture((w,h),4,dtype='f2')
        self.collect=ctx.framebuffer([self.batch])
        self.done=ctx.texture((w,h),4)
        self.out=ctx.framebuffer([self.done])
        bw=1920 if q==2 else 1152
        bh=bw*9//16
        self.pages=ctx.texture_array((bw,bh,7),3)
        for k in range(7):
            guard.budget(PROJECT)
            self.pages.write(plate_map(k,bw),viewport=(0,0,k,bw,bh,1))
        self.pages.repeat_x=self.pages.repeat_y=False
        self.pages.build_mipmaps()
        self.pages.anisotropy=4 if q else 2
        p=self.cover=program(ctx,'sheet.vert','sheet.frag')
        self.leaves=19 if q==0 else 31
        coords=np.array(np.meshgrid(np.linspace(0,1,39),np.linspace(0,1,11)),'f').transpose(1,2,0).copy()
        self.paper=ctx.vertex_array(p,[(ctx.buffer(coords),'2f','coord')],ctx.buffer(tris(11,39)))
        send(p,dict(spine=SPINE,count=float(self.leaves),pages=4,stone=6))
        self.meter=program(ctx,'full.vert','expose.frag')
        send(self.meter,dict(image=1,pages=4,terrainDepth=3,stone=6))
        self.expose=ctx.vertex_array(self.meter,[])
        self.grade=program(ctx,'full.vert','develop.frag')
        self.grade['image']=2
        self.resolve=ctx.vertex_array(self.grade,[])
        self.pages.use(4)
        self.land.use(1);self.batch.use(2)
        print('Ready',w,h,q,ctx.info.get('GL_RENDERER'),flush=True)
    def sub(self,t,weight):
        ctx=self.ctx
        if 1.642<=t<6.28:
            cam=dict(track(t),shiftClip=self.offset)
            forms=arcade(1) if t<5.93 else []
            self.words.keep(cam,forms,clock=t)
            self.valley.draw(self.fb,cam,clock=t)
            self.words.render(self.fb)
        else:
            self.fb.use();self.fb.clear(.067,.017,.019,1.)
        if t<3.18:
            self.hard.use()
            self.hard.color_mask=(False,)*4
            self.hard.clear(depth=1.)
            self.hard.color_mask=(True,)*4
            self.hard.use()
            ctx.enable_only(gl.DEPTH_TEST)
            self.valley.txt.use(6)
            self.cover['time']=t
            self.paper.render(instances=2*(self.leaves if t>=1.72 else 1))
        ctx.enable_only(gl.BLEND)
        self.collect.use()
        self.depth.use(3)
        ctx.blend_func=gl.ONE,gl.ONE
        self.meter['time']=t;self.meter['weight']=weight
        self.expose.render(vertices=3)
    def image(self,t,n=None):
        guard.budget(PROJECT)
        self.collect.use();self.collect.clear()
        if n is None:n=samples(t,self.q)
        spatial=self.q>0 and n>=3
        for j in range(n):
            if spatial:
                dx,dy=disc(n)[j]
                self.offset=(2.*float(dx)/self.w,2.*float(dy)/self.h)
            else:self.offset=(0.,0.)
            self.sub(t+((j+.5)/n-.5)*SHUTTER_FRACTION/FPS,1./n)
        self.ctx.enable_only(gl.NOTHING)
        self.out.use()
        self.grade['seed']=t*FPS
        self.resolve.render(vertices=3)
        return self.out.read(components=3,alignment=1)
    def still(self,t,n=1):
        p=self.image(t,n)
        return np.frombuffer(p,np.uint8).reshape((self.h,self.w,3))[::-1].copy()
    def film(self,path,start,stop,crf=15,observe=None,deadline=None):
        if path.exists():raise FileExistsError(path)
        if self.w%32 or self.h%2:raise ValueError('For a 16 by 9 4:2:0 movie choose a width divisible by 32.')
        vf='vflip,scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
        cmd=['ffmpeg','-hide_banner','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{self.w}x{self.h}','-r',str(FPS),
             '-i','pipe:0','-an','-filter_threads','2','-vf',vf,'-c:v','libx264','-preset','fast','-threads','4','-crf',str(crf),
             '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(path)]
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
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('-w',type=int,default=640)
    a.add_argument('-q',type=int,default=0)
    a.add_argument('-t',type=float,nargs='+')
    a.add_argument('-o',type=Path,required=True)
    a.add_argument('--start',type=int,default=0)
    a.add_argument('--end',type=int,default=504)
    p=a.parse_args()
    stage=Scene(p.w,p.q)
    if p.t:
        p.o.mkdir(exist_ok=True,parents=True)
        for t in p.t:encode(p.o/f'{t:.3f}.jpg',stage.still(t))
    else:stage.film(p.o,p.start,p.end)
