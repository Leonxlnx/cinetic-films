"""The still rig. Linear lens model, warm and cool cycloramas, review display and prints."""
from machine import *
import engrave
from bird import Kingfisher

STUDIO="""#version 330
in vec2 uv;
uniform float time, mode, lamp, pool;
uniform vec2 center;
uniform vec3 custom;
out vec4 outColor;
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
float beam(vec2 p,vec2 origin,vec2 r){vec2 d=(p-origin)/r;return exp(-dot(d,d));}
void main(){
    vec2 p=uv;float t=time;
    float high=beam(p,vec2(.34+.036*lamp,.69),vec2(.41,.44));
    vec3 ivory=mix(vec3(.874,.875,.84),vec3(.979,.975,.945),uv.y)+vec3(.043,.041,.045)*high;
    vec3 pale=mix(vec3(.794,.841,.914),vec3(.949,.964,.974),uv.y)+vec3(.083,.064,.043)*high;
    vec3 blue=mix(vec3(.012,.065,.413),vec3(.091,.236,.918),uv.y)+vec3(.069,.118,.121)*high;
    vec3 dark=mix(vec3(.008,.015,.037),vec3(.033,.071,.165),uv.y)+vec3(.105,.142,.206)*high;
    vec3 c=mix(ivory,pale,clamp(mode,0.,1.));
    c=mix(c,blue,clamp(mode-1.,0.,1.));
    c=mix(c,dark,clamp(mode-2.,0.,1.));
    c=mix(c,custom,clamp(mode-3.,0.,1.));
    float sweep=beam(p,vec2(.83+.16*lamp,.18),vec2(.256,.83));
    c+=vec3(.035,.033,.026)*sweep*clamp(4.-mode,.0,1.);
    c*=1.-.28*pool*beam(p,center,vec2(.238,.031));
    outColor=vec4(clamp(c+(noise(gl_FragCoord.xy)-.5)*.003,0.,1.),1.);
}"""

def make_press(c):
    frag=(D/'press.frag').read_text(encoding='ascii')
    frag=frag.replace('// SURFACES',DEFINES).replace('// PRINT_FUNCTION',(D/'stock.frag').read_text(encoding='ascii'))
    return c.program(vertex_shader=(D/'press.vert').read_text(encoding='ascii'),fragment_shader=material(frag))
@dataclass
class Active:
    shutter:float=0.
    spin:float=0.
    printKey:float=0.
    extend:float=.0
    aperture:float=.85
    flash:float=.0
    feed:float=.0
    turn:float=.0
    curl:float=.0
    cardOffset:tuple=CARD
    exposure:float=1.
    tint:float=.0
    markLight:float=1.
    reveal:float=1.
    contact:float=0.
    tiltBias:float=.0
    review:float=-1.
    cardMat:object=None
    occlude:float=.0
    bg:float=0.
    field:tuple=(.953,.949,.922)
    pool:float=0.
    center:tuple=(.5,.117)
    def write(self,program):
        values=self.__dict__.copy()
        if values['cardMat'] is None:values['cardMat']=ry(-self.turn)
        setval(program,**values)

class Rig:
    def __init__(self,c):
        self.c=c;self.p=make_press(c)
        self.bg=Pass(c,STUDIO)
        self.body=Batch(c,machine(),self.p)
        self.card=Batch(c,lenticular(),self.p)
        self.maps=[tex(c,x()) for x in [engrave.face,engrave.keymark,engrave.ring,engrave.dial,engrave.output]]
        self.blank=tex(c,np.full((16,16,3),235,np.uint8),mips=False)
        self.dummy=c.texture_array((4,4,1),4)
        self.archive=None
        self.message=None
        setval(self.p,faceMap=0,keyMap=1,ringMap=2,dialMap=3,stockMap=4,finder=5,negative=6,messageMap=7)
    def draw(self,target,pose,active=None,time=0.,machine=True,stock=False,display=None,mask=False,init=True):
        if active is None:active=Active()
        if init:
            target.use()
            if not mask:self.bg.draw(mode=active.bg,time=time,lamp=pose.lamp,custom=active.field,pool=active.pool,center=active.center)
        self.c.enable(gl.DEPTH_TEST)
        pose.write(self.p);active.write(self.p)
        for i,v in enumerate(self.maps):v.use(i)
        (display or self.blank).use(5)
        if self.archive:self.archive.bind(self.p,6)
        else:self.dummy.use(6);setval(self.p,nViews=0.)
        (self.message or self.blank).use(7)
        if machine:self.body.render()
        if stock:self.card.render()
    def release(self):
        for x in self.maps+[self.blank,self.dummy,self.body,self.card,self.p,self.bg]:x.release()

def proofs(width=1280,label='metal'):
    start=time.monotonic()
    c=gl.create_standalone_context(require=330)
    guard.budget(D,10)
    r=Rig(c);tar=Target(c,width,samples=4)
    print('Build',round(time.monotonic()-start,3),guard.report(D))
    bird=Kingfisher(c);photo=Target(c,1160,716,samples=4)
    bird.draw(photo,Pose(xy=(931.,457.),s=7.29,yaw=-16.,pitch=25.,roll=-11.),phase=.18,bg=2.)
    picture=photo.resolve()
    cases=[
        (Pose(s=11.4,yaw=0.,pitch=.0,roll=.0),Active(bg=0.),True,False),
        (Pose(xy=(917.,535.),s=11.64,yaw=-21.,pitch=22.3,roll=-8.,lamp=.23),Active(bg=1.),True,False),
        (Pose(s=11.74,yaw=202.,pitch=12.,roll=5.,lamp=-.38),Active(bg=1.),True,False),
        (Pose(a=(-35.,34.,4.),xy=(761.,572.),s=49.3,yaw=31.,pitch=57.,roll=-9.,lamp=.17),Active(bg=0.),True,False),
        (Pose(a=(19.51,1.08,23.1),s=29.2,yaw=-22.,pitch=10.,roll=-7.,lamp=.38),Active(bg=3.),True,False),
        (Pose(a=(.0,20.,.0),s=7.94,yaw=-17.,pitch=21.,roll=-7.,lamp=.29),Active(bg=.1,feed=43.),True,True),
        (Pose(a=(-34.,-4.,-13.),s=25.88,yaw=218.,pitch=18.,roll=4.,lamp=-.46),Active(bg=0.),True,False),
        (Pose(a=(0.,0.,0.),s=17.36,yaw=-18.,pitch=6.,roll=-4.,lamp=.28),Active(bg=2.,cardOffset=(0.,0.,.0)),False,True),
    ]
    for i,(pose,act,machine,stock) in enumerate(cases):
        start=time.monotonic()
        r.draw(tar,pose,act,display=picture,machine=machine,stock=stock)
        out=tar.read()
        print(i,round(time.monotonic()-start,3))
        write_jpg(out,f'{label}-{i}.jpg')
    print(guard.report(D))
    bird.release();photo.release();r.release();tar.release();c.release()
if __name__=='__main__':proofs(int(sys.argv[1]) if len(sys.argv)>1 else 1280)
