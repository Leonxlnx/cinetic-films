"""An arclength-parametrised surface for the moving ink.
No fixed picture is animated. Textures contain the actual composed glyph masks.
A changing tangent and cross-section determine the light, face, back and penumbra.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from ink import *
import numpy as np


@lru_cache(384)
def grid(nx,ny):
    quads=[]
    for j in range(ny-1):
        for i in range(nx-1):
            t=j*nx+i
            quads.extend((t,t+1,t+nx,t+nx,t+1,t+nx+1))
    return quads


@lru_cache(64)
def skin(text,style,face_size,soft=False,footprint=0.):
    """The white alpha of a fresh vector run, with a tiny transparent gutter."""
    q=words(text,face_size,0,0,style)
    pad=max(round(face_size*(.13 if soft else .016))+3,math.ceil(footprint*4)+2)
    x=max(4,math.ceil(q.w)+2*pad)
    y=max(4,math.ceil(q.h)+2*pad)
    s=skia.Surface(x,y)
    c=s.getCanvas()
    c.clear(0)
    q.moved(x*.5,y*.5).draw(c,WHITE,blur=face_size*.035 if soft else footprint)
    img=s.makeImageSnapshot()
    shader=img.makeShader(skia.TileMode.kDecal,skia.TileMode.kDecal,skia.SamplingOptions(skia.FilterMode.kLinear))
    return x/q.w,y/q.h,x,y,skia.Paint(Shader=shader,AntiAlias=True)


@lru_cache(96)
def uv(nx,ny,x,y):
    return [skia.Point(x*j/(nx-1),y*i/(ny-1)) for i in range(ny) for j in range(nx)]


def center_ribbon(w,h,nx,ny,yaw,twist,rise,wave,curl,mark,phase0):
    """Integrate unit tangents from the center. Width remains stable as the face turns."""
    u=np.linspace(-.5,.5,nx,dtype=np.float32)
    v=(np.linspace(-.5,.5,ny,dtype=np.float32)*h)[:,None,None]
    az=yaw[0]+yaw[1]*np.sin((u+phase0)*PI*1.28)
    pitch=rise+wave*np.cos((u+.05+phase0)*PI*1.35)
    roll=twist[0]+twist[1]*np.sin((u+phase0)*PI*1.6)+mark*np.exp(-((u-phase0)*3.9)**2)
    ca,sa,cb,sb,cr,sr=np.cos(az),np.sin(az),np.cos(pitch),np.sin(pitch),np.cos(roll),np.sin(roll)
    axis=np.stack([ca*cb,sb,sa*cb],axis=-1)
    transverse=np.stack([-ca*sb,cb,-sa*sb],axis=-1)
    z=np.stack([-sa,np.zeros_like(sa),ca],axis=-1)
    triad=transverse*cr[:,None]+z*sr[:,None]
    normal=z*cr[:,None]-transverse*sr[:,None]
    center=np.zeros_like(axis)
    center[1:]=np.cumsum((axis[1:]+axis[:-1])*(w/(2*(nx-1))),axis=0)
    center-=center[nx//2]
    if abs(curl)<1e-5:
        points=center[None,:,:]+v*triad[None,:,:]
        normals=np.broadcast_to(normal,points.shape)
    else:
        radius=h/curl
        angle=v/radius
        co,si=np.cos(angle),np.sin(angle)
        points=center[None,:,:]+radius*(si*triad[None,:,:]+(1-co)*normal[None,:,:])
        normals=co*normal[None,:,:]-si*triad[None,:,:]
    return points,normals


def light(points,normals,base,shade,rake,alpha):
    """Tint a physical surface rather than applying a screen-space highlight."""
    # Broad softbox above left, low bounce and the travelling narrower reflection.
    nx,ny,nz=[normals[:,:,i] for i in range(3)]
    front=np.maximum(.0,-.344*nx-.525*ny+.779*nz)
    fill=np.clip(.53+.57*front+.09*ny,.22,1.08)
    spec=np.clip(-.16*nx-.32*ny+.932*nz,0,1)**34
    narrow=np.clip(.385*nx-.254*ny+.887*nz,0,1)**72
    edge=np.clip(1.-nz,0,1)**1.74
    reflected=spec*.12+narrow*.18+edge*.065
    # The small rake travels with the sheet in object space.
    if rake is not None:
        site,power=rake
        u=np.linspace(0,1,nz.shape[1],dtype=np.float32)
        reflected+=power*np.exp(-((u[None,:]-site)*9.4)**2)*(.42+.58*nz)
    channels=[]
    for i,c in enumerate(split(base)):
        a=(c/255.)**2.18
        level=a*fill+reflected*(.19+.44*a)+(0.10 if i==0 else .015)*edge
        level=a*(1-shade)+level*shade
        channels.append(np.round(np.clip(level,0,1)**(1/2.18)*255).astype(np.uint32))
    color=(np.uint32(round(255*clamp(alpha)))<<np.uint32(24))|(channels[0]<<16)|(channels[1]<<8)|channels[2]
    return color.ravel().tolist()


def project(points,cx,cy,depth,lens=2190):
    mag=lens/(lens-depth-points[:,:,2:3])
    return np.array([960,540],np.float32)+(points[:,:,:2]+np.array([cx-960,cy-540],np.float32))*mag


def draw_grid(c,xy,shader,cols,x,y):
    ny,nx=xy.shape[:2]
    seq=[skia.Point(a,b) for a,b in xy.reshape(-1,2).tolist()]
    v=skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode,seq,uv(nx,ny,x,y),cols,grid(nx,ny))
    c.drawVertices(v,shader,skia.BlendMode.kModulate)


def coverage(c,source,dest):
    # The vector mask and bilinear sample already supply a one-half-texel
    # standard deviation. Preserve integrated strokes during minification.
    m=c.getTotalMatrix()
    mag=max(.1,math.hypot(m.getScaleX(),m.getSkewY()))
    ratio=source/(dest*mag)
    width=math.sqrt(max(0,(ratio*.306)**2-.25))
    return min(4.5,round(width*8)/8.)


def leaf(c,q,col=WHITE,*,a=1,depth=0,yaw=(0,0),twist=(0,0),rise=0,wave=0,curl=0,
         mark=0,phase0=0,shade=1,rake=None,shadow=0,edge=0,quality=1,face_size=None):
    """Angles in radians. A leaf has no opaque backing, only shaped lettering."""
    if a<=.002:return
    if not q.text.strip():return
    cx,cy=q.center
    max_face=max(88,min(370,round(q.size*1.55/24)*24)) if face_size is None else face_size
    max_face=min(max_face,math.floor(2360*q.size/max(1,q.w)))
    max_face=max(64,int(max_face))
    count=1+int(max(14,min(66,round(q.w*quality/20))))*2
    ny=11 if abs(curl)>.035 else 5
    filter_px=coverage(c,max_face,q.size)
    def sheet(soft):
        ax,ay,x,y,sh=skin(q.text,q.run.style,max_face,soft,0 if soft else filter_px)
        p,n=center_ribbon(q.w*ax,q.h*ay,count,ny,yaw,twist,rise,wave,curl,mark,phase0)
        return p,n,x,y,sh
    if shadow>0:
        p,n,x,y,sh=sheet(True)
        h=np.clip(p[:,:,2:3]+depth,0,220)
        xy=p[:,:,:2]+np.array([cx+4,cy+5],np.float32)+h*np.array([.069,.108],np.float32)
        colors=[argb(0,a*shadow)]*(ny*count)
        draw_grid(c,xy,sh,colors,x,y)
    p,n,x,y,sh=sheet(False)
    xy=project(p,cx,cy,depth)
    if edge>0:
        rim=color(col,0x451F21,.58)
        q0=project(p-n*edge,cx,cy,depth)
        draw_grid(c,q0+np.array([.12,.34],np.float32)*edge,sh,[argb(rim,a)]*(ny*count),x,y)
    draw_grid(c,xy,sh,light(p,n,col,shade,rake,a),x,y)


def study():
    from atlas import Sheet
    s=Sheet(1536,864)
    c=s.start(PAPER)
    rect(c,0,545,1920,1080,ink(BLACK))
    q=words("Friday at 6",176,1110,286,FIRM)
    leaf(c,q,INK,yaw=(-.095,.44),twist=(.1,.63),rise=-.215,wave=.25,curl=.41,phase0=.41,depth=10,shadow=.22,edge=2.2,rake=(.32,.08))
    p=words("East Hall",178,640,327,FIRM)
    leaf(c,p,RED,yaw=(.065,-.62),twist=(-.19,.67),rise=.34,wave=-.22,curl=.36,phase0=-.39,depth=74,shadow=.25,edge=2.4,rake=(.25,.25))
    g=words("ggg",380,405,787)
    leaf(c,g,RED,yaw=(.22,-.62),twist=(-.1,.72),curl=.61,phase0=.09,depth=105,edge=3.0,rake=(.23,.5))
    p=words("Shorthand",172,1288,767)
    leaf(c,p,WHITE,yaw=(.12,.74),twist=(.03,.82),rise=-.18,wave=.33,curl=.61,phase0=.65,depth=20,edge=2.1,rake=(.15,.37))
    s.save("review/surface.png")


if __name__=="__main__":
    study()
