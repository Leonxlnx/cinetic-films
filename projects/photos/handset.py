"""A short landscape reveal of the working screen, sized from Pixel 10 specifications.
Coordinates are in panel pixels. We project the bevel, key bed, glass and display on
separate planes, with the touch and screen content on exactly the same plane.
"""
from optics import *
from dataclasses import dataclass

W,H=2424.,1080.
CX,CY=W*.5,H*.5
OUTW,OUTH,DEPTH=2532.,1182.,134.
RIM=172.
LENS=4020.
def matrix3(ax,ay,az):
    x,y,z=np.radians([ax,ay,az])
    rz=np.array([[cos(z),-sin(z),0],[sin(z),cos(z),0],[0,0,1]])
    rx=np.array([[1,0,0],[0,cos(x),-sin(x)],[0,sin(x),cos(x)]])
    ry=np.array([[cos(y),0,sin(y)],[0,1,0],[-sin(y),0,cos(y)]])
    return rz@rx@ry
@dataclass
class Pose:
    scale:float=1.
    x:float=960.
    y:float=540.
    ax:float=0.
    ay:float=0.
    az:float=0.
    def __post_init__(self):
        rot=matrix3(self.ax,self.ay,self.az)
        self.model=rot
        self.cam=np.array([[self.scale,0,self.x/LENS],[0,self.scale,self.y/LENS],[0,0,1/LENS]])@rot
        self.bias=np.array((self.x,self.y,1.))-self.cam@np.array((CX,CY,0))
    def m(self,z=0):
        m=self.cam.copy()
        m[:,2]=m[:,2]*z+self.bias
        m/=m[2,2]
        return sk.Matrix.MakeAll(*m.flatten())
    def at(self,x,y,z=0):
        v=self.cam@np.array((x,y,z))+self.bias
        return float(v[0]/v[2]),float(v[1]/v[2])
    @contextlib.contextmanager
    def plane(self,p,z=0):
        p.c.save()
        p.c.concat(self.m(z))
        try:yield
        finally:p.c.restore()
def lacquer(p,bounds,r,cols,pos=None,x0=0,x1=2300,y0=0,y1=600):
    brush=sk.GradientShader.MakeLinear([(x0,y0),(x1,y1)],[rgba(c) for c in cols],pos)
    p.c.drawRoundRect(R(*bounds),r,r,sk.Paint(Shader=brush,AntiAlias=True))
def metal(p,pose,alpha=1.):
    if alpha<.002:return
    # The display itself occludes all thirteen chassis cross-sections. Cull
    # that common interior before expensive gradients and perspective fills.
    corners=np.array([pose.at(x,y) for x,y in [(86,52),(W-86,52),(W-86,H-52),(86,H-52)]])
    left=max(corners[0,0],corners[3,0])
    right=min(corners[1,0],corners[2,0])
    top=max(corners[0,1],corners[1,1])
    bottom=min(corners[2,1],corners[3,1])
    with p.scope():
        p.c.clipRect(R(left,top,right-left,bottom-top),sk.ClipOp.kDifference,False)
        _layers(p,pose,alpha)

def _layers(p,pose,alpha=1.):
    if alpha<.002:return
    # Ground contact softens behind the projected rear shell, separate from the glass.
    with pose.plane(p,DEPTH+26):
        p.shadow(*C(CX,CY+25,OUTW-36,OUTH-38),RIM,.135*alpha,54,30,0x1e2732)
        p.shadow(*C(CX,CY+4,OUTW-18,OUTH-18),RIM,.078*alpha,20,19,0x12202b)
    gloss=pose.ay*-.7+pose.ax*.9
    for z,bg,trim in [(131,0x3e454c,19),(127,0x343b44,8),(120,0x69717b,3),(108,0x87919b,2),(96,0x666d76,1),(83,0x555d68,1),(70,0x646d77,0),(57,0x737c84,0),(44,0x616971,0),(30,0x656e77,2),(22,0x424852,4),(12,0x262b31,7),(8,0x555f69,9)]:
        with pose.plane(p,z):
            b=C(CX,CY,OUTW-2*trim,OUTH-2*trim)
            c=mix(bg,0xa9bbc0,.34)
            dark=mix(bg,0x151719,.53)
            edge=mix(bg,0xe6edf3,.41)
            lacquer(p,b,RIM-trim,[c,dark,bg,c,edge,c,dark,bg,edge],[0,.145,.255,.44,.69,.78,.915,.96,1],x0=-78+gloss*12,x1=2470+gloss*12,y1=140)
            if z in (83,70,57):
                # The two volume and power controls sit on the side rail.
                for cx,w in ((954,144),(1289,271)):
                    b=C(cx,-47,w,29)
                    lacquer(p,b,11,[dark,c,edge,bg,dark],[0,.18,.71,.88,1],x0=cx-w*.5,x1=cx+w*.5,y0=-42,y1=-18)
    with pose.plane(p,6):
        lacquer(p,C(CX,CY,OUTW-25,OUTH-25),RIM-12,[0x141619,0x383c40,0x0d0f11,0x636b73,0x161b23,0x464d51,0x13181c],[0,.09,.19,.52,.79,.92,1])
    with pose.plane(p,1.8):
        p.box(*C(CX,CY,OUTW-33,OUTH-33),RIM-16,0x07080a)
        p.box(*C(CX,CY,OUTW-41,OUTH-41),RIM-20,0x0c0d0e)
        # Earpiece slit and lens.
        p.box(-39,386,5,308,3,0x090b0e)
@contextlib.contextmanager
def display(p,pose,alpha=1):
    metal(p,pose,alpha)
    with pose.plane(p):
        p.clip(0,0,W,H,RIM-51)
        p.box(0,0,W,H,0,0x000000)
        yield
        if alpha>.001:
            p.box(*C(CX,H-23,406,11),5,WHITE,.79*alpha)
            p.dot(71,CY,36,0x090a0d,alpha)
            p.dot(71,CY,26,0x121314,alpha)
            p.dot(71,CY,20,0x010407,alpha)
            p.dot(66,CY-7,5,0x172b38,.6*alpha)
            p.dot(80,CY+7,2,0x4285a1,.3*alpha)
            # Narrow glass return. Keep highlights at the rim.
            phase=clamp(.24-pose.ay*.008,.12,.43)
            shade=sk.GradientShader.MakeLinear([(-294.,766.),(1234.,-448.)],
                 [rgba(WHITE,0),rgba(WHITE,.005*alpha),rgba(WHITE,.038*alpha),rgba(WHITE,.007*alpha),rgba(WHITE,0)],
                 [0,phase-.1,phase,phase+.014,1])
            p.c.drawRect(R(0,0,W,H),sk.Paint(Shader=shade,AntiAlias=True))

