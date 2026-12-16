"""Motion camera and optical bench for the 26.3 desktop timeline."""
from core import *
import state
import prism
import mechanism
import signature
import pages
import projector
import after
from desktop import atlas
from guard import report
class Show(Stage):
    def __init__(self,width=768,look=4):
        super().__init__(width,look)
        self.style=4
        self.stock=5
        self.casing=1
        self.optical=7
        self.edition=0
        self.spark=1
    def load_pages(self):
        if 'seconds' not in self.programs:
            self.sky_load()
            self.compile('seconds','seconds.glsl',['partial','screenGlass','clouds','phrase'])
            self.texture('exposures',np.load(C/'phases.npy'))
            self.under=self.buffer('under',self.size,'f2')
            self.under.clear()
            with pages.cards() as a:
                self.texture('inscription1',a['one'])
                self.texture('inscription2',a['two'])
    def beam(self,t):
        self.load_pages()
        if 'beam' not in self.programs:
            self.load_letters()
            if 'tooth' not in self.textures:
                tex=cv.cvtColor(cv.imread(str(A/'nor_gl.jpg')),cv.COLOR_BGR2RGB)
                self.texture('tooth',tex,True)
            self.compile('beam','projector.glsl',['previous','inscription','pattern','clouds','tooth','plate'])
        params=projector.transforms(t)
        if t<21.62:
            self.seconds(t)
            self.gl.copy_framebuffer(self.under,self.raw)
        elif t>23.65:
            self.wall(t-25.,params)
            self.gl.copy_framebuffer(self.under,self.raw)
        self.pass_('beam',self.raw,t,['under','inscription2','firstv1','sky','tooth','plaster'],casing=getattr(self,'casing',0),**params)
        u=g.ramp(t,21.406,22.26)
        return self.darkroom(t,.394+.066*u,1.064-.014*u,1.138+.072*u,.726+.134*u)
    def seconds(self,t):
        self.load_pages()
        leg=0 if t<17.38 or t>30. else 1 if t<19.52 else 2
        if t<16.527 or 35.<t<35.985:
            self.desktop(t)
            self.gl.copy_framebuffer(self.under,self.raw)
        params=pages.animated(t,leg)
        for key in ('models','axisX','axisY'):
            value=params.pop(key)
            self.programs['seconds'][0][key].write(np.asarray(value,'float32').tobytes())
        target='inscription'+str(max(leg,1))
        self.pass_('seconds',self.raw,t,['exposures','under','sky',target],**params)
        u=g.ramp(t,16.13,16.48)
        return self.darkroom(t,.177+.217*u,1.001+.063*u,.45+.688*u,.51+.216*u)
    def close(self,t):
        if 'after' not in self.programs:
            self.sky_load()
            if 'dallas' not in self.textures:
                self.texture('dallas',mechanism.skyline())
            if 'tooth' not in self.textures:
                tex=cv.cvtColor(cv.imread(str(A/'nor_gl.jpg')),cv.COLOR_BGR2RGB)
                self.texture('tooth',tex,True)
            if 'fullIcon' not in self.textures:
                self.texture('fullIcon',cv.cvtColor(cv.imread(str(A/'app512.png'),-1),cv.COLOR_BGRA2RGBA))
                self.texture('trace',signature.wordmark())
            if 'source' not in self.textures:
                self.reveal=self.buffer('source',self.size,'f2')
                self.reveal.clear()
            self.compile('after','after.glsl',['desktop','letterA','letterB','cityPrint','clouds','icon','name','tooth'])
        if t<36.26:
            self.desktop(t)
            self.gl.copy_framebuffer(self.reveal,self.raw)
        edition=getattr(self,'edition',0)
        a,b='skyText'+str(edition),'ownText'+str(edition)
        if a not in self.textures:
            with after.art(edition) as item:
                self.texture(a,item['sky'])
                self.texture(b,item['time'])
        units,motion=after.units(t)
        self.programs['after'][0]['units'].write(units.tobytes())
        self.programs['after'][0]['motion'].write(motion.tobytes())
        self.pass_('after',self.raw,t,['source',a,b,'dallas','sky','fullIcon','trace','tooth'],samplingOffset=getattr(self,'offset',(0.,0.)),spark=getattr(self,'spark',0),**after.assembly(t))
        fade=g.ramp(t,35.947,36.237)
        return self.darkroom(t,.177+.143*fade,1.001+.079*fade,.45+.72*fade,.51+.26*fade)
    def launch(self,t):
        if 'launch' not in self.programs:
            self.compile('launch','signature.glsl',['icon','name','source','arrow'])
            self.texture('fullIcon',cv.cvtColor(cv.imread(str(A/'app512.png'),-1),cv.COLOR_BGRA2RGBA))
            self.texture('trace',signature.wordmark())
            self.reveal=self.buffer('source',self.size,'f2')
            self.reveal.clear()
            self.screen_load()
        if t<5.74:
            self.clockwork(t)
            self.gl.copy_framebuffer(self.reveal,self.raw)
        if t>=6.83:
            self.desktop(t)
            self.gl.copy_framebuffer(self.reveal,self.raw)
        self.pass_('launch',self.raw,t,['fullIcon','trace','source','cursor'],**signature.launch(t))
        fade=g.ramp(t,7.038,7.435)
        return self.darkroom(t,.29-.113*fade,1.08-.079*fade,1.17-.72*fade,.77-.26*fade)
    def clockwork(self,t):
        stock=getattr(self,'stock',0)
        if 'flaps' not in self.programs:
            self.sky_load()
            if 'tooth' not in self.textures:
                tex=cv.cvtColor(cv.imread(str(A/'nor_gl.jpg')),cv.COLOR_BGR2RGB)
                self.texture('tooth',tex,True)
            self.texture('dallas',mechanism.skyline())
            self.compile('flaps','flaps.glsl',['cityPrint','signage','printed','plaster','tooth','environment','dawn'])
            self.art={}
        art=1 if stock==1 else 0
        if art not in self.art:
            with mechanism.assets(art) as data:
                self.texture('signage'+str(art),data['letters'])
                if 'printed' not in self.textures:self.texture('printed',data['panels'])
                self.art[art]=data['layout'].copy()
        layout=self.art[art]
        glow='sky'
        if stock>=3:
            if 'field' not in self.textures:
                arr=self.texture('field',np.load(C/'streamers.npy'),True,False)
                arr.repeat_y=False
            glow='field'
        self.pass_('flaps',self.raw,t,['dallas','signage'+str(art),'printed','plaster','tooth','sky',glow],
                stock=stock,titleX=layout[:,0],titleW=layout[:,1],**mechanism.params(t,stock))
        return self.darkroom(t,.29,1.08,1.17,.77)
    def screen_load(self):
        if 'screen' in self.programs:return
        self.sky_load()
        with atlas() as a:
            for k in a:self.texture(k,a[k])
            self.ui_slots=list(a.keys())+['last','sky']
        self.compile('screen','screen.glsl',self.ui_slots)
        self.last=self.buffer('last',self.size,'f2')
        self.empty=True
    def refract(self,t,st):
        if 'prism' not in self.programs:
            self.front=self.buffer('room',self.size,'f2')
            self.compile('prism','prism.glsl',['room','depthField','daylight'])
            a=prism.distance()
            tex=self.gl.texture((a.shape[1],a.shape[0]),1,a.tobytes(),dtype='f2')
            tex.repeat_x=tex.repeat_y=False
            tex.filter=gl.LINEAR,gl.LINEAR
            self.textures['dist']=tex
        self.gl.copy_framebuffer(self.front,self.raw)
        self.textures['room'].build_mipmaps()
        style=getattr(self,'style',4)
        self.pass_('prism',self.raw,t,['room','dist','sky'],polish=style,**prism.moving_data(t,st))
    def desktop(self,t):
        self.screen_load()
        st=state.Screen(t)
        if st.late and self.empty:
            self.eclipse(8.)
            self.gl.copy_framebuffer(self.last,self.raw)
            self.empty=False
        self.pass_('screen',self.raw,t,self.ui_slots,**st.uniforms())
        if 11.<t<13.04:self.refract(t,st)
        same=g.ramp(t,33.,33.416) if st.late else 1.
        return self.darkroom(t,.47-.293*same,1.05-.049*same,1.26-.81*same,.74-.23*same)
    def frame(self,t):
        if t>=35.947:return self.close(t)
        if t<5.411:return self.clockwork(t)
        if t<7.436:return self.launch(t)
        if 16.114<t<21.407:return self.seconds(t)
        if 21.407<=t<24.999:return self.beam(t)
        if 24.999<=t<33.:return super().frame(t-25.)
        return self.desktop(t)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=800)
    p.add_argument('--key',default='desk')
    p.add_argument('--at',nargs='+',type=float,required=True)
    p.add_argument('--look',type=int,default=4)
    p.add_argument('--style',type=int,default=4)
    p.add_argument('--stock',type=int,default=5)
    o=p.parse_args()
    stage=Show(o.width,o.look)
    stage.style=o.style
    stage.stock=o.stock
    for t in o.at:pose(stage,t,o.key)
    print(report(ROOT))
