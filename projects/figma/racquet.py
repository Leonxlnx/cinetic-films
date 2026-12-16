"""Cursor racquet geometry. Tensioned weave, beveled graphite and leather overgrip."""
from common import *
import moderngl as gl
from dataclasses import dataclass

UNIT=14.3
ORIGIN=np.array((14.,28.))
FRAME=np.array([(0.,0.),(42.,36.),(25.,41.),(13.,46.),(1.,57.)])
OPENING=np.array([(3.25,6.52),(35.28,34.93),(21.72,38.44),(11.45,42.85),(4.1,49.12)])
POINTER=np.array([(0.,0.),(42.,36.),(25.,41.),(32.,59.),(22.,65.),(13.,46.),(1.,57.)])
def local(pts):return (np.asarray(pts)-ORIGIN)*UNIT
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),.000001)
def rounded(points,radii,n=9):
    points=np.asarray(points)
    start=points+unit(np.roll(points,1,axis=0)-points)*np.array(radii)[:,None]
    end=points+unit(np.roll(points,-1,axis=0)-points)*np.array(radii)[:,None]
    t=np.linspace(0.,1.,n)[None,:,None]
    return (start[:,None,:]*(1.-t)**2+points[:,None,:]*2.*t*(1.-t)+end[:,None,:]*t**2).reshape(-1,2)

def edge_intersections(poly,fixed,axis):
    a=poly
    b=np.roll(a,-1,axis=0)
    k=1-axis
    hit=(a[:,k]<=fixed)!=(b[:,k]<=fixed)
    u,v=a[hit],b[hit]
    f=(fixed-u[:,k])/(v[:,k]-u[:,k])
    return np.sort(u[:,axis]+(v[:,axis]-u[:,axis])*f)
def xyz(points,z):
    return np.column_stack((points,np.full(len(points),z)))

class Builder:
    def __init__(self):
        self.vertices=[];self.faces=[];self.count=0
    def grid(self,p,n,mat,uv=None,closed=True):
        rows,cols=p.shape[:2]
        if uv is None:uv=np.zeros((rows,cols,2))
        tags=np.full((rows,cols,1),mat)
        out=np.concatenate((p,n,tags,uv),axis=-1).reshape(-1,9)
        self.vertices.append(out)
        i,j=np.indices((rows-1,cols if closed else cols-1))
        a=i*cols+j+self.count;b=i*cols+(j+1)%cols+self.count
        ids=np.stack((a,b,a+cols,b,b+cols,a+cols),axis=-1)
        self.faces.append(ids.ravel())
        self.count+=len(out)
    def ring(self,a,b):
        # The white border is an inlaid strip on both sides of the dark extrusion.
        profile=[(.0,-34.,1),(.0,-6.,2),(.026,-1.,2),(.092,3.8,2),(.157,5.6,2),
                 (.19,7.8,1),(.28,11.,1),(.37,12.,1),(.63,12.,1),(.76,10.4,1),
                 (.81,9.3,1),(.82,9.,3),(.852,8.5,3),(.86,8.2,1),(.95,1.,1),
                 (1.,-5.,1),(1.,-25.,1),(.947,-31.,1),(.784,-35.,1),(.11,-35.,1),(.0,-34.,1)]
        p=np.array([xyz(a+(b-a)*t,z) for t,z,_ in profile])
        tangent=unit(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1))
        normals=unit(np.cross(tangent,np.gradient(p,axis=0)))
        along=np.cumsum(np.linalg.norm(np.diff(a,axis=0,prepend=a[-1:]),axis=1))
        for j,(aa,bb) in enumerate(zip(profile,profile[1:])):
            uv=np.stack([np.column_stack((along,np.full(len(a),v[0]*110.))) for v in (aa,bb)])
            self.grid(p[j:j+2],normals[j:j+2],aa[2],uv)
    def grip(self):
        a,b=local([(18.6,41.55),(27.,62.2)])
        span=np.linalg.norm(b-a)
        axis=(b-a)/span
        side=np.array((axis[1],-axis[0]))
        # Duplicate the UV seam so the closing quad never interpolates through
        # a whole turn of the grip. The ring below has no wrapped UVs.
        phase=np.linspace(0.,2*pi,49)[None,:]
        aa=np.cos(phase);bb=np.sin(phase)
        sidewall=np.sign(aa)*abs(aa)**.53
        arc=np.sign(bb)*abs(bb)**.65
        along=np.linspace(-4.,span+8.,101)[:,None]
        thick=1.03-.09*np.clip(along/span,0,1)+.09*np.exp(-((along-span+14)/15)**2)
        wrap=np.mod(along/37.+phase/(2*pi),1.)
        wrinkled=1.-.029*np.exp(-((wrap-.14)/.112)**2)
        width=(80.5*thick*sidewall)*wrinkled
        xy=a+axis*along[:,:,None]+side*width[:,:,None]
        z=24.*arc*wrinkled-14.
        shaft=np.concatenate((xy,z[:,:,None]),axis=-1)
        dn=np.gradient(shaft,axis=0)
        dt=np.gradient(shaft,axis=1)
        dt[:,0]=dt[:,-1]=.5*(shaft[:,1]-shaft[:,-2])
        normals=unit(np.cross(dn,dt))
        uv=np.stack((np.broadcast_to(phase,width.shape),np.broadcast_to(along,width.shape)),axis=-1)
        self.grid(shaft,normals,4,uv,closed=False)
        # Butt cap follows the handle's faceted cross section.
        cap=shaft[-1,:-1].copy()
        center=cap.mean(0)
        outward=np.r_[axis,0]
        rows=np.array([center+(cap-center)*m+outward*d for m,d in [(1.,-6.),(1.05,0.),(.99,6.),(.89,9.),(.18,9.),(.001,9.)]])
        norm=unit(np.cross(np.gradient(rows,axis=0),np.roll(rows,-1,axis=1)-np.roll(rows,1,axis=1)))
        self.grid(rows,norm,1)
    def lattice(self,outline):
        spacing=23.
        edges=np.roll(outline,-1,axis=0)-outline
        den=np.maximum(.00001,(edges*edges).sum(-1))
        for axis in (0,1):
            for m in range(-19,18):
                c=m*spacing
                bounds=edge_intersections(outline,c,axis)
                for lo,hi in zip(bounds[::2],bounds[1::2]):
                    if hi-lo<4:continue
                    p=np.linspace(lo-3,hi+3,max(3,round((hi-lo+6)/4.3)))
                    q=np.full_like(p,c)
                    x,y=(p,q) if axis==0 else (q,p)
                    z=-11.2+2.32*(-1.)**(m+axis)*np.cos(pi*p/spacing)
                    center=np.stack((x,y,z),axis=-1)
                    tangent=unit(np.gradient(center,axis=0))
                    side=np.zeros_like(tangent);side[:,1-axis]=1.
                    cross=unit(np.cross(side,tangent))
                    a=np.linspace(0.,2*pi,7,endpoint=False)[None,:,None]
                    n=side[:,None,:]*np.cos(a)+cross[:,None,:]*np.sin(a)
                    # Preserve the shared over-under weave and pin every string
                    # where it actually meets the rounded inner rim.
                    offset=center[:,None,:2]-outline
                    nearest=np.clip((offset*edges).sum(-1)/den,0.,1.)
                    distance=np.linalg.norm(offset-edges*nearest[:,:,None],axis=-1).min(-1)
                    u=np.clip(distance/65.,0.,1.)
                    uv=np.zeros((*n.shape[:2],2))
                    uv[:,:,0]=(u*u*(3.-2.*u))[:,None]
                    self.grid(center[:,None,:]+2.03*n,n,5+axis,uv)
    def build(self):
        outer=rounded(local(FRAME),[39.,36.,17.,17.,32.])
        inner=rounded(local(OPENING),[29.,27.,20.,20.,24.])
        self.ring(outer,inner)
        self.grip()
        self.lattice(inner)
        return np.vstack(self.vertices).astype('f'),np.concatenate(self.faces).astype('i')

@dataclass
class Pose:
    x:float
    y:float
    scale:float
    ax:float
    ay:float
    az:float
    pressure:float
    ball:tuple
    lens:float=2250.
    def rotation(self):return mat(self.ax,self.ay,self.az)
    def project(self,p):
        v=np.asarray(p)*self.scale@self.rotation().T
        return np.asarray((self.x,self.y))+v[:,:2]*(self.lens/(self.lens-v[:,2]))[:,None]
    def tip(self):
        return self.project(xyz(local([(0,0)]),0.))[0]
    def shade(self,c):
        if self.scale<=.02:return
        points=rounded(local(POINTER),[39.,36.,16.,12.,16.,11.,32.])
        p=xyz(points,-49.)
        under=self.project(p)
        projected=self.project(xyz(rounded(local(OPENING),[29.,27.,20.,20.,24.]),-49.))
        def loop(pts):
            q=sk.Path().moveTo(*pts[0])
            for point in pts[1:]:q.lineTo(*point)
            return q.close()
        q=loop(under);q.addPath(loop(projected))
        q.setFillType(sk.PathFillType.kEvenOdd)
        xf(c,42*self.scale,61*self.scale)
        c.drawPath(q,paint(0x102046,.145,0.,26*self.scale));c.restore()
        xf(c,14*self.scale,25*self.scale)
        c.drawPath(q,paint(0x0C2037,.095,0.,18*self.scale));c.restore()
    def uniforms(self):
        return dict(anchor=(self.x,self.y,self.scale,self.lens),turn=tuple(self.rotation().T.ravel()),
                    strain=self.pressure,orb=self.ball)

class Rig:
    def __init__(self,ctx,w,h,q):
        self.gl=ctx
        v,i=Builder().build()
        self.program=ctx.program(vertex_shader=(HERE/'racquet.vert').read_text(encoding='utf-8'),fragment_shader=(HERE/'racquet.frag').read_text(encoding='utf-8'))
        self.vbo=ctx.buffer(v)
        self.ibo=ctx.buffer(i)
        self.mesh=ctx.vertex_array(self.program,[(self.vbo,'3f 3f 1f 2f','vertex','normal','material','texcoord')],index_buffer=self.ibo)
        samples=min(ctx.info['GL_MAX_SAMPLES'],8 if q>=2 else 4 if q else 2)
        self.color=ctx.renderbuffer((w,h),4,samples=samples)
        self.depth=ctx.depth_renderbuffer((w,h),samples=samples)
        self.buffer=ctx.framebuffer([self.color],self.depth)
    def draw(self,pose,dest):
        for k,v in pose.uniforms().items():self.program[k].value=v
        self.gl.enable(gl.DEPTH_TEST)
        self.mesh.render()
        self.gl.disable(gl.DEPTH_TEST)
        self.gl.copy_framebuffer(dest,self.buffer)
        dest.use()
