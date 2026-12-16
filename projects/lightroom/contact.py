"""Lift the selected sky off the exact boundary of the desktop thumbnail."""
from device import *
from lift import Lift
from register import SEED_TIME
ENTRY=14.617
MAIN=16.
class Contact:
    def __init__(self,lens,bench,lift):
        self.lens=lens;self.ctx=lens.ctx
        self.lift=lift;self.bench=bench
        self.p,self.vao=lens.program('peel.frag','peel.vert',120,84)
    def expose(self,t,tm):
        u=t-ENTRY
        h=t-MAIN
        motion=ease(u,.38,1.327,2.15)
        settle=ease(u,.36,1.26,1.86)
        start=Lift.pose(SEED_TIME)
        end=Lift.pose(h)
        x,y,w,yaw,roll,sx,sy,dark,now=[mix(a,b,motion) for a,b in zip(start,end)]
        view=camera(x,y,w,yaw=yaw,roll=roll)
        stage=self.lift.summit
        stage.begin(view,now=now,solar=(sx,sy),flip=-1.2,density=dark,rollInk=-.54,developer=.0,
                    contact=1.-ease(u,.094,.72,1.69))
        leaf=1.-ease(u,.481,1.361,1.87)
        if leaf<1.:self.lift.headline(h,design=3,unfold=leaf)
        stage.summit()
        if u<1.266:
            self.bench.depth.use(0);self.bench.pic.use(1)
            send(self.p,depth=0,photo=1,time=u)
            self.ctx.enable_only(gl.BLEND)
            self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.vao.render(instances=3)
            self.ctx.enable_only(gl.NOTHING)
        self.lens.style=dict(halation=.006+.062*settle,grain=.21+.2*settle,prism=.004*settle+.02*pulse(u,.72,.166))
if __name__=='__main__':
    from bench import Bench
    lens=Device(800);b=Bench(lens)
    l=Lift(lens);p=Contact(lens,b,l)
    def draw(t,tm):
        if t<ENTRY:b.expose(t,tm)
        elif t<MAIN:p.expose(t,tm)
        else:l.open(t-MAIN,tm,design=3)
    for k in [497,606,726,774,787,800,819,831,841,847,852,857,862,867,872,876,877,878,882,888,894,899,903,907,911,915,920,924,929,934,938,942,948,954,959,960,963]:
        budget(ROOT)
        pic=lens.output(draw,k/60.)
        Image.fromarray(pic).save(OUT/f'print-{k}.png')
