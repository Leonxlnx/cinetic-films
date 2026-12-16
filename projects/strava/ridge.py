"""Study a summit title as a physical object among the ridges.
The font shape comes from exactly the same run as the screen-space alternative.
Units in the cached mesh are nominal design pixels selected for a 1920px gate.
"""
from sequence import planar, BEAT, ROOT, budget, g, np, cv
from alps import gl, bind, Alps
from math import ceil, radians, cos, sin
from pathlib import Path
from dataclasses import dataclass
import sys
def extrude(text='STELVIO',spacing=-.019,width=1500.,font='Race'):
    sys.path.insert(0,str(ROOT/'vendor'))
    import shapely as geo
    if text=='STELVIO':
        path=g.sk.Path()
        w=0.
        for i,ch in enumerate(text):
            sub,advance,u=g.shape(ch,font,spacing)
            if i:w+=spacing
            if ch=='V':w-=.052
            path.addPath(sub,w*u,0.)
            w+=advance
    else:path,w,u=g.shape(text,font,spacing)
    scale=width/(w*u)
    m=g.sk.PathMeasure(path,True,12.)
    elements=[]
    while True:
        L=m.getLength()
        n=max(3,ceil(L*scale/.74))
        p=np.array([list(m.getPosTan(L*k/n)[0]) for k in range(n)],'f8')
        p-=np.array([.5*w*u,-.349*u])
        p*=np.array([scale,-scale])
        contour=geo.Polygon(p).simplify(.072)
        if not contour.is_valid:contour=contour.buffer(0)
        elements.append(contour)
        if not m.nextContour():break
    glyphs=geo.symmetric_difference_all(elements)
    glyphs=geo.orient_polygons(glyphs)
    tris=geo.get_coordinates(geo.constrained_delaunay_triangles(glyphs)).reshape((-1,4,2))[:,:3].reshape((-1,2))
    t=np.zeros((len(tris),6),'f')
    t[:,:2]=tris;t[:,5]=1.
    pieces=[t]
    for letter in geo.get_parts(glyphs):
        for ring in [letter.exterior,*letter.interiors]:
            p=np.array(ring.coords)
            d=np.diff(p,axis=0)
            n=d[:,::-1]*[1.,-1.]
            n/=np.maximum(.00001,np.linalg.norm(n,axis=1,keepdims=True))
            z=np.zeros((len(n),6,6),'f')
            for k,idx in enumerate((0,1,1,1,0,0)):z[:,k,:2]=p[idx:idx+len(n)]
            z[:,:,2]=[0.,0.,-1.,-1.,-1.,0.]
            z[:,:,3:5]=n[:,None]
            pieces.append(z.reshape((-1,6)))
    return np.concatenate(pieces,axis=0)
@dataclass
class Proposal:
    depth:float=2030.
    thick:float=90.
    rise:float=451.
    yaw:float=6.
    pitch:float=-8.
    edge:float=0.
    haze:float=1.
    width:float=1440.
    reference:float=5.6
    ride:float=.15
    spacing:float=-.019
TESTS=[
    Proposal(), Proposal(depth=2640.,rise=434.,thick=59.,yaw=1.,pitch=3.,edge=.18,ride=.15),
    Proposal(depth=1790.,rise=474.,thick=34.,yaw=-2.,pitch=7.,edge=.55,width=1478.,ride=.5)
]
RIDGE=Proposal(depth=2640.,rise=448.,thick=59.,yaw=1.,pitch=3.,edge=.18,ride=.15,width=1464.)
class Ridge:
    def __init__(self,a):
        self.a=a
        src=(ROOT/'alps.glsl').read_text('utf8')+'\n'+(ROOT/'ridge.glsl').read_text('utf8')
        self.p=a.ctx.program(vertex_shader='#version 430\n#define RIDGE_VERTEX\n'+src,
                    fragment_shader='#version 430\n#define RIDGE_FRAGMENT\n'+src)
        bind(self.p,a.uniforms)
        self.objects={}
    def object(self,spacing):
        if spacing in self.objects:return self.objects[spacing]
        fn=ROOT/'cache'/f'index-kerning-{int(spacing*1000)}.npy'
        if not fn.exists():
            vertices=extrude(spacing=spacing)
            np.save(fn,vertices)
        v=np.load(fn)
        vao=self.a.ctx.vertex_array(self.p,[(self.a.ctx.buffer(v.tobytes()),'3f 3f','loc','nr')])
        self.objects[spacing]=vao
        return vao
    def draw(self,cam,b,proposal):
        a=self.a;ctx=a.ctx
        t=b*BEAT
        a.typeDepth=0.
        a.draw(cam,t,post=False)
        surface=a.ms or a.raw
        surface.use()
        ctx.enable(gl.DEPTH_TEST)
        opt=proposal
        ref=planar(opt.reference)
        R,U,F=ref.basis()
        right,up,forward=cam.basis()
        f=opt.depth/(540.*ref.uniforms()['lens'])
        p=g.step(b,4.,8.)
        enter=g.arrival(b,4.,5.46,3.8)
        out=g.ramp(b,7.53,8.)
        y=opt.rise+532.*(1.-enter)-24.*(p-.4)-425.*out
        x=962.-16.*(p-.4)
        origin0=np.asarray(ref.eye)+F*opt.depth+(R*(x-960.)+U*(540.-y))*f
        origin1=np.asarray(cam.eye)+forward*opt.depth+(right*(x-960.)+up*(540.-y))*opt.depth/(540.*cam.uniforms()['lens'])
        origin=origin0+(origin1-origin0)*opt.ride
        yaw=radians(opt.yaw);pitch=radians(opt.pitch)
        T=cos(yaw)*R+sin(yaw)*F
        N=sin(yaw)*R-cos(yaw)*F
        A=cos(pitch)*U+sin(pitch)*N
        B=cos(pitch)*N-sin(pitch)*U
        ratio=1.+opt.ride*(cam.uniforms()['lens']/ref.uniforms()['lens']-1.)
        s=f*opt.width/1500./ratio
        bind(self.p,cam.uniforms())
        bind(self.p,dict(xAxis=tuple(T*s),yAxis=tuple(A*s),zAxis=tuple(B*s*opt.thick),
                         origin=tuple(origin),rimBlend=opt.edge,haze=opt.haze))
        self.object(opt.spacing).render(gl.TRIANGLES)
        ctx.disable(gl.DEPTH_TEST)
        if a.ms:ctx.copy_framebuffer(a.raw,a.ms)
        a.output.use()
        a.quads['fin'].render(gl.TRIANGLES,vertices=3)
        return a.output
def prove(target,width=512,beats=(4.12,4.55,5.75,7.44),tests=TESTS):
    a=Alps(width,n=488,samples=4)
    r=Ridge(a)
    rows=[]
    for b in beats:
        row=[]
        cam=planar(b)
        cam.grid_anchor=(606.,0.,1800.)
        for t in tests:
            budget(ROOT)
            fbo=r.draw(cam,b,t)
            rgb=np.frombuffer(fbo.read(components=3,alignment=1),'uint8').reshape((a.h,a.w,3))[::-1].copy()
            row.append(cv.cvtColor(rgb,cv.COLOR_RGB2BGR))
            if a.ctx.error!='GL_NO_ERROR':raise RuntimeError('GL title')
        rows.append(np.hstack(row))
        print('beat',b,flush=True)
    cv.imwrite(str(ROOT/'review'/f'{target}.jpg'),np.vstack(rows),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    prove('ridge-a',416)
