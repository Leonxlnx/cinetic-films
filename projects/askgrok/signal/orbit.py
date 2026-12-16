"""Path of the light as the command splits. Camera optics in the native 1920 gate."""
from studio import *
from scipy.interpolate import CubicSpline, PchipInterpolator
import staging
from desktop import sample,label
def sequence():
    # Path phase at 4 samples / film frame. Handoff from the central send pulse.
    # (frame, x, y, z) marks are in projected pixels and signed focal offsets.
    k=np.array([
       [401,0,0,0],[445,0,0,0],
       [449,0,0,0],[454,-84,-21,56],[459,-244,-83,256],
       [464,-388,-183,537],[470,-302,-292,765],
       [477,33,-305,873],[484,463,-173,611],[489,610,-13,242],
       [495,534,76,-68],[501,389,39,-210],[508,343,-12,-73],
       [517,381,-27,-10],[534,501,-29,0],[558,668,-28,0],[581,692,-23,0],
       [600,708,-16,0],[617,694,-26,0],[649,677,-58,0],[690,677,-58,0],[850,677,-58,0]])
    t=np.arange(408,752.25,.25)
    ar=np.zeros((len(t),6,4),'f')
    ctx=[]
    rng=np.random.default_rng(907)
    for idx,side in enumerate((-1,1)):
        markers=k.astype(np.float64)
        if idx==0:
            markers[:,1]*=-1.
            markers[:,2]*=-1.
            markers[markers[:,0]>=501,2]*=-1.
            markers[markers[:,0]==501,2]=16
            markers[:,3]*=-.835
            markers[4:12,0]+=np.array([.5,.9,1.1,1.8,1.7,1.,.72,.12])
        path=CubicSpline(markers[:,0],markers[:,1:],bc_type='clamped')
        points=path(t)
        z=points[:,2]
        points[:,:2]*=(1.-z[:,None]/1536)
        ar[:,idx,:3]=points
        roll=np.gradient(points,axis=0)
        # Rotation minimizing local frames. The bundle has a physical cross-section and
        # depth. No hand-painted line weights are stored.
        prev=np.array([.0,.0,1.])
        for j,r in enumerate(roll):
            tangent=r/max(.001,np.linalg.norm(r))
            g=np.cross(tangent,prev)
            u=g/max(.001,np.linalg.norm(g))
            h=np.cross(u,tangent)
            if np.linalg.norm(h)>.5:prev=h
            ar[j,2+idx,:3]=u
            ar[j,4+idx,:3]=h
        power=np.linalg.norm(roll,axis=1)*4.
        ar[:,idx,3]=power
        ctx.append(points)
    ar[:,:,:3][t<448.5]=.0
    assert np.isfinite(ar).all()
    with (A/'paths.flt').open('wb') as h:
        h.write(struct.pack('<III',ar.shape[1],ar.shape[0],4));h.write(ar.astype('<f4').tobytes())
    for f in (450,458,471,478,490,505,519,535,555,572):
        p0=ar[round(4*(f-408)),:2]
        print(f, np.round(p0[:,:2]/(1.-p0[:,2:3]/1536.),1).ravel())
def letter_masks():
    text=[('Working',408,73,93,488,-.022),('in parallel',408,199,93,488,-.022),
          ('Data Bot',202,326,52,505,-.016),('Media Bot',611,326,52,505,-.016)]
    def draw(c):
        for s,x,y,n,w,k in text:
            print(s,place(s,0,0,n,w,k).ink)
            label(c,s,x,y,n,w,0xFFFFFF,.5,k)
    density=2
    z=sample(draw,816,394,density)
    m=sdf(z[:,:,3],density,.54)
    texture('parallel',pack_dist(m/24))
if __name__=='__main__':sequence();letter_masks()
