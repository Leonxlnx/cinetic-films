"""The Library page curls into a breaking wave. The camera clears the
right edge and flies through the print toward a real photograph of sunrise."""
from home import *
from dataclasses import replace
from facets import face_mask
from jacket import sheet

WAVE=64.418
AXIS=70.576
ENDPAGE=64.418
# Right/up/depth are expressed in the 440pt screen. During the turn the
# camera sweeps through the cylinder from the high-x end to the low-x end.
LENSROLL=np.array([
# b             camera                    aim             lens     roll
[64.40,      130.,306.,358.,      155.7,305.6,0.,          47.,-1.76],
[64.767,     146.,289.,392.,      161.3,307.1,14.2,        47.,-2.95],
[65.096,     176.,242.,516.,      174.,314.,62.6,          47.,-3.63],
[65.338,     261.,209.,571.,      209.,343.,149.,          51.,-7.12],
[65.68,      262.,229.,633.,      222.,355.,210.,          52.,-6.1],
[66.024,     197.,251.,656.,      219.,330.,223.,          51.,1.133],
[66.736,     196.,268.,637.,      219.,321.,218.,          50.,1.713],
[67.552,     221.,302.,623.,      217.,319.,216.,          50.,-1.114],
[67.818,     257.,312.,601.,      222.,322.,201.,          50.,-3.612],
[68.147,     376.,274.,501.,      257.,326.,182.,          54.,-14.217],
[68.512,     513.,236.,363.,      341.,344.,156.,          62.,-18.538],
[68.89,      607.,268.,173.,      341.,349.,124.,          67.,-13.961],
[69.172,     531.,309.,129.,      316.,333.,124.,          69.,-2.23],
[69.368,     419.,337.,107.,      248.,319.,139.,          73.,5.244],
[69.566,     333.,369.,114.,      123.,281.,127.,          77.,14.41],
[69.861,     229.,369.,163.,       28.,269.,156.,          79.,17.13],
[70.144,     135.,311.,186.,      -80.,328.,163.,          76.,8.247],
[70.352,      67.,280.,158.,     -131.,331.,124.,          69.,-1.18],
[70.576,     -22.,321.,127.,     -260.,321.,127.,          62.,.0]])
PAPERTRAVEL=PchipInterpolator(LENSROLL[:,0],LENSROLL[:,1:],axis=0)
CREST=np.array([
# b            base     tip angle    skew    twist   fluid
[64.396,      954.,       .086,      0.,     .0,     .0],
[64.639,      897.,       1.33,     -8.,    -.161,   .0],
[64.883,      635.,       3.76,    -53.,    -.21,    .02],
[65.027,      551.,       4.528,   -82.,    -.29,    .08],
[65.357,      405.,       5.19,    -56.,    -.11,    .21],
[65.769,      332.,       5.073,   -16.,     .052,   .378],
[66.18,       318.,       5.113,    -1.,     .049,   .58],
[66.891,      317.,       5.066,     9.,     .042,   .617],
[67.627,      321.,       5.103,    -3.,    -.042,   .619],
[68.167,      324.,       5.276,   -16.,     .116,   .739],
[68.861,      329.,       5.164,    22.,     .283,   .844],
[69.591,      324.,       5.322,   -13.,    -.217,   .906],
[70.586,      321.,       5.091,    11.,     .191,   .636]])
LIP=PchipInterpolator(CREST[:,0],CREST[:,1:],axis=0)
def plane(v):
    return np.array([v[0]-220.,419.5-v[1],v[2]])/108.
def tidal(b):
    ref=lookup(b)
    if b<WAVE:return ref
    p=PAPERTRAVEL(min(AXIS,b))
    u=ease(b,WAVE,64.839)
    pos=tuple(plane(p[:3])*u+(1.-u)*np.array(ref.camera))
    aim=tuple(plane(p[3:6])*u+(1.-u)*np.array(ref.aim))
    edge,angle,skew,twist,flow=LIP(min(b,AXIS))
    a=(float(edge),float(angle),float(skew),float(twist))
    light=(float(flow),ease(b,65.95,67.63),ease(b,67.046,68.553),ease(b,69.767,AXIS))
    return replace(ref,camera=pos,aim=aim,roll=mix(ref.roll,float(p[-1]),u),lens=float(p[-2]),surge=a,chorus=light)
def intertitles(g):
    specs=[('Found.','Anton',.79,.596,0),('And saved.','Shrikhand',.808,.626,1),
           ('Saved.','Shrikhand',.801,.62,1)]
    atlas=np.stack([face_mask(*spec) for spec in specs])
    d,h,w=atlas.shape
    image=g.texture_array((w,h,d),1,atlas)
    image.repeat_x=False;image.repeat_y=False
    image.build_mipmaps()
    return image
def plates(b):
    t=clip((b-WAVE)/(AXIS-WAVE))
    return (('spray',165.-42.*t),('white',694.-54.*t),('sun',565.+29.*t))
class Page(Library):
    def __init__(self,studio,cover=None,strip=None):
        super().__init__(studio,cover)
        g=self.g
        self.strip=strip or Strip(g,studio.w)
        self.titles=intertitles(g)
        vert=studio.common.replace('#version 430','#version 430\n#define VERTEX')
        vsrc=vert+source('curl.vert')
        fsrc=self.shared+source('library.glsl')+'\n'+source('surf.glsl')+'\n'
        pool=g.program(vertex_shader=source('screen.vert'),fragment_shader=fsrc+source('roll.frag'))
        wall=g.program(vertex_shader=vsrc,fragment_shader=fsrc+source('curl.frag'))
        self.paper,self.turn=sheet(g,181,274)
        self.surface=wall,g.vertex_array(wall,[(self.paper,'2f','uv')],self.turn)
        self.pool=pool,g.vertex_array(pool,[])
        for p in (pool,wall):
            setup(p,clouds=0,fields=1,guides=2,art=3,library=11,letters=10,
                  film1=4,film1b=5,film2=6,film2b=7,film3=8,film3b=9)
    def run(self,shot,jitter):
        s=self.s;g=self.g
        s.base.use();s.base.clear(.01,.12,1.,1.,depth=1.)
        s.clouds.use(0);s.fields.use(1);self.labels.use(2);self.cover.use(3)
        self.tab.use(11);self.titles.use(10)
        fractions=self.strip.bind(plates(shot.b))
        info=dict(size=(s.w,s.h),shift=(jitter[0]*2./s.w,jitter[1]*2./s.h),
                  stage=look(shot.camera,shot.aim,shot.roll),eye=shot.camera,
                  lens=1./tan(radians(.5*shot.lens)),sec=shot.b*BEAT,warmth=.83,
                  light=tuple(unit([-.51,.54,.93])),progress=shot.b,hit=shot.hit,
                  marks=shot.marks,chorus=shot.chorus,surge=shot.surge,portion=fractions)
        g.disable(gl.BLEND|gl.DEPTH_TEST|gl.CULL_FACE)
        p,vao=self.pool
        setup(p,**info)
        vao.render(vertices=3)
        p,vao=self.surface
        setup(p,**info)
        g.enable(gl.DEPTH_TEST)
        vao.render(instances=1)
        g.disable(gl.DEPTH_TEST)
        s.flatStock=1.-ease(shot.b,65.15,65.871)
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=tidal):
        if b<WAVE:return super().sample(b,jitter,weight,lookup)
        self.run(plan(b),jitter)
        self.accumulate(weight)

if __name__=='__main__':
    a=args([64.41,64.73,64.95,65.09,65.19,65.33,65.42,65.58,65.73,65.92,66.17,66.56,67.06,
           67.52,67.79,68.046,68.17,68.34,68.51,68.76,68.91,69.13,69.31,69.51,69.698,
           69.85,69.98,70.13,70.31,70.44,70.54,70.576],'curl')
    reviews(Page(Studio(a.w)),a.b,a.n,a.tag,tidal)

