"""Light sculpture in the same camera as the earphones.
The control lattice follows moments extracted from the production soundtrack.
Each filament is a perspective-projected strip of continuously varying thickness.
"""
from core import *

class Filaments:
    def __init__(self,lens):
        self.ctx=ctx=lens.ctx
        self.lens=lens
        self.p=p=ctx.program(vertex_shader=shader('filament.vert'),fragment_shader=shader('filament.frag'))
        from reflection import LANE,GAIN
        bind(p,causticLane=LANE,causticPower=GAIN)
        self.vao=ctx.vertex_array(p,[])
    def draw(self,t,mode=0,h=5,d=16,view=None,pose=None,power=1.,pulse=0.,harm=.7,
             lines=110,samples=420,focus=0.,width=1.,spread=1.,head=1.,phase=0.,hue=0.,bass=.46,
             wrap=.0,ringPose=None,ringTime=0.,anchor=None):
        if power<=.00001:return
        if view is None:view=T(0,0,-d)
        if pose is None:pose=T()
        if ringPose is None:ringPose=T()
        ctx=self.ctx
        ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        ctx.depth_func='<='
        ctx.blend_func=gl.ONE,gl.ONE
        target=self.lens.ms if self.lens.samples>1 else self.lens.linear
        target.depth_mask=False
        bind(self.p,P=project(h,d),MV=view@pose,now=t,mode=int(mode),energy=power,pulse=pulse,
             harm=harm,count=float(lines),steps=float(samples),focus=focus,width=width,
             spread=spread,head=head,phase=phase,hue=hue,bass=bass,size=self.lens.size,
             wrap=wrap,ringMV=view@ringPose,ringTime=ringTime)
        if anchor is None:bind(self.p,tether=0.)
        else:bind(self.p,**anchor)
        self.vao.render(gl.TRIANGLE_STRIP,vertices=(samples+1)*2,instances=lines)
        target.depth_mask=True
        ctx.disable(gl.BLEND)
