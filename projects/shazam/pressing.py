"""A lacquer disc, the height of its type and the camera riding its outer grooves."""
from artist import *
from dataclasses import dataclass
from math import atan2,degrees
RADIUS=1.681
HEIGHT=.204
SPINDLE=np.array([.0,-1.216,HEIGHT])
SWITCH=46.047
def distance(t,span):
    # Integral of smootherstep, continued with unit speed.
    u=clip(t/span)
    return span*(2.5*u**4-3.*u**5+u**6)+max(.0,t-span)
def revolution(b,start=50.374,end=53.555,ramp=.627,brake=.69):
    rate=2.*pi/(end-start-.5*(ramp+brake))
    return -rate*(distance(b-start,ramp)-distance(b-end+brake,brake))+.074*gauss(b,49.34,.274)

TRACK=np.array([
# b             camera (local)      look at (local)             hfov    roll
[49.13,      .094,-1.671,2.274,    .018,-.073,.437,             48.,.0],
[49.31,     -.037,-1.582,2.221,    .016,-.063,.399,             48.,-.616],
[49.64,     -.204,-1.543,1.796,   -.132,-.068,.311,             49.,-4.1],
[49.951,    -.681,-.852,.826,     -.362,-.048,.291,             55.,-3.74],
[50.184,    -.813,-.442,.476,     -.318,-.019,.273,             62.,-6.37],
[50.356,    -.789,-.288,.362,     -.201,.0,.271,                67.,-11.31],
[50.562,    -.531,-.197,.285,      .131,.033,.271,              68.,-11.22],
[50.791,    -.257,-.121,.294,      .236,-.046,.271,             68.,-7.1],
[51.052,     .084,-.097,.337,      .469,-.383,.244,             67.,-4.06],
[51.35,      .405,.538,.416,       .184,-1.221,.198,            67.,-4.1],
[52.1,       .635,.926,4.312,      .023,-1.211,.035,            61.,11.18],
[52.47,      .23,.47,5.963,        .0,-1.216,.069,              58.,11.91],
[52.83,     -.16,-.694,6.759,      .053,-1.197,.076,            56.,7.14],
[53.17,     -.289,-1.241,7.043,    .071,-1.189,.081,            55.,3.2],
[53.72,     -.294,-1.756,7.27,     .099,-1.22,.068,             54.,2.74],
[54.11,     -.181,-1.645,7.354,    .101,-1.267,.046,            54.,1.4]
])
TRACKING=PchipInterpolator(TRACK[:,0],TRACK[:,1:],axis=0)
def horizon_angle(values):
    pos,aim=values[:3],values[3:6]
    basis=look(pos,aim)
    right=unit(np.cross([0.,0.,1.],basis[:,2]))
    return atan2(right@basis[:,1],right@basis[:,0])
def bank():
    x=np.arange(49.13,53.01,.018)
    angles=np.unwrap([horizon_angle(TRACKING(b)) for b in x])*180./pi
    return PchipInterpolator(x,angles)
BANKING=bank()
def firstspin(b):
    ref=headline(b)
    if b<49.13:return ref
    raw=TRACKING(max(49.13,min(54.11,b)))
    xx=clip((b-49.13)/.369)
    h=ease(b,49.13,49.499)
    eye=np.array(ref.camera)*(1.-h)+(ORIGIN+raw[:3])*h
    aim=np.array(ref.aim)*(1.-h)+(ORIGIN+raw[3:6])*h
    roll=raw[-1]+float(BANKING(min(52.75,b)))*ease(b,49.679,50.273)
    roll=mix(roll,raw[-1]-360.,ease(b,51.356,52.746))
    return replace(ref,camera=tuple(eye),aim=tuple(aim),lens=mix(ref.lens,float(raw[6]),h),
                   roll=mix(ref.roll,float(roll),h))
def platter(g):
    # A thin lathed edge, runout band, paper, shoulder, centre hole and reverse.
    profile=[
     (.0107,-.0341),(.0095,-.0328),(.0095,.0008),(.0102,.0027),
     (.0115,.0031),(.016,.00291),(.053,.00291),(.057,.0035),(.060,.003),
     (.316,.003),(.323,.00274),(.325,.0013),(.327,.00028),(.332,.00006),
     (.357,.00014),(.367,.00025),(.371,.00016),(.38,.00006),(.961,.00006),
     (.973,.00031),(.98,.0011),(.987,.0026),(.993,.0028),
     (.9966,.0019),(.999,.0006),(1.,-.0034),(1.,-.0268),
     (.999,-.0316),(.997,-.0334),(.993,-.0349),(.012,-.0345),(.0107,-.0341)]
    n=643;m=len(profile)
    uv=np.stack(np.meshgrid(np.linspace(0.,2.*pi,n),np.arange(m),indexing='ij'),axis=-1)
    theta=uv[:,:,0].reshape(-1);segments=np.asarray(profile)
    normal=segments[(np.arange(m)+1)%m]-segments[(np.arange(m)-1)%m]
    normal[:]=normal/np.linalg.norm(normal,axis=1)[:,None]
    radial,z=np.tile(segments,(n,1)).T
    dr,dz=np.tile(normal,(n,1)).T
    c=np.cos(theta);t=np.sin(theta)
    data=np.stack((c*radial,t*radial,z,-c*dz,-t*dz,dr),axis=1).astype('f')
    first=np.arange(m*n).reshape(n,m)[:-1,:-1].ravel()
    ids=first[:,None]+np.array([0,m,1,m,m+1,1])
    return g.buffer(data),g.buffer(ids.astype('i'))
@dataclass
class Plate:
    shot:Call
    center:tuple
    turn:float
    press:float
    shade:float
    flash:float
    visible:float=1.
def static(b):
    shot=firstspin(b)
    orbit=revolution(b)
    up=shot.surge[2]
    center=ORIGIN+SPINDLE+np.array((0.,-1.281*(1.-up),-.204*(1.-up)))
    return Plate(shot,tuple(center),orbit,ease(b,50.742,51.467),ease(b,49.859,50.392)*(1.-ease(b,51.327,51.911)),gauss(b,51.163,.223),ease(b,46.19,46.63))
def settype(b,plate,centers):
    data=place(b,centers)
    k=plate.press
    # The disc and the credit share one rigid angular coordinate.
    c=cos(plate.turn);s=sin(plate.turn)
    cx,cy,z=SPINDLE
    x=data[:,0]-cx;y=data[:,1]-cy
    data[:,0]=c*x-s*y+cx
    data[:,1]=s*x+c*y+cy
    data[:,6]+=plate.turn
    # Compression reaches the lacquer in reading order.
    phi=np.clip((b-50.651-.217*centers)/.814,0.,1.)
    bend=phi*phi*(3.-2.*phi)
    data[:,3]=data[:,3]*(1.-bend)+.0027*bend
    data[:,2]=data[:,2]*(1.-bend)+(z+.0034)*bend
    data[:,4:6]*=(1.-bend)[:,None]
    offset=np.array(plate.center)-ORIGIN-SPINDLE
    data[:,:3]+=offset*ease(b,47.688,47.972)
    return data
class Press(Artist):
    def __init__(self,studio):
        super().__init__(studio)
        g=self.g
        prefix=studio.common+source('hooks.glsl')+'\n'
        shared=prefix+source('stock.glsl')+'\n'+source('foldlight.glsl')+'\n'
        ground=g.program(vertex_shader=source('screen.vert'),fragment_shader=shared+source('ground.frag'))
        self.floor=ground,g.vertex_array(ground,[])
        disc=g.program(vertex_shader=prefix.replace('#version 430','#version 430\n#define VERTEX')+source('vinyl.vert'),
                      fragment_shader=shared+source('vinyl.frag'))
        self.lathe,self.spinids=platter(g)
        self.disc=disc,g.vertex_array(disc,[(self.lathe,'3f 3f','p','n')],self.spinids)
        for shader in (ground,disc):
            setup(shader,clouds=0,fields=1,guides=2,art=3,origin=tuple(ORIGIN))
    def info(self,jitter,plate):
        s=self.s
        shot=plate.shot
        return dict(size=(s.w,s.h),shift=(jitter[0]*2./s.w,jitter[1]*2./s.h),
                  stage=look(shot.camera,shot.aim,shot.roll),eye=shot.camera,
                  lens=1./tan(radians(.5*shot.lens)),sec=shot.b*BEAT,warmth=.83,
                  light=tuple(unit([-.51,.54,.93])),progress=shot.b,
                  marks=shot.marks,chorus=shot.chorus,surge=shot.surge,
                  spindle=plate.center,turn=plate.turn,press=plate.press,
                  shade=plate.shade,flash=plate.flash,show=plate.visible)
    def stage(self,info,plate):
        s=self.s;g=self.g
        s.base.use();s.base.clear(.014,.019,.03,1.,depth=1.)
        s.clouds.use(0);s.fields.use(1);self.labels.use(2);self.cover.use(3)
        g.disable(gl.BLEND|gl.DEPTH_TEST|gl.CULL_FACE)
        setup(self.floor[0],**info)
        self.floor[1].render(vertices=3)
    def draw_vinyl(self,info,plate):
        g=self.g
        g.enable(gl.DEPTH_TEST)
        if plate.visible<.99999:
            g.enable(gl.BLEND)
            g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        setup(self.disc[0],**info)
        self.disc[1].render()
        g.disable(gl.BLEND)
        g.disable(gl.DEPTH_TEST)
    def draw_type(self,info,plate):
        g=self.g
        g.enable(gl.DEPTH_TEST)
        p,vao=self.tracer
        self.type.use(4)
        state=settype(plate.shot.b,plate,self.centers)
        setup(p,**info)
        p['glyphs'].write(state)
        vao.render()
        g.disable(gl.DEPTH_TEST)
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=static):
        if b<SWITCH:
            return super().sample(b,jitter,weight,headline)
        plate=plan(b)
        info=self.info(jitter,plate)
        self.stage(info,plate)
        self.draw_vinyl(info,plate)
        self.draw_type(info,plate)
        self.accumulate(weight)

if __name__=='__main__':
    a=args([46.17,46.68,47.24,47.96,48.31,49.03,49.45,49.68,49.87,50.07,50.32,50.49,50.71,50.86,51.03,51.17,51.29,51.47,51.68,51.884,52.09,52.36,52.62,52.81,53.03,53.18,53.4,53.67],'spin')
    reviews(Press(Studio(a.w)),a.b,a.n,a.tag,static)

