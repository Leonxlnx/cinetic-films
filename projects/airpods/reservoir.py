"""Second treatment. A black reflecting plane carries two families of capillary waves.
The registry and camera of the earpieces are shared between the mirror pass and the beauty pass.
"""
from core import *

class Reservoir:
    def __init__(self,lens,cols=416,rows=352):
        self.lens=lens
        self.contrast=1.
        self.ctx=ctx=lens.ctx
        self.program=p=ctx.program(vertex_shader=shader('reservoir.vert'),fragment_shader=shader('reservoir.frag'))
        self.cols=cols;self.rows=rows
        self.mesh=ctx.vertex_array(p,[])
        size=(max(480,lens.w*2//3),max(270,lens.h*2//3))
        self.tx=ctx.texture(size,4,dtype='f2')
        self.tx.repeat_x=self.tx.repeat_y=False
        self.fb=ctx.framebuffer([self.tx],ctx.depth_renderbuffer(size))
    def mirror(self,view,callback=None,water=-1.9):
        self.fb.use()
        self.ctx.clear(.0,.0,.0,.0,depth=1.)
        reflected=S(1,-1,1)@view@T(0,2.*water,0)@S(1,-1,1)
        if callback:callback(reflected)
        self.reflected=reflected
        self.tx.build_mipmaps(0,4)
        self.tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        target=self.lens.ms if self.lens.samples>1 else self.lens.linear
        target.use()
    def draw(self,t,h,d,view,water=-1.9,amplitude=1.,pulse=0.,bass=.46,extent=10.,mode=0,source=(-1.5,.0,1.5,.0),hue=1.,power=1.,rig=0.,mirrorheight=1.99,blocks=0.):
        ctx=self.ctx
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func='<='
        self.tx.use(0)
        eye=np.linalg.inv(view)[:3,3]
        bind(self.program,mirror=0,now=t,VP=project(h,d)@view,eye=tuple(eye),
             rows=float(self.rows),cols=float(self.cols),amplitude=amplitude,pulse=pulse,bass=bass,water=water,
             extent=extent,mode=mode,source=source,hue=hue,power=power,rig=rig,blocks=blocks,
             backProject=project(h,d)@self.reflected,mirrorheight=mirrorheight,wetContrast=self.contrast,viewport=self.lens.size)
        self.mesh.render(gl.TRIANGLE_STRIP,vertices=(self.cols+1)*2,instances=self.rows)
