"""The jacket wraps around the record, then becomes the thumbnail on the phone."""
from pressing import *
from dataclasses import replace
from facets import face_mask
WIDTH=3.588
BINDING=.076
MIDDLE=.164
CLOSED=MIDDLE+BINDING
HOME=56.
MATCH=.968
BACKBEAT=np.array([
# b             camera (local)         look (local)          lens     roll
[52.18,    .573,.837,4.731,       .019,-1.216,.056,           60.,11.18],
[52.44,    .371,.528,5.872,        .0,-1.213,.068,           58.,11.94],
[52.81,    .494,.154,7.729,      -.543,-1.26,.136,           54.,6.238],
[53.264,   .228,-1.332,8.214,    -.976,-1.19,.114,           52.,2.11],
[53.531,  -.738,-1.741,7.68,    -1.156,-1.19,.169,           52.,-2.51],
[53.905, -3.417,-2.14,6.897,     -.914,-1.18,.489,           55.,-9.34],
[54.181, -3.323,-2.397,6.744,    -.347,-1.20,.416,           56.,-9.76],
[54.393, -2.569,-2.57,6.484,     -.091,-1.21,.331,           56.,-7.92],
[54.705, -1.214,-2.29,7.293,     -.023,-1.21,.262,           54.,-5.01],
[54.916,  -.611,-2.13,7.589,     -.016,-1.216,.249,          53.,-3.23],
[55.236,   .215,-1.625,7.796,     .0,-1.216,.241,            52.,1.411],
[55.474,   .327,-1.173,7.563,     .0,-1.216,.24,             51.,2.07],
[55.791,   .098,-1.138,4.827,     .0,-1.216,.24,             48.,.69],
[56.,      .0,-1.216,CLOSED+.5*WIDTH*MATCH/tan(radians(.5*LENS)),.0,-1.216,CLOSED,LENS,.0]
])
DOLLY=PchipInterpolator(BACKBEAT[:,0],BACKBEAT[:,1:],axis=0)
def convert(b):
    ref=firstspin(b)
    if b<52.252:return ref
    p=DOLLY(clip((b-52.18)/(56.-52.18))*(56.-52.18)+52.18)
    influence=ease(b,52.26,52.896)
    eye=np.array(ref.camera)*(1.-influence)+(ORIGIN+p[:3])*influence
    aim=np.array(ref.aim)*(1.-influence)+(ORIGIN+p[3:6])*influence
    return replace(ref,camera=tuple(eye),aim=tuple(aim),lens=mix(ref.lens,float(p[6]),influence),
                   roll=mix(ref.roll,float(p[-1])-360.,influence))
def packing(b):
    plate=static(b)
    eff=ease(b,52.64,53.506)
    hit=max(.0,b-53.456)
    clip=.027*sin(17.2*hit)*math.exp(-hit*8.81)
    z=eff*(-.067)+clip
    p=tuple(np.array(plate.center)+[0.,0.,z])
    return replace(plate,shot=convert(b),center=p)
def wrap(b):
    # The board arrives under the hovering disc. The two short retaining
    # flaps fold first. Only the spine and printed gate are visible at rest.
    origin=ORIGIN+SPINDLE
    arrival=ease(b,51.984,53.457)
    swing=gauss(b,52.821,.393)
    x=origin[0]-6.534*(1.-arrival)
    y=origin[1]-.421*swing
    z=MIDDLE-.041*(1.-arrival)
    front=ease(b,53.424,54.771)
    angle=pi*front
    age=max(.0,b-54.771)
    angle-=.103*math.exp(-age*7.23)*abs(sin(age*14.52))
    flex=-.537*sin(pi*front)
    near=pi*ease(b,52.685,53.703)
    far=pi*ease(b,52.827,53.867)
    return dict(folder=(x,y,z,angle),board=(WIDTH,BINDING,flex,arrival),wings=(near,far))
def sheet(g,nx=127,ny=19):
    u,v=np.meshgrid(np.linspace(0.,1.,nx),np.linspace(0.,1.,ny))
    data=np.stack((u,v),axis=-1).astype('f')
    first=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()
    ids=first[:,None]+np.array([0,1,nx,nx,1,nx+1])
    return g.buffer(data),g.buffer(ids.astype('i'))
class Jacket(Press):
    def __init__(self,studio):
        super().__init__(studio)
        g=self.g
        prefix=studio.common+source('hooks.glsl')+'\n'
        shared=prefix+source('stock.glsl')+'\n'
        paper=g.program(vertex_shader=prefix.replace('#version 430','#version 430\n#define VERTEX')+source('wrap.vert'),
             fragment_shader=shared+source('foldlight.glsl')+'\n'+source('wrap.frag'))
        self.panel,self.joints=sheet(g)
        self.paper=paper,g.vertex_array(paper,[(self.panel,'2f','uv')],self.joints)
        mask=face_mask('COLD','Anton',.84,.72)
        h,w=mask.shape
        self.cold=g.texture((w,h),1,mask)
        self.cold.repeat_x=False; self.cold.repeat_y=False
        self.cold.build_mipmaps()
        setup(paper,clouds=0,fields=1,guides=2,art=3,ice=8)
    def info(self,jitter,plate):
        q=super().info(jitter,plate)
        if plate.shot.b>=51.981:q.update(wrap(plate.shot.b))
        else:q.update(folder=(-8.,-2.,.09,0.),board=(WIDTH,BINDING,.0,.0),wings=(.0,.0))
        return q
    def draw_stock(self,info):
        g=self.g
        self.cold.use(8)
        g.enable(gl.DEPTH_TEST)
        p,vao=self.paper
        setup(p,**info)
        vao.render(instances=10)
        g.disable(gl.DEPTH_TEST)
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=packing):
        if b<SWITCH:
            return Artist.sample(self,b,jitter,weight,headline)
        plate=plan(b)
        info=self.info(jitter,plate)
        self.stage(info,plate)
        if b>=52.19:self.draw_stock(info)
        self.draw_vinyl(info,plate)
        self.draw_type(info,plate)
        self.accumulate(weight)

if __name__=='__main__':
    a=args([52.17,52.4,52.69,52.95,53.13,53.35,53.52,53.67,53.82,53.96,54.05,54.12,54.2,54.29,54.39,54.46,54.56,54.68,54.84,55.02,55.29,55.55,55.74,55.976],'jacket')
    reviews(Jacket(Studio(a.w)),a.b,a.n,a.tag,packing)

