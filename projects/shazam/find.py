"""The warm photograph is printed into the song result on the phone."""
from phone import *
from scipy.interpolate import PchipInterpolator
import sleeve

TRACK='Cold Funk'
ARTIST='Kevin MacLeod'
COUNT='79,193'
BYLINE=(101.,528.4,164.,17.65)
NAME=(96.4,490.1,156.,23.4)
def layers(g):
    title=readout.Mask()
    title.type('Cold',52.7,490.1,68.6,23.4,'Strong')
    title.type('Funk',135.9,490.1,76.4,23.4,'Strong')
    artist=readout.Mask()
    artist.type(ARTIST,*BYLINE,'Book')
    support=readout.Mask()
    support.type(COUNT,65.,564.,38.,11.,'Text')
    support.type('Open in Apple Music',188.,635.3,172.,17.3,'Semibold')
    support.type('Top Songs',72.,799.2,110.,23.,'Strong')
    support.status()
    image=np.stack((title.array(),artist.array(),support.array()),axis=2)
    h,w,c=image.shape
    tex=g.texture((w,h),c,image)
    tex.repeat_x=False;tex.repeat_y=False
    tex.build_mipmaps()
    return tex

LENS=47.
# A gate described by screen pixels in device space. A camera that shares
# its optical axis with that gate preserves the original photograph exactly.
ANGLES=np.array([
# beat, focus x y, width, yaw, pitch, roll
 [39.000, 220.,220.,440.,0.,0.,0.],
 [39.176, 220.5,219.,438.,-.19,.063,.17],
 [39.356, 224.,231.,476.,-1.6,1.3,-1.3],
 [39.728, 249.,303.,863.,-12.,10.1,-8.7],
 [40.118, 268.,321.,1308.,-24.,9.2,-14.8],
 [40.383, 266.,331.,1392.,-22.2,5.1,-14.3],
 [40.682, 235.,351.,1263.,-17.5,2.4,-12.1],
 [41.184, 216.,433.,588.,-6.1,-4.9,-4.1],
 [41.661, 212.,446.,517.,-2.8,-1.9,-1.27],
 [42.295, 212.,452.,503.,.62,-1.1,-.29],
 [43.115, 211.,453.,498.,2.83,.41,.83],
 [44.104, 204.,459.,485.,3.21,1.2,1.28],
 [44.616, 171.,481.,421.,4.22,2.16,2.06],
 [45.046, 124.,506.,285.,9.2,5.8,4.4],
 [45.441, 101.,523.,202.,11.1,8.43,4.96],
 [46.0,   101.,528.4,199.,4.2,2.6,.6],
 [47.0,   101.,528.4,201.,.0,.0,.0]
])
VISION=PchipInterpolator(ANGLES[:,0],ANGLES[:,1:],axis=0)
def focus(x,y,width,yaw,pitch,lens=LENS):
    target=(np.array((x,y))-np.array(readout.CENTER))*np.array([1.,-1.])/readout.P
    size=width/readout.P
    d=.5*size/tan(radians(.5*lens))
    aim=np.array([*target,0.])
    pos=aim+oriented((pitch,yaw,0.))@np.array([0.,0.,d])
    return tuple(pos),tuple(aim)
def result(b):
    x,y,width,yaw,pitch,roll=VISION(max(39.,min(47.,b)))
    pos,aim=focus(x,y,width,yaw,pitch)
    strike=ease(b,39.07,39.71)
    pressure=gauss(b,39.32,.16)
    marks=(strike,pressure,ease(b,39.23,39.728),1.)
    groove=(.657+.13*soft(b,39.83,41.2),b*.8945,0.,0.)
    return Call(b,pos,aim,LENS,float(roll),('sun',600.),marks,(0.,0.,0.,0.),(0.,0.,0.,0.),groove)
class Found(Handset):
    def __init__(self,studio):
        self.s=studio;self.g=studio.g
        self.labels=layers(self.g)
        self.cover=sleeve.texture(self.g)
        g=self.g
        base=source('tap.frag')
        block=base[base.index('float safe('):base.index('vec3 headspace(')]
        block+=base[base.index('vec3 glass('):base.index('vec3 status(')]
        prefix=studio.common+source('hooks.glsl')+'\n'+block+'\n'
        src=prefix+source('stock.glsl')+'\n'+source('result.frag')
        p=g.program(vertex_shader=source('screen.vert'),fragment_shader=src)
        self.controls=p,g.vertex_array(p,[])
        setup(p,clouds=0,fields=1,guides=2,art=3)
    def draw(self,shot,jitter=(0.,0.)):
        s=self.s;g=self.g
        s.base.use();s.base.clear(.014,.019,.03,1.,depth=1.)
        s.clouds.use(0);s.fields.use(1);self.labels.use(2);self.cover.use(3)
        info=dict(size=(s.w,s.h),shift=(jitter[0]*2./s.w,jitter[1]*2./s.h),
                  stage=look(shot.camera,shot.aim,shot.roll),eye=shot.camera,
                  lens=1./tan(radians(.5*shot.lens)),sec=shot.b*BEAT,warmth=.83,
                  light=tuple(unit([-.51,.54,.93])),progress=shot.b,
                  marks=shot.marks,chorus=shot.chorus,surge=shot.surge)
        g.disable(gl.BLEND|gl.DEPTH_TEST|gl.CULL_FACE)
        setup(self.controls[0],**info)
        self.controls[1].render(vertices=3)
        return info
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=result):
        self.draw(plan(b),jitter)
        self.accumulate(weight)

if __name__=='__main__':
    a=args([39.,39.17,39.32,39.47,39.59,39.82,40.13,40.39,40.62,40.91,41.26,41.58,42.,42.63,43.21,44.,44.63,45.1,45.42,46.],'found')
    reviews(Found(Studio(a.w)),a.b,a.n,a.tag,result)

