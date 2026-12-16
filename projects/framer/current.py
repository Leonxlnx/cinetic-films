"""The camera catches moving caustics and the reflection of the warm slot."""
from water import *
class Current:
    def __init__(self,ctx,q,field,count,resolution,forms=None,impacts=None):
        self.ctx=ctx
        self.flow=f=Hydro(ctx,q,field,count,forms,impacts)
        self.w,self.h=resolution
        self.picture=ctx.texture(resolution,4)
        self.depth=ctx.depth_texture(resolution)
        self.depth.compare_func=''
        self.depth.repeat_x=self.depth.repeat_y=False
        self.picture.repeat_x=self.picture.repeat_y=False
        self.dry=ctx.framebuffer([self.picture],self.depth)
        self.p=p=program(ctx,'water.vert','water.frag')
        send(p,dict(basin=(f.basin,f.basin*9/16),press=int(f.stamp),mirror=21,pitch=(1./f.w,1./f.h),currentA=16,currentB=17,
                    ink=18,depthMap=19,pages=4,pulp=9,stone=6,resolution=resolution))
        send(p,dict(mark=10,impact=tuple(t-f.begin for t in impacts) if impacts else (0.,0.,0.)))
        coords=np.array(np.meshgrid((np.arange(f.w)+.5)/f.w,(np.arange(f.h)+.5)/f.h),'f').transpose(1,2,0).copy()
        self.flowing=ctx.vertex_array(p,[(ctx.buffer(coords),'2f','coord')],ctx.buffer(tris(f.h,f.w)))
    def draw(self,fb,t,camera):
        self.ctx.copy_framebuffer(self.dry,fb)
        blend=self.flow.at(t)
        self.picture.use(18);self.depth.use(19)
        send(self.p,dict(**camera,blend=blend,clock=t-self.flow.begin))
        fb.use()
        self.ctx.enable_only(gl.DEPTH_TEST)
        self.flowing.render()
