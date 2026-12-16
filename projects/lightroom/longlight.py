"""One ridge, two exposures. Print paths arrive on measured pixels of words."""
from lake import *
class After:
    def __init__(self,lens,lake,style=0,gain=1.):
        self.lens=lens;self.ctx=lens.ctx;self.lake=lake
        self.gain=gain
        self.hide=False;self.proof=0
        self.type,self.geo=lens.program('thought.frag')
        self.p=self.ctx.program(vertex_shader=source('trace.vert'),fragment_shader=source('trace.frag'))
        self.style=-1
        self.load(style)
        lake.words=self.draw
    def load(self,style):
        if self.style==style:return
        if self.style!=-1:self.words.release();self.path.release();self.instances.release()
        self.style=style
        self.words=self.lens.texture(f'after-{style}')
        data=np.load(TEX/f'trails-{style}.npy')
        self.instances=self.ctx.buffer(data)
        self.path=self.ctx.vertex_array(self.p,[(self.instances,'2f 2f 2f 2f 1f 3f /i','start','crest','land','jitter','side','tint')])
        self.count=len(data)
    def draw(self,t,tm,opt):
        if t<2.493 or t>9.02:return
        self.ctx.enable_only(gl.BLEND)
        if t>5.56 and not self.hide:
            self.words.use(7)
            send(self.type,letters=7,proof=self.proof,**opt)
            self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.geo.render(vertices=3)
        if 2.493<t<7.121 and not self.proof:
            send(self.p,gain=self.gain,**opt)
            self.ctx.blend_func=gl.ONE,gl.ONE
            self.path.render(gl.TRIANGLE_STRIP,vertices=20,instances=self.count)
        self.ctx.enable_only(gl.NOTHING)
STUDY=[17,117,166,177,185,197,208,217,225,238,249,258,263,271,275,282,289,296,305,314,324,339,346,351,358,364,371,377,388,398,413,432,456,481,494,505,521,543,599]
def stills(keys=STUDY,width=896,prefix='lasting'):
    lens=Device(width)
    lake=Lake(lens)
    after=After(lens,lake)
    for k in keys:
        budget(ROOT)
        p=lens.output(lake.draw,k/60.,1)
        Image.fromarray(p).save(OUT/f'{prefix}-{k}.png')
    for s in [1,2]:
        after.load(s)
        a=lens.output(lake.draw,7.27)
        Image.fromarray(a).save(OUT/f'setting-{s}.png')
if __name__=='__main__':stills()
