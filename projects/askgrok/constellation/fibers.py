"""Traveling specular reflections on the 3D data connector.

Narrow bands share the ribbon's tangent frame at every sample. These do not float
independently in screen space, and none exist beyond the actual communication.
"""
from .rays import *

@lru_cache(maxsize=8)
def topology(n,steps):
    runs=np.arange(n,dtype='int32')[:,None]*(3*steps)
    tri=A(triangles(steps,3),dtype='int32')
    return (tri[None,:]+runs).ravel().tolist()

@lru_cache(maxsize=3)
def palette(n):
    rng=np.random.default_rng(1347+n)
    m=rng.random((10,n))
    hue=np.array([0xA6FAED,0x2698FF,0x8BFFD9,0xDBFFFF,0x38A4CD,0xB6F9FF,
                  0x4CF6D9,0x6CBDFF,0x7CE4F3,0x90AFFF],dtype='uint32')
    tint=hue[np.floor(m[0]*len(hue)).astype('int32')]
    return m,tint

@lru_cache(maxsize=1)
def axes_for_connector():
    from .transfer import connector
    return frame_axes(connector())

def reflections(carrier,pg):
    q=carrier.ray.q
    if q<=.007 or q>=1.38:return
    steps=8
    n=960
    m,colors=palette(n)
    # Fixed unwrapped longitudinal coordinates avoid a jump when tips enter.
    centers=.83*q+.74*m[1]-.54+.034*np.sin(m[2]*6.+q*3.)
    lengths=.0027+.018*m[3]**3
    live=(centers+lengths>0.)&(centers-lengths<min(1.,q))&(q-centers<.42)
    if not np.any(live):return
    colors=colors[live,None]
    m=m[:,live,None]
    centers=centers[live,None]
    lengths=lengths[live,None]
    n=len(centers)
    s=np.linspace(-1.,1.,steps)[None,:]
    along=centers+lengths*s
    behind=q-along
    path=carrier.ray.path
    data=along.ravel()
    spine=interpolate_path(path,data)
    _,b,c=axes_for_connector()
    b=interpolate_path(b,data)
    c=interpolate_path(c,data)
    section=.54+.62*band(behind,.065,.114)
    opening=catch(behind/.056)*catch((1.-along)/.135)*catch(along/.185)
    phi=m[4]*6.283+along*4.85+behind*6.46+.33*np.sin(5.5*along+11.*m[4])
    radius=section*opening*carrier.ray.width*(.62+6.46*m[5]**1.67)
    offset=b*(np.cos(phi)*radius).reshape(-1,1)+c*(np.sin(phi)*radius).reshape(-1,1)
    xyz=carrier.cam.pixels(spine+offset).reshape(n,steps,3)
    ok=(xyz[:,:,2]>NEAR+35.)&(xyz[:,:,0]>-90.)&(xyz[:,:,1]>-90.)&(xyz[:,:,0]<2010.)&(xyz[:,:,1]<1170.)
    alphas=(catch((.415-behind)/.22)*catch(behind/.049)*catch(along/.14)*
            catch((1.-along)/.13)*(.56+.44*band(behind,.132,.125))*carrier.ray.power)
    flash=(.67+.33*(.5+.5*np.cos(q*22.+m[6]*6.28))**5)
    alpha=alphas*flash*(.65+.74*m[7])*(1.-abs(s)**1.5)*ok
    active=np.flatnonzero(np.max(alpha,axis=1)>.023)
    if not len(active):return
    xy=xyz[active,:,:2]
    dz=xyz[active,:,2]
    size=(.33+1.12*m[8,active]**2)*F/np.maximum(dz,160.)
    thick=np.maximum(.92/pg.rate,size)
    alpha=alpha[active]*size/thick
    dr=np.gradient(xy,axis=1)
    slope=normal(dr.reshape(-1,2)).reshape(*dr.shape)
    cross=np.stack((-slope[:,:,1],slope[:,:,0]),axis=2)
    span=cross*thick[:,:,None]
    width=np.stack((xy-span,xy,xy+span),axis=2)
    tones=np.broadcast_to(colors[active,None],(len(active),steps,3)).copy()
    tones[:,:,1]|=(np.rint(np.clip(alpha,0.,1.)*255.).astype('uint32')<<24)
    verts=sk.Vertices.MakeCopy(sk.Vertices.VertexMode.kTriangles_VertexMode,
        [tuple(p) for p in width.reshape(-1,2).tolist()],None,tones.ravel().tolist(),
        topology(len(active),steps))
    pg.canvas.drawVertices(verts,sk.Paint(AntiAlias=True,Color=0xFFFFFFFF,BlendMode=sk.BlendMode.kScreen))
