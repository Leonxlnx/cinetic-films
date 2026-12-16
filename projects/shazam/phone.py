"""A device camera. The unit of measure is one radius of the standby button."""
from concert import *
import readout
import argparse,time
TAP=17.
APP=13.84
RISE=19.16

@dataclass
class Call:
    b:float
    camera:tuple
    aim:tuple
    lens:float
    roll:float
    plate:tuple
    marks:tuple
    hit:tuple
    droplet:tuple
    chorus:tuple
    surge:tuple=(0.,0.,0.,0.)
    mode:int=0
def incoming(b):
    pull=ease(b,13.858,15.081)
    gaze=1.-ease(b,13.976,15.35)
    shake=gauss(b,TAP,.126)
    knee=ease(b,15.01,16.734)
    listen=ease(b,TAP+.024,TAP+.333)
    turn=gauss(b,18.066,1.18)
    boom=gauss(b,17.42,.317)
    t=b-TAP
    zoom=1.-pull
    z=.089+5.88*pull+.171*shake-.193*knee+.136*listen-.154*turn
    camera=(.411*pull-.509*knee+.187*turn-.382*zoom*(1.-zoom),.532*pull+.20*knee-.385*turn,z)
    focal=(.022*pull-.017*knee,.417*pull-.062*boom,0.)
    roll=37.*gaze-3.1*pull+3.89*knee+.445*turn+shake*1.72
    # Foreground focus and travel in object space. The film returns to real time on contact.
    approach=ease(t,-.845,.021)
    h=2.84*(1.-approach)+.07
    bead=(1.63-1.071*approach,1.027*(1.-approach)-.41,h,.205*ease(t,-.836,-.56)*(1.-ease(t,.08,.286)))
    m=(1.-.119*gauss(b,TAP+.063,.102)+.052*gauss(b,TAP+.244,.172),
       listen,shake,boom)
    r=(t,1.-ease(t,.123,.776),gauss(b,TAP+.063,.129),pull)
    chorus=(.11*gauss(b,17.98,.241)+.072*gauss(b,19.,.157),0.,0.,0.)
    plate=('sun',mix(589.,619.,clip((b-13.89)/7.56)))
    return Call(b,camera,focal,50.,roll,plate,m,r,bead,chorus)
class Handset:
    def __init__(self,studio,strip=None):
        self.s=studio;self.g=studio.g
        self.strip=strip or Strip(self.g,studio.w)
        self.icons=readout.icons(self.g)
        self.controls=self.program('tap.frag')
        setup(self.controls[0],clouds=0,fields=1,guides=2,imageA=4,nextA=5)
    def program(self,fragment):
        g=self.g
        prefix=self.s.common+source('hooks.glsl')+'\n'
        p=g.program(vertex_shader=source('screen.vert'),fragment_shader=prefix+source(fragment))
        return p,g.vertex_array(p,[])
    def draw(self,shot,jitter=(0.,0.)):
        s=self.s;g=self.g
        s.base.use();s.base.clear(.01,.12,1.,1.,depth=1.)
        s.clouds.use(0);s.fields.use(1);self.icons.use(2)
        fraction=self.strip.bind((shot.plate,))[0]
        info=dict(size=(s.w,s.h),shift=(jitter[0]*2./s.w,jitter[1]*2./s.h),
                  stage=look(shot.camera,shot.aim,shot.roll),eye=shot.camera,
                  lens=1./tan(radians(.5*shot.lens)),sec=shot.b*BEAT,warmth=0.,
                  light=tuple(unit([-.51,.54,.93])),progress=shot.b,
                  marks=shot.marks,hit=shot.hit,droplet=shot.droplet,
                  chorus=shot.chorus,portion=fraction,surge=shot.surge,mode=shot.mode)
        g.disable(gl.BLEND|gl.DEPTH_TEST|gl.CULL_FACE)
        setup(self.controls[0],**info)
        self.controls[1].render(vertices=3)
        return info
    def accumulate(self,weight):
        s=self.s;g=self.g
        g.enable(gl.BLEND)
        g.blend_func=gl.ONE,gl.ONE
        s.blend.use();s.play.use(0)
        setup(s.add[0],frame=0,weight=weight)
        s.add[1].render(vertices=3)
        g.disable(gl.BLEND)
        s.gain=1.
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=incoming):
        self.draw(plan(b),jitter)
        self.accumulate(weight)
def reviews(lens,beats,samples,tag,plan):
    s=lens.s
    for b in beats:
        guard.budget(ROOT)
        t=time.monotonic()
        s.start()
        for j in range(samples):
            shift=(j+.5)/samples-.5
            m=b+shift*.416/(FPS*BEAT)
            lens.sample(m,(shift,(.618*(j+1))%1.-.5),1./samples,plan)
        img=s.rgb(round(b*FPS*BEAT))
        path=F/f'{tag}{b:g}.png'
        cv.imwrite(str(path),img[:,:,::-1])
        print(path.name,time.monotonic()-t,flush=True)
def args(beats,tag):
    a=argparse.ArgumentParser()
    a.add_argument('-w',default=768,type=int)
    a.add_argument('-n',default=2,type=int)
    a.add_argument('-b',nargs='+',type=float,default=beats)
    a.add_argument('--tag',default=tag)
    return a.parse_args()
if __name__=='__main__':
    a=args([13.84,13.96,14.07,14.19,14.36,14.58,14.84,15.,15.49,15.9,16.22,16.54,16.73,16.91,17.,17.134,17.28,17.51,17.77,18.09,18.435,18.91,19.24,19.59],'phone')
    reviews(Handset(Studio(a.w)),a.b,a.n,a.tag,incoming)

