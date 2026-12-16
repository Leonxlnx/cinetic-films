"""World-space camera and sheet poses for the active reply network."""
from .ink import *
from dataclasses import dataclass
from bisect import bisect_right

F=1450.
A=np.asarray
CENTER=A([960.,540.])
LENS=A([[F,0.,960.],[0.,F,540.],[0.,0.,1.]],dtype='float64')
NEAR=105.

class Spline:
    """Shape-preserving cubic interpolation for independent physical channels."""
    def __init__(self,*vectors):
        q=A(vectors,dtype='float64')
        self.time=tuple(q[:,0])
        self.pts=q[:,1:]
        self.v=np.zeros_like(self.pts)
        dt=np.diff(q[:,0])
        assert dt.min()>0.
        vel=np.diff(self.pts,axis=0)/dt[:,None]
        for k in range(1,len(q)-1):
            a=vel[k-1]
            b=vel[k]
            same=a*b>0.
            p=dt[k-1]+2.*dt[k]
            r=dt[k]+2.*dt[k-1]
            self.v[k,same]=(p+r)/(p/a[same]+r/b[same])
    def at(self,u):
        if u<=self.time[0]:return self.pts[0]
        if u>=self.time[-1]:return self.pts[-1]
        i=bisect_right(self.time,u)-1
        span=self.time[i+1]-self.time[i]
        t=(u-self.time[i])/span
        v=1.-t
        return (v*v*(1.+2.*t)*self.pts[i]+t*t*(1.+2.*v)*self.pts[i+1]+
                span*t*v*(v*self.v[i]-t*self.v[i+1]))

def axes(yaw=0.,pitch=0.,roll=0.):
    y,p,r=map(math.radians,(yaw,pitch,roll))
    sy,cy=math.sin(y),math.cos(y)
    sp,cp=math.sin(p),math.cos(p)
    sr,cr=math.sin(r),math.cos(r)
    u=cy,0.,-sy
    v=-sy*sp,cp,-cy*sp
    z=sy*cp,sp,cy*cp
    return A([[cr*a+sr*b,-sr*a+cr*b,c] for a,b,c in zip(u,v,z)])

# A pullback gives the reply enough space to emerge from the original Slack post.
# The path curves through different depths and passes two selected speakers.
TRAVEL=Spline(
 (675,   0.,   0.,   0.,  0.,   0.,  0., 1450.,  0.),
 (685,  18.,   8., -81.,  .5,   .1, -.4, 1532.,  2.),
 (702, 215., 113.,-680.,  5.5, 1.6,-4.2, 2225.,  8.),
 (713, 412., 216.,-569.,  8.5, 3.2,-6.8, 2620., 11.),
 (728, 695., 339., 402.,  5.2, 1.8,-5.7, 2170.,  9.),
 (741, 765., 315.,1290., -3.1,-1.3, -.9, 1760.,  8.),
 (754, 572., 197.,1990., -8.7,-3.6, 3.1, 1575., 12.),
 (769, 319.,  90.,2420., -8.1,-2.4, 4.4, 1570., 16.),
 (790,  72., -18.,2850., -5.3,-1.7, 1.5, 1560., 14.),
 (812,-175.,-141.,3280., -2.7, -.5,-2.4, 1460., 13.),
 (827,-246.,-192.,3650.,  1.1, 1.6,-4.5, 1510., 11.),
 (849,-219.,-140.,4110.,  3.1, 2.5,-1.5, 1720.,  9.),
 (873,-137., -52.,4400.,  3.4, 1.1, 1.5, 1830., 10.),
 (900, -76., -14.,4630.,  1.8,  .5,  .5, 1640.,  9.),
 (935, -25.,  -6.,4740.,   .6,  .2, .14, 1530.,  6.),
 (970,   0.,   0.,4820.,  0.,   0.,  0., 1450.,  .4),
 (982,-110.,  76.,4975., -6.,   4.,-2.4, 1295.,  5.),
 (995,-365., 520.,5550., -7.,  14.,-9.0,  817.,  9.),
 (1009,-520.,1080.,5920.,-12., 17.,-13.,  652., 11.),
 (1020,-475.,1590.,5810., -8.,  8.,-7.3, 1112.,  9.),
 (1033,-388.,2010.,5555.,-1.8,  2.,-2.6, 1395.,  4.),
 (1054,-330.,2180.,5500.,  0.,  0.,  0., 1450.,  0.),
 (1068,-330.,2180.,5500.,  0.,  0.,  0., 1450.,  0.),
)

@dataclass(frozen=True)
class Plane:
    origin:object
    basis:object
    @classmethod
    def fixed(cls,xyz,k=1.,angles=(0.,0.,0.)):
        return cls(A(xyz,dtype='float64'),axes(*angles)[:,:2]*k)
    def world(self,x,y):
        return self.origin+self.basis[:,0]*x+self.basis[:,1]*y
    def shift(self,x,y):
        return Plane(self.world(x,y),self.basis)
    def shrink(self,s,cx=0.,cy=0.):
        return Plane(self.world((1.-s)*cx,(1.-s)*cy),self.basis*s)
    @classmethod
    def align(cls,anchor,u,v,k,angles):
        basis=axes(*angles)[:,:2]*k
        return cls(A(anchor)-basis@A([u,v]),basis)

def interpolated(a,b,q):
    return Plane(a.origin+(b.origin-a.origin)*q,a.basis+(b.basis-a.basis)*q)

@dataclass(frozen=True)
class Camera:
    u:float
    xyz:object
    axes:object
    focus:float
    opening:float
    def eye(self,xyz):
        return (xyz-self.xyz)@self.axes
    def pixels(self,xyz):
        p=self.eye(xyz)
        z=p[...,2:3]
        return np.concatenate([CENTER+F*p[...,:2]/np.maximum(.001,z),z],axis=-1)
    def world(self,x,y,depth):
        return self.xyz+self.axes@A([(x-960.)*depth/F,(y-540.)*depth/F,depth])
    def lens(self,sheet):
        structure=np.column_stack((sheet.basis,sheet.origin-self.xyz))
        return LENS@self.axes.T@structure
    def blur(self,d):
        return self.opening*np.abs(self.focus/np.maximum(d,NEAR)-1.)

@lru_cache(maxsize=128)
def camera(t):
    x,y,z,yaw,pitch,roll,focus,fnum=TRAVEL.at(t)
    return Camera(t,A([x,y,z]),axes(yaw,pitch,roll),focus,fnum)

def project(H,x,y):
    p=H[:,0]*x+H[:,1]*y+H[:,2]
    return np.array([p[0]/max(.001,p[2]),p[1]/max(.001,p[2]),p[2]])

def projected(H,coords):
    p=coords@H[:,:2].T+H[:,2]
    p[:,:2]/=np.maximum(.001,p[:,2:3])
    return p

def corners(w,h,x=0.,y=0.):
    return np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h]])

def to_skia(H):
    return sk.Matrix.MakeAll(*(H/H[2,2]).ravel().tolist())

ORIGIN=Plane.fixed((ENTER.x-960.,ENTER.y-540.,F))
GOAL=Plane.fixed((LEAVE.x-960.,LEAVE.y-540.,4820.+F),LEAVE.k)

def validation():
    coverage()
    for t,p,q in ((675.,ORIGIN,ENTER),(970.,GOAL,LEAVE)):
        h=camera(t).lens(p)
        for x,y in [(0.,0.),(170.,142.),(800.,142.)]:
            assert np.allclose(project(h,x,y)[:2],q.map(x,y))
    for t in (675.,697.,714.,736.,752.,770.,790.,825.,855.,900.,966.,1068.):
        cam=camera(t)
        assert np.allclose(cam.axes.T@cam.axes,np.eye(3))
        assert np.allclose(cam.pixels(cam.world(856.,443.,1715.)),[856.,443.,1715.])
        print(int(t),'camera',np.rint(cam.xyz).astype(int).tolist(),
              'focus',round(cam.focus),'question',np.rint(cam.pixels(ORIGIN.world(170.,142.))).astype(int).tolist(),
              'answer',np.rint(cam.pixels(GOAL.world(170.,142.))).astype(int).tolist())
