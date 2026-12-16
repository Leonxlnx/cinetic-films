"""A shallow flow over the actual terraced lettering.

Each cell holds water depth, horizontal momentum and the elevation of
the paper. Wet and dry interfaces use hydrostatic reconstruction. A frame
boundary is a checkpoint, so independent portions of the film get the
same current. Subframe exposures interpolate the adjoining solutions.
"""
from contour import *
BASIN_W=2.2
BASIN_H=BASIN_W*9/16
def substrate(field,width,count):
    h=width*9//16
    x,z=np.meshgrid(np.linspace(-.5,.5,width,endpoint=False,dtype='f')+.5/width,
                    np.linspace(-.5,.5,h,endpoint=False,dtype='f')+.5/h)
    terrain=cv.remap(field,(x*.5*BASIN_W+.5)*(field.shape[1]-1),
                     (z*(BASIN_H/1.125)+.5)*(field.shape[0]-1),
                     cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    bed=np.clip(np.floor(terrain*(count+.61)),0,count)*(.212/count)
    return np.ascontiguousarray(bed,dtype='f')
class Hydro:
    def __init__(self,ctx,q,field,count,forms=None,impacts=None):
        self.ctx=ctx
        self.q=q
        self.stamp=stamp=forms is not None
        self.basin=basin=(3.164 if stamp else BASIN_W)
        self.begin=31.98 if stamp else FLOOD
        self.w=w=([384,544,704] if stamp else [320,448,608])[q]
        self.h=h=w*9//16
        self.dx=basin/w
        self.substeps=ceil((1./60)/self.dx*6.8)
        self.dt=1./(60*self.substeps)
        empty=np.zeros((h,w,4),'f')
        if stamp:
            x,z=np.meshgrid(np.linspace(-.5,.5,w,endpoint=False,dtype='f')+.5/w,np.linspace(-.5,.5,h,endpoint=False,dtype='f')+.5/h)
            a=cv.remap(forms.astype('f'),(x*.5*basin+.5)*(forms.shape[1]-1),(z*.5*basin+.5)*(forms.shape[0]-1),
                       cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=(-.18,-.18,-.18))
            c=np.clip((.09+a)/.18,0.,1.)
            self.relief=ctx.texture((w,h),3,np.ascontiguousarray(a,dtype='f'),dtype='f4')
            self.relief.repeat_x=self.relief.repeat_y=False
            empty[:,:,0]=.053+.008*np.sin(87.*x+41.1*z)+.003*np.cos(59.*z-38.*x)
            empty[:,:,1]=.004*np.cos(8.7*z)
            empty[:,:,2]=.003*np.sin(17.2*x)
        else:
            self.board=substrate(field,w,count)
            empty[:,:,3]=self.board
        self.saved={0:empty.tobytes()}
        self.k=0
        self.a=ctx.texture((w,h),4,empty,dtype='f4')
        self.b=ctx.texture((w,h),4,dtype='f4')
        self.preview=[ctx.texture((w,h),4,dtype='f2') for j in range(2)]
        for t in self.preview:t.repeat_x=t.repeat_y=False
        code=(HERE/'bore.glsl').read_text(encoding='utf-8')
        if stamp:
            code=code.split('    float low=')[0]+(HERE/'actuator.glsl').read_text(encoding='utf-8')
            code=code.replace('const float gravity','uniform sampler2D profile; uniform vec3 contact; const float gravity')
        self.program=c=ctx.compute_shader(code)
        if stamp:send(c,dict(profile=22,contact=tuple(k-self.begin for k in impacts)))
        send(c,dict(delta=self.dt,ratio=self.dt/self.dx))
        self.output(0)
        print('Current',w,h,self.substeps,flush=True)
    def output(self,j):
        c=self.program
        self.a.bind_to_image(0,read=True,write=False)
        self.b.bind_to_image(1,read=False,write=True)
        self.preview[j%2].bind_to_image(2,read=False,write=True)
        send(c,dict(kind=1))
        c.run((self.w+15)//16,(self.h+7)//8)
        self.ctx.memory_barrier()
    def advance(self):
        c=self.program
        if self.stamp:self.relief.use(22)
        send(c,dict(kind=0))
        for j in range(self.substeps):
            c['clock']=(self.k*self.substeps+j)*self.dt
            self.a.bind_to_image(0,read=True,write=False)
            self.b.bind_to_image(1,read=False,write=True)
            c.run((self.w+15)//16,(self.h+7)//8)
            self.ctx.memory_barrier()
            self.a,self.b=self.b,self.a
        self.k+=1
        self.output(self.k)
        if self.k%30==0:self.saved[self.k]=self.a.read()
        if self.k%8==0:guard.budget(PROJECT)
    def at(self,t):
        u=max(0.,(t-self.begin)*60)
        i=floor(u)
        if self.k>i+1:
            self.k=max(j for j in self.saved if j<=i)
            self.a.write(self.saved[self.k])
            self.output(self.k)
        while self.k<=i:self.advance()
        self.preview[i%2].use(16)
        self.preview[(i+1)%2].use(17)
        return u-i
    def state(self):
        data=np.frombuffer(self.a.read(),np.float32).reshape((self.h,self.w,4))
        if not np.isfinite(data).all():raise ValueError('Flow diverged')
        if np.max(data[:,:,0])>.755:raise ValueError('Excess stage')
        return data
    def diagram(self):
        data=self.state()
        d,u,v,bed=np.moveaxis(data,-1,0)
        wet=(d>.00071)
        vel=np.hypot(u,v)/np.maximum(.001,d)
        gray=np.stack([.71-.31*bed,.03+.72*bed,.012+.35*bed],2)
        blue=np.stack([.173+vel*.29,.293+d*1.16,.359+d*2.39],2)
        high=bed>.21
        gray[high]=[1.,.959,.783]
        cover=np.clip(d*39.,0.,1.)[:,:,None]
        look=np.clip(mix(gray,blue,cover),0.,1.)
        print(round(self.k/60,4),int(np.count_nonzero(wet)/wet.size*100),round(float(d.max()),4),round(float(vel.max()),4),round(float(d.mean()),4),flush=True)
        return (look*255.).astype('uint8')
if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser()
    p.add_argument('-q',type=int,default=0)
    p.add_argument('-o',default='drain-a')
    a=p.parse_args()
    clock=time.monotonic()
    ctx=gl.create_standalone_context(require=430)
    flow=Hydro(ctx,a.q,elevation([1152,1536,2112][a.q]),[18,24,29][a.q])
    images=[]
    for j in range(1,25):
        flow.at(FLOOD+j*.1-.0001)
        images.append(flow.diagram())
    encode(S/(a.o+'.jpg'),np.vstack([np.hstack(images[j:j+4]) for j in range(0,len(images),4)]))
    print('elapsed',time.monotonic()-clock,flush=True)
