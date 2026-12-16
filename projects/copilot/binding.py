"""Wrap the flag and 2 behind the first rib. The flag and rib share 73 positions."""
from register_test import *
import register_test as trial
from saddle import Waves
class Bind:
    def __init__(self,lens):
        self.p,self.mesh=lens.program('binding.frag','binding.vert',29,76)
    def draw(self,st,f,die,slit,progress,cam):
        if f>=59.6:return
        glyph=st.glyph('12')
        glyph.use(0)
        st.press.atlas.use(1)
        value=tint(Number,0xEDFEDB,ramp(f,27.,43.))
        rgb=tuple((value>>j&255)/255. for j in (16,8,0))
        send(self.p,**cam,ink=rgb,atlas=1,icon=0,unfold=f,progress=progress,die=die,slit=slit)
        st.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        st.ctx.depth_func='<='
        st.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.mesh.render(instances=2)
        st.ctx.enable_only(gl.NOTHING)
class Try(Comparison):
    def __init__(self,lens):
        super().__init__(lens)
        self.binding=Bind(lens)

def render(st,q,style=4):
    if style!=4:return trial.run(st,q,style)
    f=q-PRESS
    if not 36.<=f<89.:
        contact(st,q)
        return
    def reveal(t,cam,**kwargs):
        progress,_,heat,bias=kwargs['dieTime']
        st.binding.draw(st,f,kwargs['die'],kwargs['slit'],progress,cam)
        kwargs['dieTime']=(progress,1.9,heat,bias)
        return st.test.draw(t,cam,**kwargs)
    with patch.object(transfer,'rest',lambda *args:None),patch.object(st.press,'draw',reveal):
        contact(st,q)
def panels(keys=(41,47,50,53,56,57,58,59,62),gate=384):
    st=Try(Device(gate,1.5))
    h=gate*9//16
    board=Image.new('RGB',(3*(gate+5),len(keys)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for row,k in enumerate(keys):
        for col,j in enumerate((0,2,4)):
            budget(ROOT)
            pic=st.lens.output(lambda t,tm:render(st,t*60.,j),(k+PRESS)/60.,3)
            x=col*(gate+5);y=row*(h+18)
            board.paste(Image.fromarray(pic),(x,y));pen.text((x+1,y+h+1),f'{k}    {j}',(167,186,211))
    board.save(ROOT/'research/scoreline-b.jpg',quality=98,subsampling=0)
def moving():
    from double import episode
    lens=Device(640,1.5)
    st=Try(lens)
    episode('contact-crease',st,render,1550,1658,4,4)
if __name__=='__main__':panels()
