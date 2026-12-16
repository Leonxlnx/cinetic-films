"""RIFT. Absolute 60 fps timeline and exposure."""
from director import *
from vector import VectorSurface
import shutter
from accordion import *
from publish import *
from strata import Volume,SHELF
from stamp import LastPress
from wrap import Colophon,EXPAND,WIND,DONE
FORE_EDGE=SHELF
def interval(t):
    if t<0:return 'hold'
    if t<BED:return 'press'
    if t<SWAP:return 'type'
    if t<ROLL_END:return 'family'
    if t<PRESENT:return 'panel'
    if t<GO:return 'publish'
    if t<ISSUE:return 'opening'
    if t<FORE_EDGE:return 'canyon'
    return 'section'
def sample_count(t,q):
    return shutter.resolution(t,q,baseline(t,q))
def baseline(t,q):
    if t<ISSUE:
        # Motion exposure at the three impacts, camera whip and specimen wheel.
        fast=(t<.51 or .675<t<1.38 or 4.37<t<4.855 or 5.26<t<5.725 or
               7.31<t<8.566 or 9.165<t<9.653 or 10.77<t<11.36 or
               13.45<t<13.96 or 14.66<t<15.07 or GO<t<ISSUE)
        active=(t<1.57 or BED<t<2.8 or 4.172<t<5.85 or OPEN<t<6.89 or
                SWAP<t<ROLL_END or 9.096<t<10.22 or 10.33<t<11.85 or
                PRESENT<t<12.66 or 13.24<t<14.25 or 14.58<t<15.39)
        if fast:return [2,6,11][q]
        if active:return [1,3,5][q]
        return [1,1,2][q]
    if t<FORE_EDGE:return samples(t-ISSUE,q)
    if t<32.004:
        if 25.25<t<26.78 or 28.421<t<29.61 or 31.506<t:return [2,5,8][q]
        return [1,3,5][q]
    if t<34.14:return [2,5,9][q]
    if t<EXPAND:return [1,2,4][q]
    if t<35.53 or 37.302<t<38.31 or 39.421<t<40.696:return [2,6,13][q]
    if t>DONE:return 1
    return [1,2,4][q]
class Movie(Scene):
    def __init__(self,width=640,q=0,engine=None):
        super().__init__(width,q)
        ctx=self.ctx
        self.land.repeat_x=self.land.repeat_y=False
        self.press=Typebed(ctx,q)
        self.finish=program(ctx,'full.vert','emulsion.frag')
        send(self.finish,dict(pic=1,imageDepth=3,resolution=(self.w,self.h),preview=0))
        self.printed=ctx.vertex_array(self.finish,[])
        self.galley=Galley(ctx,q)
        self.leaf=Leaf(ctx,q)
        self.pocket=Pocket(ctx,q)
        self.tip=Tip(ctx)
        self.volume=None
        self.last_press=None
        self.colophon=None
        self.editor=ctx.texture((self.w,self.h),4)
        self.editor.repeat_x=self.editor.repeat_y=False
        self.update=program(ctx,'full.vert','panel.frag')
        send(self.update,dict(editor=12))
        self.dark=ctx.vertex_array(self.update,[])
        self.last=None
        self.engine=engine or ('gl' if q else 'cpu')
        self.surface=None
    def close(self):
        if self.surface is not None:
            self.surface.close()
            self.surface=None
    def draw_type(self,texture,draw,*args):
        if self.engine=='cpu':
            pic,c=sheet(self.w)
            draw(c,*args)
            raster=pic.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kPremul_AlphaType)
            texture.write(raster)
            return
        if self.surface is None:self.surface=VectorSurface(self.ctx,(self.w,self.h),self.q)
        self.surface.draw(texture,draw,*args)
        # Rebind each external texture before the first post-Skia operation.
        self.land.use(1);self.batch.use(2);self.depth.use(3);self.pages.use(4)
        self.valley.txt.use(6);self.press.pulp.use(9)
    def clean(self,cam,weight,clock):
        ctx=self.ctx
        ctx.enable_only(gl.BLEND)
        self.collect.use()
        self.land.use(1);self.depth.use(3)
        ctx.blend_func=gl.ONE,gl.ONE
        send(self.finish,dict(**cam,weight=weight,clock=clock))
        self.printed.render(vertices=3)
    def controls(self,t,weight):
        ctx=self.ctx
        wheel=SWAP<=t<ROLL_END
        focus=t;dim=0.
        if wheel:
            if t<8.25:focus=SWAP-.0001
            if 8.25<=t<8.54:focus=8.54
            dim=ramp(t,SWAP,7.44)*(1.-ramp(t,8.48,8.84))
        if GO<=t<ISSUE:
            focus=min(t,GO+.158)
            dim=ramp(t,GO,GO+.465)
        if self.last!=focus:
            self.draw_type(self.editor,shot,focus,False)
            self.last=focus
        self.editor.use(12)
        self.fb.use();self.fb.clear(.1,.05,.01,1.)
        ctx.enable_only(gl.NOTHING)
        self.update['dim']=dim
        self.dark.render(vertices=3)
        ctx.enable_only(gl.DEPTH_TEST)
        self.press.pulp.use(9)
        if wheel:self.galley.draw(t)
        if CREASING<t<RESTING:
            self.pocket.p['dim']=dim
            self.pocket.draw(t)
        if GO<=t<ISSUE:
            self.valley.txt.use(6);self.pages.use(4)
            self.leaf.draw(t)
        if not wheel and 3.63<=t<=GO+.15:self.tip.draw(t)
        if wheel and t<SWAP+.138:self.tip.draw(SWAP-.0001,1.-ramp(t,SWAP,SWAP+.104))
        self.clean(dict(focus=1.,lens_blur=0.),weight,t)
    def sub(self,t,weight):
        if t<BED:
            self.clean(self.press.draw(self.fb,t,offset=self.offset),weight,t)
        elif t<ISSUE:self.controls(t,weight)
        elif t<FORE_EDGE:super().sub(t-ISSUE,weight)
        elif t<(32.-.5/FPS):
            if self.volume is None:self.volume=Volume(self.ctx,self.q)
            self.pages.use(4);self.press.pulp.use(9);self.valley.txt.use(6)
            self.volume.draw(self.fb,t,offset=self.offset)
            self.clean(dict(focus=1.,lens_blur=0.),weight,t)
        elif t<EXPAND:
            if self.last_press is None:self.last_press=LastPress(self.ctx,self.q,(self.w,self.h))
            self.pages.use(4);self.press.pulp.use(9);self.valley.txt.use(6)
            self.last_press.draw(self.fb,t,offset=self.offset)
            self.clean(dict(focus=1.,lens_blur=0.),weight,t)
        else:
            if self.colophon is None:self.colophon=Colophon(self.ctx,self.q,(self.w,self.h))
            self.press.pulp.use(9)
            self.colophon.draw(self.fb,t,self.draw_type)
            self.clean(dict(focus=1.,lens_blur=0.),weight,t)
    def image(self,t,n=None):
        return super().image(t,sample_count(t,self.q) if n is None else n)
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('-w',type=int,default=640)
    a.add_argument('-q',type=int,default=0)
    a.add_argument('-o',type=Path,required=True)
    a.add_argument('-t',type=float,nargs='+')
    a.add_argument('--shutter',type=int,default=1)
    a.add_argument('--start',type=int,default=0)
    a.add_argument('--end',type=int,default=FRAME_COUNT)
    a.add_argument('--engine',choices=['cpu','gl'])
    p=a.parse_args()
    stage=Movie(p.w,p.q,p.engine)
    if p.t:
        folder=S/p.o
        folder.mkdir(exist_ok=True,parents=True)
        for t in p.t:encode(folder/f'{t:.3f}.jpg',stage.still(t,p.shutter or None))
    else:stage.film(S/p.o,p.start,p.end)
    stage.close()
