"""The dawn returns as the missing stop, then traces the two hooks."""
from wavefront import *
import liquid

MOTION=np.array([
# b             ball x   ball y   radius     scaleY   color
[70.576,        .1216,    .0127,   .0,        1.,       .0],
[70.72,         .12,      .015,    .0681,     1.,       .0],
[70.89,         .063,     .099,    .163,      1.22,     .03],
[71.153,       -.331,     .229,    .33,       .89,      .083],
[71.389,       -.588,     .051,    .391,      .94,      .13],
[71.557,       -.501,    -.037,    .342,      .793,     .16],
[71.842,       -.212,     .094,    .302,      1.03,     .29],
[72.146,        .229,    -.049,    .199,      .898,     .46],
[72.392,        .526,     .093,    .114,      1.031,    .77],
[72.634,        .637,    -.112,    .082,      .79,      .96],
[72.847,        .636,    -.004,    .0628,     1.07,     1.],
[73.023,        .631,    -.094,    .063,      .884,     1.],
[73.16,         .627,    -.052,    .0573,     1.006,    1.],
[73.384,        .618,    -.081,    .057,      .943,     1.],
[73.795,        .6174,   -.0737,   .0572,     1.,       1.],
[74.478,        .615,    -.076,    .0574,     1.,       1.],
[74.997,        .648,    -.086,    .063,      .897,     1.],
[75.231,        .628,     .022,    .103,      1.11,     1.],
[75.667,        .357,     .271,    .224,      .917,     1.],
[76.049,        .112,    -.073,    .149,      1.314,    1.],
[76.238,        .086,    -.253,    .081,      .871,     1.],
[76.417,        .086,    -.258,    .057,      1.,       1.]])
BALL=PchipInterpolator(MOTION[:,0],MOTION[:,1:],axis=0)
def finish(b):
    ref=tidal(AXIS)
    x,y,r,tall,blue=BALL(min(76.416,max(AXIS,b)))
    y+=.024*ease(b,72.318,72.75)*(1.-ease(b,74.9,75.61))
    split=ease(b,70.662,71.322)
    trail=ease(b,71.286,72.749)
    store=ease(b,75.016,76.233)
    roll=2.741*gauss(b,71.48,.326)-1.863*gauss(b,71.946,.43)
    marks=(split,trail,store,float(blue))
    calm=ease(b,72.587,73.628)
    lens=62.-4.636*ease(b,70.569,71.866)+2.71*ease(b,72.342,74.516)
    zoom=.97+.059*gauss(b,72.651,.324)+.025*ease(b,73.051,74.687)
    w=(zoom,float(roll),calm,ease(b,76.012,76.353))
    lig=(ease(b,76.197,77.291),ease(b,76.499,77.612),
         ease(b,77.303,78.69),ease(b,78.011,79.  ))
    return replace(ref,b=b,lens=lens,roll=roll,marks=marks,droplet=(float(x),float(y),float(r),float(tall)),
                   chorus=w,surge=lig)
def end_titles(g):
    plain=face_mask('Saved','Shrikhand',.692,.47,0)
    # A thin penumbra over the moving shore and an undisturbed last signature.
    field=liquid.distance(cv.resize(plain,(1728,972),interpolation=cv.INTER_AREA))
    fluid=g.texture((1728,972),1,field,dtype='f2')
    signature=face_mask('Shazam','Strong',.349,.15)
    word=g.texture((2304,1296),1,signature)
    word.build_mipmaps()
    for tex in (fluid,word):tex.repeat_x=False;tex.repeat_y=False
    return fluid,word
class Closing(Page):
    def __init__(self,studio,cover=None,strip=None):
        super().__init__(studio,cover,strip)
        g=self.g
        self.saved,self.name=end_titles(g)
        shader=studio.common+source('hooks.glsl')+'\n'+source('stock.glsl')+'\n'+source('surf.glsl')+'\n'+source('stop.frag')
        p=g.program(vertex_shader=source('screen.vert'),fragment_shader=shader)
        self.close=p,g.vertex_array(p,[])
        setup(p,clouds=0,fields=1,art=3,film1=4,film1b=5,film2=6,film2b=7,
              film3=8,film3b=9,word=11,signature=12)
    def after(self,shot,jitter):
        s=self.s;g=self.g
        s.base.use();s.base.clear(.01,.12,1.,1.,depth=1.)
        s.clouds.use(0);s.fields.use(1);self.cover.use(3)
        self.saved.use(11);self.name.use(12)
        age=clip((shot.b-AXIS)/(76.739-AXIS))
        fractions=self.strip.bind((('spray',123.+41.*age),('white',640.+53.*age),('sun',594.+27.*age)))
        info=dict(size=(s.w,s.h),shift=(jitter[0]*2./s.w,jitter[1]*2./s.h),
                  stage=look(shot.camera,shot.aim,shot.roll),eye=shot.camera,
                  lens=1./tan(radians(.5*shot.lens)),sec=shot.b*BEAT,warmth=.83,
                  light=tuple(unit([-.51,.54,.93])),progress=shot.b,droplet=shot.droplet,
                  marks=shot.marks,chorus=shot.chorus,surge=shot.surge,portion=fractions)
        g.disable(gl.BLEND|gl.DEPTH_TEST|gl.CULL_FACE)
        p,vao=self.close
        setup(p,**info)
        vao.render(vertices=3)
        s.flatStock=ease(shot.b,77.119,78.981)
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=finish):
        if b<AXIS:return super().sample(b,jitter,weight,tidal)
        self.after(plan(b),jitter)
        self.accumulate(weight)

if __name__=='__main__':
    a=args([70.561,70.717,70.94,71.09,71.34,71.51,71.778,71.969,72.174,72.397,72.616,
            72.841,73.11,73.48,74.17,74.661,75.21,75.371,75.548,75.71,75.98,76.179,
            76.398,76.58,76.747,76.974,77.174,77.35,77.54,77.73,77.93,78.11,78.29,78.473,
            78.633,78.826,79.12,80.109,82.,83.73],'saved')
    reviews(Closing(Studio(a.w)),a.b,a.n,a.tag,finish)

