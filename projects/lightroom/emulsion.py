from device import *
from scipy.interpolate import PchipInterpolator
_RAMP=PchipInterpolator([0.,.49,.94,1.26,1.62,2.09,2.63,3.0],[0.,.56,.915,.962,1.029,1.56,2.22,2.68])
def sort_time(t):return float(_RAMP(min(3.,max(.0,t))))+max(.0,t-3.)
class Emulsion:
    def __init__(self,lens,peaks=True):
        self.lens=lens;self.ctx=ctx=lens.ctx
        self.panel=lens.texture('overlay')
        self.still=lens.texture('sky-photo')
        self.profile=lens.texture(np.load(TEX/'distribution.npy')[None,:,:],False)
        p=self.p=ctx.program(vertex_shader=source('peaks.vert' if peaks else 'sort.vert'),fragment_shader=source('sort.frag'))
        pts=np.load(TEX/'points.npy')
        self.table=ctx.vertex_array(p,[(ctx.buffer(pts),'3f 3f 3f 1f','plate','rgb','rank','grain')])
        self.base,self.quad=lens.program('chart.frag')
    def expose(self,t,tm,shape=0,parallax=1.,gain=1.,live=None):
        ctx=self.ctx
        if live is None:live=t
        pull=ease(live,2.47,4.28,1.94)
        settle=ramp(live,3.54,5.067)
        width=.845-.379*pull-.049*settle
        cx=.5+.192*pull+.026*settle
        cy=.5-.169*pull-.077*settle
        box=(cx,cy,width,width*120./286.*16./9.)
        shift=ease(t,.04,.47,1.92)
        turn=ease(t,1.72,2.32,1.63)
        self.still.use(1);self.profile.use(2);self.panel.use(3)
        if hasattr(self.lens,'detail'):self.lens.detail.bind(self.base,'overlay')
        send(self.base,res=self.lens.size)
        send(self.base,box=box,photo=1,profile=2,panel=3,opacity=turn,develop=ramp(live,2.45,3.73),frameLight=pulse(live,3.14,.42),phase=shift,lines=ramp(t,2.,2.78))
        self.quad.render(vertices=3)
        if shift>0. and turn<1.:
            ctx.enable_only(gl.BLEND | gl.PROGRAM_POINT_SIZE)
            ctx.blend_func=gl.ONE,gl.ONE
            send(self.p,box=box,time=t,profile=2,resolution=self.lens.size,
                 opacity=shift*(1.-turn),shape=shape,detour=parallax,brightness=gain)
            self.table.render(gl.POINTS,instances=3)
        ctx.enable_only(gl.NOTHING)
        self.lens.style=dict(halation=.043+sin(pi*ramp(t,.0,2.33))*.28,grain=.46,prism=.002)
if __name__=='__main__':
    lens=Device(704)
    scene=Emulsion(lens)
    for k in [12,18,24,36,48,57,79,97,108,116,124,130,138,146,153,167]:
        budget(ROOT)
        pic=lens.output(scene.expose,sort_time(k/60.))
        Image.fromarray(pic).save(OUT/f'hold-{k}.png')
