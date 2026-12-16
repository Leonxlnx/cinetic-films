"""Close onto the photographic horizon and print the application mark."""
from first import metal
from fraction import *
TIME=40.
def negative():
    s=sk.Surface(1440,1440)
    c=s.getCanvas();c.clear(0);c.scale(6.,6.)
    data=sk.MemoryStream((SRC/'brand.svg').read_bytes())
    sk.SVGDOM.MakeFromStream(data).render(c)
    badge=s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kUnpremul_AlphaType)
    title=sk.Surface(2556,639)
    art=title.getCanvas()
    art.clear(0);art.translate(1278.,319.5);art.scale(142.,142.)
    text_on_gate(art,'Adobe Lightroom','semi',-.021,0.,1.929)
    return signed(title),badge
class Finish:
    def __init__(self,lens,lake=None,etched=None,direction=0):
        self.lens=lens;self.ctx=lens.ctx
        self.film=lens.texture('lake') if lake is None else lake.pic
        self.etched=lens.texture(metal()) if etched is None else etched
        self.etched.repeat_x=self.etched.repeat_y=True
        a,b=negative()
        self.title=lens.texture(a);self.mark=lens.texture(b)
        self.front,self.slats=lens.program('finish.frag','return.vert',88,8)
        self.back,self.photo=lens.program('held.frag')
        self.direction=direction
    def draw(self,t,tm):
        freeze=ease(t,.0,.337,1.41)
        plant=pulse(t,.334,.055)
        follow=1.-ease(t,.33,1.16,1.81)
        extension=1.-ease(t,.646,2.426,1.35)
        linger=ramp(t,1.97,4.1)
        bend=sin((t-.34)*37.)*pulse(t,.38,.102)
        edge=1.-freeze
        gate=32.*exp(-.173*edge-.092*plant-.096*follow-.017*extension+.012*linger)
        yaw=5.61*edge+.891*follow-.041*extension
        pitch=-4.62*edge-.519*follow+.207*bend
        roll=-2.95*edge+.33*follow-.061*bend
        left=-.41*edge-.117*follow
        top=-.965-.342*edge+.061*bend-.033*follow
        view=dict(camLens=(gate*2.61,2.61),camAim=(left,top,.0),camRot=rz(roll)@rx(pitch)@ry(yaw))
        self.film.use(1)
        self.ctx.enable_only(gl.NOTHING)
        if t<.441:
            send(self.back,pic=1,time=t)
            self.photo.render(vertices=3)
        self.title.use(2);self.etched.use(3);self.mark.use(4)
        args=dict(title=2,summit=1,etched=3,monogram=4,time=t,res=self.lens.size,gap=.265*edge+.013*plant,
                  flash=plant,stroke=follow,plane=ramp(t,.34,1.09),direction=self.direction,
                  readout=freeze)
        args['pass']=ramp(t,.884,1.781)
        send(self.front,**args,**view)
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.depth_func='<='
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.slats.render(instances=14)
        self.ctx.enable_only(gl.NOTHING)
        self.lens.style=dict(halation=.006+.056*follow+.133*plant,grain=.225+.283*follow,prism=.0042*follow+.0061*plant)
    def expose(self,t,tm):self.draw(t-TIME,tm-TIME)
def stills(keys,width=896,prefix='lock'):
    lens=Device(width)
    finish=Finish(lens)
    for k in keys:
        budget(ROOT)
        p=lens.output(finish.draw,k/60.,1)
        Image.fromarray(p).save(OUT/f'{prefix}-{k}.png')
    for j in [1,2]:
        finish.direction=j
        p=lens.output(finish.draw,3.)
        Image.fromarray(p).save(OUT/f'{prefix}-style-{j}.png')
if __name__=='__main__':stills([0,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,24,27,30,36,41,46,51,59,64,76,89,101,142,239])
