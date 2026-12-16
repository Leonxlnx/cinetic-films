"""A narrow meniscus along the moving crop of the question photograph.

The rim samples the same optical table as the parent bubble. Its tangent
comes from the actual mask. Every vertex therefore shares the perimeter
of the shrinking photograph, even when the corners take their final radii.
"""
from machine import *
from paper import *
from lens import spectral_lut
ROWS=(
  (-1.20,.04,.0),(-.98,.11,.44),(-.76,.18,.71),(-.55,.28,.84),
  (-.35,.46,.91),(-.24,.57,.97),(-.13,.77,.94),(-.081,.94,.98),
  (-.037,.61,1.),(.016,.09,1.),(.077,-.37,.91),(.11,-.86,.78),(.17,-.96,.0))
@lru_cache(maxsize=3)
def triangles(count):
    cols=len(ROWS)
    data=[]
    for j in range(count):
        for k in range(cols-1):
            a=cols*j+k
            b=cols*((j+1)%count)+k
            data.extend([a,b,a+1,b,b+1,a+1])
    return data

def stripe(c,pts,f,size=1.):
    strength=watch(f,130.,139.,150.,164.)
    if strength<.005:return
    q=norm(f,130.,164.)
    radius=(19.9-10.1*q)*size
    n=len(pts)
    p=np.asarray(pts)
    pp=(np.roll(p,1,axis=0)+4.*p+np.roll(p,-1,axis=0))/6.
    h=np.roll(pp,-1,axis=0)-np.roll(pp,1,axis=0)
    d=np.stack([h[:,1],-h[:,0]],1)
    d/=np.maximum(1.e-7,np.linalg.norm(d,axis=1)[:,None])
    theta=np.arange(n)*2*pi/n
    wave=1.+.21*np.sin(3.*theta+.31+q*4.)+.19*np.sin(7.*theta-.77-q*3.)
    wave+=.12*np.cos(11.*theta-5.*q)+.067*np.sin(17.*theta+.48)
    contact=np.array(ROWS)
    shape,b,coverage=contact.T
    where=pp[:,None,:]+d[:,None,:]*(wave[:,None,None]*radius*shape[None,:,None])
    # Thin film joins a small rolled meniscus. Its outer return is white.
    z=np.sqrt(np.maximum(.001,1.-b*b))
    rays=np.concatenate([d[:,None,:]*(2.*b*z)[None,:,None],
                         np.broadcast_to(2*z*z-1.,(n,len(b)))[...,None]],2)
    def key(x,y,z,p):
        axis=np.array([x,y,z])
        return np.maximum(.0,np.sum(rays*axis,axis=2)/np.linalg.norm(axis))**p
    silk=key(-.69,-.32,.42,3.8)*1.57+key(.84,.24,.14,5.4)
    slit=key(.89,.01,-.72,22.)*5.2+key(-.94,-.4,-.54,39.)*6.3
    warm=key(.11,.74,.36,5.2)*.82
    profile=np.sin((theta*5.+q*3.1))[:,None]+.75*np.cos(7.*theta[:,None]-.4-q*2.15)
    thickness=(102.+22.*profile+28.*np.sin(theta[:,None]*3.1-1.6)+126.*(shape[None,:]+.78))
    angle=np.clip(np.round(z*95.),0,95).astype('i')
    depth=np.clip(np.round(thickness),4,760).astype('i')
    rgb=spectral_lut()[angle[None,:],depth,:].astype('f')
    white=np.array([.78,.942,1.])
    gray=np.sum(rgb*np.array([.2126,.7152,.0722]),axis=2)
    rgb=rgb*.62+.38*gray[...,None]*white
    shoulder=(.38+.55*z)[None,:]
    energy=(silk+.91*slit+.38*warm+.29)*shoulder
    rgb=rgb*energy[...,None]
    rgb+=white*(.01+.078*slit+.027*silk)[...,None]
    rgb+=white*np.exp(-((shape+.083)/.054)**2)[None,:,None]*(.35+.24*wave[:,None,None])
    rgb=rgb*(2.51*rgb+.03)/(rgb*(2.43*rgb+.59)+.14)
    rgb=np.clip(1.055*np.maximum(0.,rgb)**(1/2.4)-.055,0.,1.)
    pix=np.asarray(rgb*255.+.5,dtype='uint32').reshape(-1,3)
    a=np.broadcast_to(np.minimum(1.,coverage*strength),depth.shape)
    alpha=np.asarray(255.*a+.5,dtype='uint32').ravel()
    argb=(alpha<<24)|(pix[:,0]<<16)|(pix[:,1]<<8)|pix[:,2]
    graph=sk.Vertices.MakeCopy(sk.Vertices.kTriangles_VertexMode,
       [sk.Point(float(x),float(y)) for x,y in where.reshape(-1,2)],None,argb.tolist(),triangles(n))
    c.drawVertices(graph,sk.Paint(Color=sk.ColorWHITE,AntiAlias=True))
def watch(f,a,b,c,d):
    return smooth(f,a,b)*smooth(f,d,c)
