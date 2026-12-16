"""Perspective over the grid. All dimensions below are in square side units."""
from paper import *
U=128.
PLACE=np.array([[1.,0.,0.],[0.,1.,0.],[0.,0.,0.]])
def pose(rx=0.,ry=0.,rz=0.,center=(0.,0.),result=None,height=0.):
    # [x, y, 1] → [X, Y, Z]. Lift and spin about a fixed material point.
    q=mat(rx,ry,rz)[:,:2]
    base=np.array([*(result if result is not None else center),height])-q@np.array(center)
    return np.column_stack((q,base))
def shifted(m,x,y,h):
    n=m.copy();n[:,2]+=np.array([x,y,h])
    return n
def world(m,points):
    return np.array([[x,y,1.] for x,y in points])@m.T
def flat(points,base=0.):
    return np.array([[x,y,base] for x,y in points])
def shadow(points,island=0.):
    q=np.array(points,copy=True)
    q[:,0]-=.334*(q[:,2]-island)
    q[:,1]+=.475*(q[:,2]-island)
    q[:,2]=island
    return q
class Camera:
    def __init__(self,x=3.5,y=3.5,scale=118.,rx=0.,ry=0.,rz=0.,focus=17.,sx=960.,sy=540.):
        # The viewing direction uses positive depth toward us.
        self.scale=scale
        # Keep true orthographic endpoints orthographic. A residue below
        # one millionth of a degree can trigger perspective rasterisation.
        rx,ry,rz=(.0 if abs(v)<1e-6 else v for v in (rx,ry,rz))
        q=mat(rx,ry,rz)
        center=np.array([x,y,0.])
        axis=np.column_stack((q,-q@center))
        k=np.array([0.,0.,0.,1.])-axis[2]/focus
        self.lens=np.array([scale*axis[0]+k*sx,scale*axis[1]+k*sy,k])
    def corners(self,xyz):
        q=np.array(xyz)
        screen=q@self.lens[:,:3].T+self.lens[:,3]
        return screen[:,:2]/screen[:,2:]
    def matrix(self,m=PLACE,pitch=U):
        s=self.lens[:,:3]@m
        s[:,2]+=self.lens[:,3]
        s[:,:2]/=pitch
        return s/s[2,2]
    def enter(self,c,m=PLACE,pitch=U):
        k=self.matrix(m,pitch)
        c.save()
        c.concat(sk.Matrix.MakeAll(*k.ravel()))
    def fill(self,c,xyz,i=BLACK,o=1.,blur=0.):
        if o<=0.:return
        c.drawPath(polygon(self.corners(xyz)),paint(i,o,0.,blur))
    def boundary(self,c,xyz,i=BLACK,o=1.,w=1.):
        if o<=0.:return
        c.drawPath(polygon(self.corners(xyz)),stroke(None,i,o,w))
