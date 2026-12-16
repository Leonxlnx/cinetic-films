"""One continuous shot of the Apple Listening Modes selector in Control Center.
The color plate is Apple's published PNG. The touch, moving lens and edge lighting
are staged in real time. Panel units are reference pixels at 640 by 1320.
"""
from core import *
import ink
import skia as sk

def music(ctx):
    svg=sk.SVGDOM.MakeFromStream(sk.MemoryStream(resource('music.svg').read_bytes()))
    surface=sk.Surface(512,512)
    c=surface.getCanvas()
    c.clear(0);c.scale(16.,16.)
    svg.render(c)
    mask=surface.makeImageSnapshot().toarray()[:,:,3]
    return texture(ctx,Image.fromarray(np.ascontiguousarray(mask)))

def selector_labels(ctx):
    # Match the baselines and measured optical widths in Apple's 640 px reference.
    # Camera moves can exceed the reference raster resolution by a factor of six.
    surface=sk.Surface(3200,1000)
    c=surface.getCanvas()
    c.clear(0);c.scale(5,5);c.translate(0,-980.)
    for label,x,y,w,font,z in [('Stereo',320,1005,49,'Book',16.4),('Transparency',154,1135,117,'Text',18.35),
                                ('Adaptive',320,1135,75,'Text',18.35),('Noise',486.5,1135,47,'Text',18.35),
                                ('Cancellation',486.5,1158,105,'Text',18.35)]:
        c.save();c.translate(x,y)
        c.scale(w/ink.width(label,z,font),1.)
        ink.txt(c,label,0,0,z,ink.W,font,base=0.)
        ink.txt(c,label,0,0,z,ink.W,font,base=0.,stroke=.26)
        c.restore()
    alpha=surface.makeImageSnapshot().toarray()[:,:,3]
    return texture(ctx,Image.fromarray(np.ascontiguousarray(alpha)))

def bezel():
    vertices=[]
    def ring(x,y,r,z,slope):
        pts=[]
        for i in range(4):
            for j in range(31):
                theta=pi*.5*(i+j/30)
                a=cos(theta);b=sin(theta)
                px=(320-x-r)*(1 if i in (0,3) else -1)+r*a
                py=(660-y-r)*(1 if i<2 else -1)+r*b
                pts.append((.0125*px,.0125*py,z,a*sin(radians(slope)),b*sin(radians(slope)),cos(radians(slope)),px+320,660-py))
        return pts
    rows=[
        (27.,22.,97.,0.,0.,0.),
        (16.,11.,108.,-.002,4.,1.),
        (12.,7.,112.,-.012,19.,1.),
        (11.,6.,113.,-.016,21.,2.),
        (10.,5.,114.,-.018,25.,3.),
        (7.5,2.5,116.5,-.047,39.,3.),
        (6.,1.,118.,-.079,57.,3.),
        (5.2,.2,119.,-.11,78.,4.),
        (5.,0.,119.5,-.131,90.,4.),
        (5.,0.,119.5,-.75,90.,4.),
        (6.,1.,118.,-.79,120.,4.),
        (10.,5.,114.,-.83,149.,3.),
        (16.,11.,108.,-.84,180.,1.)]
    prev=None
    for x,y,r,z,slope,mat in rows:
        layer=ring(x,y,r,z,slope)
        if not prev:
            prev=[(0,0,0,0,0,1,320,660)]*len(layer)
        for k in range(len(prev)):
            l=(k+1)%len(layer)
            for v in (prev[k],layer[k],layer[l],prev[k],layer[l],prev[l]):vertices.append((*v,float(mat)))
        prev=layer
    return np.array(vertices,'f4')

class Phone:
    def __init__(self,lens):
        self.optics=1
        self.ctx=ctx=lens.ctx
        self.p=p=ctx.program(vertex_shader=shader('phone.vert'),fragment_shader=shader('phone.frag'))
        self.vao=ctx.vertex_array(p,[(ctx.buffer(bezel()),'3f 3f 2f 1f','vert','norm','tex','mt')])
        self.official=texture(ctx,Image.open(resource('ios-panel.png')).convert('RGBA').convert('RGB'))
        self.type=selector_labels(ctx)
        self.note=music(ctx)
    def draw(self,t,contact,loc=(0,0,0),aim=(320,1067),tilt=(0,0,0),height=4.2,distance=14,light=1.):
        ctx=self.ctx
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func='<='
        age=t-contact
        self.official.use(0)
        self.type.use(1)
        self.note.use(2)
        transform=T(*loc)@R(*tilt)@T((320-aim[0])*.0125,(aim[1]-660)*.0125,0.)
        bind(self.p,P=project(height,distance),MV=T(0,0,-distance)@transform,plate=0,labels=1,music=2,now=t,age=age,light=light,
            push=s(age,-.114,-.013)*(1.-s(age,.038,.203)),slide=s(age,-.012,.334),optics=int(self.optics))
        self.vao.render()
