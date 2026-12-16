"""Hand-traced pink spiral, scalloped edge and a floating, porous slice."""
from light import *
from neon import route,uniform
from scipy.interpolate import PchipInterpolator
import capillary
CENTER=v(8.7,109.3,.0)
EXTENT=151.
# A tracing of the curl on the second plate, in the photographer's perspective.
INK=[(403.,450.),(398.8,444.1,386.8,452.1,388.2,461.),
     (389.6,471.36,401.22,477.39,414.12,474.2),
     (427.89,470.89,433.,462.84,429.38,455.17),
     (425.54,439.87,405.8,431.13,388.35,433.92),
     (368.3,436.43,360.32,451.18,368.09,464.3),
     (373.61,472.78,384.21,477.17,398.72,481.43)]
def unproject(p):
    z=a(p)-v(389.,384.)
    y=1840.*z[...,1]/(.601815*1840.+z[...,1]*.798636)
    x=z[...,0]*(1840.-y*.798636)/1840.
    return np.stack((x,y),axis=-1)-CENTER[:2]
@cache
def stroke(n=1800):
    return uniform(unproject(route(*INK)),n)
@cache
def mask(dim):
    dest=np.zeros((dim,dim,3),dtype='u1')
    pressure=PchipInterpolator(np.linspace(.0,1.,9),[3.14,4.36,4.64,4.16,4.21,3.98,3.17,2.45,.81])
    pts=stroke(1426)
    u=np.linspace(0.,1.,len(pts))
    scale=dim/EXTENT
    for (x,y),k,r in zip((pts/EXTENT+.5)*dim,u,pressure(u)*scale):
        cv.circle(dest,(round(x*16),round(y*16)),round(r*16),(255,round(k*244)+6,255),-1,cv.LINE_AA,4)
    dist=cv.distanceTransform((dest[:,:,0]>128).astype('u1'),cv.DIST_L2,5)
    dest[:,:,2]=np.uint8(np.clip(dist*(64./scale),0.,255.))
    return cv.GaussianBlur(dest,(0,0),.309*scale)
def texture(s):
    if 'pink' not in s.bank:
        s.bank['pink']=s.texture(mask(1336 if s.fine else 928))
    return s.bank['pink']
def shape(angle):
    scallop=np.cos(angle*18.+.281*np.sin(angle*5.))
    return 57.53+2.982*scallop-.443*scallop**2+1.061*np.sin(3.*angle+.75)+.7*np.sin(11.*angle+.5)
def top(local):
    p=local[...,0]-local[...,1]*.167
    q=local[...,1]*.953
    theta=np.arctan2(q,p)
    rad=np.maximum(.01,np.sqrt(p**2+q**2))
    r=rad/shape(theta)
    return 3.01+.51*r*r-.39*np.sin(p*.036)-.227*np.cos(q*.134)-7.16*r**31.
@cache
def wheel(high=False):
    mesh=uv(361 if high else 250,106 if high else 72)
    theta=TAU*mesh[...,0]
    rad=shape(theta)*mesh[...,1]**.66
    y=rad*np.sin(theta)*1.049
    x=rad*np.cos(theta)+y*.167
    local=np.stack((x,y),axis=-1)
    z=top(local)
    p=np.stack((x,y,z),axis=-1)
    n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
    n[0]=v(.0,.0,1.)
    return p,n,local/EXTENT+.5
def phase(t):
    return step(31.637,32.354,t)
def motion(t):
    age=max(.0,t-31.657)
    enter=phase(t)
    twist=step(32.326,33.57,t)
    still=1.-step(33.27,34.32,t)
    bob=math.sin(age*12.7)*math.exp(-1.61*age)*enter
    x=CENTER[0]+enter*3.57+3.46*bob
    y=CENTER[1]-7.23*enter+.66*bob
    z=.0+.36*enter+1.41*bob
    yaw=18.1*enter+45.13*twist-9.78*step(33.48,35.27,t)
    tilt=2.88*bob+2.1*enter*math.sin(3.77*t)*still
    pitch=1.89*math.cos(3.87*t)*enter*still
    return trs(x,y,z,rx=tilt,ry=pitch,rz=yaw)
def released(t):
    return 1.497*step(32.743,34.218,t)
def lift(t):
    return sat(released(t))
def draw(s,t):
    g,n,coord=wheel(s.fine)
    with s.group(motion(t)):
        s.add(g,n,coord,(1.,1.,1.),(14.,phase(t),lift(t)))
    s.draw(textures=dict(art=texture(s)),event=(.0,.0,.0,.0))
def locate(t,u):
    q=np.asarray(u,dtype='f4').reshape(-1)
    p=stroke(1800)
    x=np.arange(len(p),dtype='f4')/(len(p)-1)
    local=np.stack([np.interp(q,x,z) for z in p.T],-1)
    points=np.column_stack((local,top(local)))
    return apply(a(points),motion(t))

