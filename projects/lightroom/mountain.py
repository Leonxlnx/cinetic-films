"""One telephoto relief with a separate moving sky exposure."""
from device import *
class Alpine:
    def __init__(self,lens):
        self.lens=lens
        self.ctx=lens.ctx
        self.sky,self.background=lens.program('sky.frag')
        self.p,self.vao=lens.program('face.frag','face.vert',410,274)
        self.sun=lens.texture('sun')
        self.map=lens.texture('relief',False)
        self.air=lens.texture('dome')
        self.air.repeat_x=True
    def begin(self,camera,**plates):
        self.view=camera
        self.opts=dict(clouds=0,solar=(.316,.442),now=.0,flip=-1.13,density=-1.55,
                       developer=-1.,selected=.0,crest=(.0,.0),contact=.0,rockExposure=.0,rollInk=-.52,resolution=self.lens.size)
        self.opts.update(plates)
        self.ctx.enable_only(gl.NOTHING)
        self.air.use(0)
        send(self.sky,**self.opts)
        self.background.render(vertices=3)
    def summit(self):
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.depth_func='<='
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.sun.use(1);self.map.use(2)
        send(self.p,**self.opts,**self.view,face=1,relief=2)
        self.vao.render()
        self.ctx.enable_only(gl.NOTHING)
