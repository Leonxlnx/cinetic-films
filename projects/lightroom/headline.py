"""Signed letterforms carried through depth on bent photographic plates."""
from device import *
class Headline:
    def __init__(self,lens):
        self.lens=lens;self.ctx=lens.ctx
        self.p,self.vao=lens.program('type.frag','type.vert',38,30)
        self.letters={k:lens.texture(k) for k in ('sky-type','lead','take','back')}
    def draw(self,mount,name='sky-type',x=.442,y=.296,z=8.59,w=1.258,h=.495,**params):
        if params.get('opacity',1.)<=.001:return
        tex=self.letters[name]
        tex.use(3)
        default=dict(title=3,top=(x,y,z),size=(w,h),arrive=(1.,1.,1.),hinge=(.5,.5,.5),angle=-.12,
                     spread=.092,turn=.02,bend=.0,layers=11,pigment=.0,ice=.0,polish=.78,opacity=1.,edge=.32,glow=0.,
                     lateral=(.0,.0,.0),rising=(.0,.0,.0))
        extra=name!='sky-type'
        if extra:default.update(layers=1,angle=0.,bend=0.,turn=0.,spread=0.,edge=0.,polish=.0)
        default.update(params)
        send(self.p,**mount.opts,**mount.view,mode=int(extra),**default)
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.depth_func='<='
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.vao.render(instances=default['layers']*(1 if extra else 3))
        self.ctx.enable_only(gl.NOTHING)
