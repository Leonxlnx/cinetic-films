"""Intersect the strata of a book with an eroded surface.

Every triangle is sliced horizontally into shelves and risers. The front
and underside share their vertices in world space so the lighting also
reads correctly from a low camera.
"""
from quarry import *
import gc

def elevation(n=1536,face='Italic',seed=2591):
    # The summit is the solid inked word. Below it, contours follow a second,
    # damaged impression, with a bias in the direction of the river.
    h=n*9//16
    img,c=sheet(n)
    c.clear(color(0))
    fit(c,'before',177,248,1566,583,W,face,-.008)
    stroke=pixels(img)[:,:,0]
    outline=(stroke>=128).astype('uint8')
    dist=cv.distanceTransform(outline,cv.DIST_L2,5)-cv.distanceTransform(1-outline,cv.DIST_L2,5)
    dist+=.73*(stroke.astype('f')/255.-.5)
    dist=cv.GaussianBlur(dist,(3,3),.64)*2./n
    x,z=np.meshgrid(np.linspace(-1.,1.,n,dtype='f'),np.linspace(.5625,-.5625,h,dtype='f'))
    rng=np.random.default_rng(seed)
    def noise(u,v):return cv.resize(rng.standard_normal((v,u),dtype='f'),(n,h),interpolation=cv.INTER_CUBIC)
    drift=.037*noise(7,7)+.024*noise(15,14)+.0067*noise(31,35)+.002*noise(83,68)
    basin=(.092*np.sin(4.671*x+.267*z)+.039*np.sin(8.13*x-.613*z)+.024*np.cos(x*16.63+6.11*z)
          +.019*np.sin(31.*z+19.2*x))
    dz=.36*basin+.019*noise(9,12)+.005*noise(26,36)
    advance=np.clip(-dist*6.8,0.,1.)
    a=x+drift*advance
    b=z+dz*advance
    older=cv.remap(dist,(a+1.)*float((n-1)/2.),(.5625-b)*float((h-1)/1.125),interpolation=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    wear=advance*(.53*drift+.017*noise(9,26)+.005*noise(34,28)+.00183*noise(74,76))
    slope=np.minimum(dist*.42+older*.58+wear+.00185,-.00001)
    terrain=np.exp(slope*7.116)
    terrain+=.036*np.sin(8.43*x+5.33*z+drift*3.1)*(1.-terrain)
    terrain+=.024*np.sin(21.3*x-10.9*z+dz*7.8)*(1.-terrain)
    terrain=np.clip(terrain,.002,1.)
    plateau=remap(-.0029,.00087,dist)
    terrain=terrain*(.944-.015*advance)+.056*plateau
    return np.ascontiguousarray(terrain,dtype='f')
def layers(field,w,count):
    h=w*9//16
    # Reuse the flow solver's coordinate convention so the water and
    # paper share the same crest, even where the type is only a hairline.
    size=np.array((field.shape[1]*.5,-field.shape[0]/1.125),'f')
    bias=(np.array(field.shape[::-1],'f')-1.)*.5
    def heights(xy):
        if not len(xy):return np.empty((0,),'f')
        a=xy*size+bias
        v=cv.remap(field,a,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        return v*(count+.61)
    coords=np.array(np.meshgrid(np.linspace(-1.,1.,w+1),np.linspace(.5625,-.5625,h+1)),'f').transpose(1,2,0)
    rise=heights(coords)
    pts=np.dstack((coords,rise)).reshape((-1,3))
    data=pts[tris(h+1,w+1).reshape((-1,3))]
    ids=np.argsort(data[:,:,2],axis=1)
    data=data[np.arange(len(ids))[:,None],ids]
    roof=np.floor(data[:,0,2])==np.floor(data[:,2,2])
    def plain(tri):
        xyz=tri.copy()
        xyz[:,:,2]=np.floor(xyz[:,:,2])
        return np.pad(xyz,((0,0),(0,0),(0,1)),mode='constant',constant_values=0.).reshape((-1,4))
    flat=plain(data[roof])
    p,m,q=data[~roof].transpose((1,0,2))
    def cut(a,b,z):
        slope=(z-a[:,2])/(b[:,2]-a[:,2]+1.e-11)
        delta=b[:,:2]-a[:,:2]
        if count>=24:
            # At the last two shoulders the relief quickly becomes flat.
            # Interpolating a height across the cell would quantize the
            # outline. Intersect the actual high-resolution profile instead.
            active=(z>count-2.73)&(slope>.00001)&(slope<.99999)
            n=int(active.sum())
            if n:
                start=a[active,:2]
                span=delta[active]
                aim=z[active]
                lo=np.zeros(n,'f');hi=np.ones(n,'f')
                def probe(f):
                    points=start+span*f[:,None]
                    pad=(-n)%256
                    return heights(np.pad(points,((0,pad),(0,0))).reshape((-1,256,2))).reshape(-1)[:n]
                for i in range(6):
                    k=.5*(lo+hi)
                    below=probe(k)<aim
                    lo=np.where(below,k,lo)
                    hi=np.where(below,hi,k)
                slope[active]=.5*(lo+hi)
        return a[:,:2]+delta*slope[:,None]
    def runs(a,b,low,high):
        left=low.astype(np.int32)
        length=np.maximum(0,(high-low+1).astype(np.int32))
        rows=np.repeat(np.arange(len(left)),length)
        indices=np.repeat(left-np.cumsum(length)+length,length)+np.arange(len(rows))
        return rows,indices.astype('f')
    def panels(A,B,C,D,u,v,side=False):
        wall=1. if side else 0.
        q=np.empty((len(A),6,4),'f')
        for k,r,i in [(0,A,u),(1,B,u),(2,D,v),(3,A,u),(4,D,v),(5,C,v)]:
            q[:,k,:2]=r
            q[:,k,2]=i
            q[:,k,3]=wall
        return q.reshape((-1,4))
    def bands(a,b):
        low=np.floor(a[:,2]);high=np.ceil(b[:,2])-1.
        rows,level=runs(a,b,low,high)
        c,d=a[rows],b[rows]
        s,n=p[rows],q[rows]
        x=np.maximum(c[:,2],level);y=np.minimum(d[:,2],level+1.)
        keep=(y-x)>1.e-7
        c=c[keep];d=d[keep];s=s[keep];n=n[keep];x=x[keep];y=y[keep];level=level[keep]
        return panels(cut(s,n,x),cut(c,d,x),cut(s,n,y),cut(c,d,y),level,level)
    def walls():
        rows,level=runs(p,q,np.floor(p[:,2])+1.,np.floor(q[:,2]))
        a,b,c=p[rows],m[rows],q[rows]
        above=(level>b[:,2])[:,None]
        first=cut(a,c,level)
        second=cut(np.where(above,b,a),np.where(above,c,b),level)
        return panels(first,second,first,second,level-1.,level,True)
    lo=bands(p,m);hi=bands(m,q);skirt=walls()
    mesh=np.concatenate((flat,lo,hi,skirt))
    if not np.isfinite(mesh).all():raise ValueError('Bad contour')
    return mesh
class Mesa:
    def __init__(self,ctx,q,style='Italic'):
        self.ctx=ctx
        self.q=q
        self.layers=count=[18,24,29][q]
        relief=elevation([1152,1536,2112][q],style)
        self.terrain=relief
        mesh=layers(relief,[268,378,498][q],count)
        self.count=len(mesh)//3
        self.data=ctx.buffer(mesh)
        del mesh
        self.p=p=program(ctx,'mesa.vert','mesa.frag')
        self.shadow=d=program(ctx,'mesa.vert','shadow.frag')
        self.scene=ctx.vertex_array(p,[(self.data,'3f 1f','vertex','wall')])
        self.cast=ctx.vertex_array(d,[(self.data,'3f 4x','vertex')])
        sun=(-.638,.938,.413)
        self.size=sz=[768,1136,1576][q]
        self.depth=ctx.depth_texture((sz,sz))
        self.depth.compare_func=''
        self.depth.repeat_x=self.depth.repeat_y=False
        self.depth.filter=(gl.NEAREST,gl.NEAREST)
        self.light=ctx.framebuffer(depth_attachment=self.depth)
        tex=np.ascontiguousarray(relief*255.,dtype=np.uint8)
        self.field=ctx.texture(tex.shape[::-1],1,tex)
        self.field.repeat_x=self.field.repeat_y=False
        self.field.build_mipmaps()
        extras=dict(stone=6,pulp=9,depthMap=14,profile=15,samplesize=1./sz,elements=float(count),height=.212,lamp=sun)
        send(p,dict(**extras,passId=0));send(d,dict(**extras,passId=1))
        print('Mesa',self.count,'triangles',round(self.data.size/2**20,2),'MiB',flush=True)
    def draw(self,fb,t,camera):
        self.ctx.enable_only(gl.DEPTH_TEST)
        travel=ramp(t,28.632,30.85)
        args=dict(**camera,clock=t,lamp=(-.63+.425*travel,.983,.73-.61*travel))
        send(self.shadow,args);send(self.p,args)
        self.light.use();self.light.clear(depth=1.)
        self.cast.render()
        fb.use()
        self.depth.use(14);self.field.use(15)
        self.scene.render()
