"""One ten-second exposure. The projected water is a moving relief mesh."""
from device import *
from strip import MATCH,WAVE
from scipy.interpolate import PchipInterpolator
ANCHOR=(.602,.643,.342)
MATCH_FRAME=((MATCH[0]-143.)/704.,(MATCH[1]-98.)/396.,MATCH[2]/704.)
BASE=rx(-degrees(atan((.5-.414)*.5625/.75)))
TRAJECTORY=np.array([
    # Seconds, center x, center y, gate, camera position, roll
    (0.,*MATCH_FRAME,0.,0.,0.,0.),
    (.231,.6,.631,.234,.016,.017,.024,-3.3),
    (.521,.613,.657,.261,.048,.045,.086,-6.8),
    (1.334,.606,.648,.335,-.009,.006,.026,-.74),
    (1.763,.604,.645,.339,-.003,.003,.008,.0),
    (2.478,.602,.642,.346,.009,.0,-.013,.32),
    (2.852,.595,.638,.357,.028,.004,-.043,1.9),
    (3.344,.564,.591,.405,.113,.052,-.161,7.36),
    (3.947,.549,.48,.492,.172,.074,-.233,6.51),
    (4.288,.562,.42,.588,.147,.05,-.199,3.8),
    (4.732,.556,.399,.671,.112,.025,-.104,1.82),
    (5.287,.539,.436,.74,.071,.015,-.061,.714),
    (6.097,.521,.471,.891,.021,.005,-.026,.117),
    (7.2,.512,.49,.963,.009,.002,-.018,.0),
    (9.1,.502,.499,.993,.002,.001,-.002,.0),
    (10.,.5,.5,1.,.0,.0,.0,.0)])
PATH=PchipInterpolator(TRAJECTORY[:,0],TRAJECTORY[:,1:],axis=0)
def pose(t):
    t=clip(t/10.)*10.
    x,y,f,cx,cy,cz,angle=PATH(t)
    spin=BASE@rz(float(angle))
    energy=ramp(t,.0,.619)*(1.-ramp(t,7.26,10.))
    height=ease(t,.039,.434,1.44)*(1.-ease(t,4.245,9.615,1.35))
    colorWash=ease(t,.118,.645,1.63)*(1.-ramp(t,2.833,4.073))
    return dict(field=(x,y,f),origin=(cx,cy,cz),lens=spin,startLens=BASE,energy=energy,height=height,
                time=t,canvas=ANCHOR,loss=.0,colorWash=colorWash,flight=.0,quiet=.0)
class Lake:
    def __init__(self,lens,film=None,style=0,metal=0):
        self.lens=lens;self.ctx=lens.ctx
        self.pic=lens.texture('lake') if film is None else film.dusk
        self.shore=lens.texture('banks') if film is None else film.water
        self.actors=lens.texture('actors')
        self.border=lens.texture('water-edge')
        self.background=lens.texture('concealed')
        self.flow=lens.texture('streams')
        self.word=lens.texture(f'water-words-{style}')
        self.style=style;self.metal=metal
        self.air,self.far=lens.program('air.frag')
        self.sheet,self.tiles=lens.program('water.frag','water.vert',368,228)
        self.rock,self.near=lens.program('rock.frag','rock.vert',65,41)
        self.words=None;self.key=0;self.rough=0
    def title(self,style=0,metal=0):
        if style!=self.style:
            self.word.release();self.word=self.lens.texture(f'water-words-{style}')
        self.style=style;self.metal=metal
    def draw(self,t,tm):
        params=pose(t)
        for k,tex in enumerate([self.pic,self.shore,self.actors,self.border,self.background,self.flow,self.word]):
            tex.use(k)
        opt=dict(**params,res=self.lens.size,original=0,banks=1,actors=2,edges=3,concealed=4,current=5,numeral=6,design=self.style,metal=self.metal,fillKey=self.key,polish=self.rough)
        self.ctx.enable_only(gl.NOTHING)
        send(self.air,**opt)
        self.far.render(vertices=3)
        self.ctx.enable_only(gl.BLEND|gl.DEPTH_TEST)
        self.ctx.depth_func='<='
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        send(self.sheet,**opt)
        self.tiles.render()
        self.ctx.enable_only(gl.BLEND)
        send(self.rock,**opt)
        self.near.render(instances=4)
        self.ctx.enable_only(gl.NOTHING)
        if self.words is not None:self.words(t,tm,opt)
        self.lens.style=dict(halation=.006+.056*params['energy']+.091*pulse(t,.61,.296)+.114*pulse(t,4.78,1.15),
                             prism=.0036*params['energy']+.017*pulse(t,.393,.245),
                             grain=.24+.23*params['energy'])
    def expose(self,t,tm):self.draw(t-WAVE,tm-WAVE)
KEYS=[0,5,11,18,24,31,42,49,56,66,79,91,117,131,153,167,174,183,195,206,217,225,238,252,268,283,311,335,361,388,408,437,475,509,546,584,599]
def stills(keys=KEYS,w=848,count=1):
    lens=Device(w)
    lake=Lake(lens)
    for k in keys:
        budget(ROOT)
        p=lens.output(lake.draw,k/60.,count)
        Image.fromarray(p).save(OUT/f'tide-{k}.png')
    for s,k in [(1,0),(2,0),(0,1),(0,2)]:
        lake.title(s,k)
        p=lens.output(lake.draw,1.92)
        Image.fromarray(p).save(OUT/f'waterword-{s}-{k}.png')
if __name__=='__main__':stills()
