"""Light on the program's vibrating line. Both ends are fixed. Every
moving ridge is displaced by the recording already present in the score.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from ink import *
from leaf import grid
from positions import stroke


def contact(q,t,take):
    lamp=np.zeros_like(q)
    for j in range(6):
        f,site,channel,speed=stroke(int(take),j)
        delta=t-f
        if delta<-2.9 or delta>10:continue
        attack=math.exp(-.5*(delta/(1.18 if delta<0 else 2.46))**2)
        grip=.037+.014*math.tanh(delta*.5)
        lamp+=attack*np.exp(-.5*((q-site)/grip)**2)
    return lamp


RESOLVED=("fresh","print","cloth","satin")


def finite(x):
    # A finite strike has a small width on the string. The smoothed field
    # retains the two fixed endpoints and respects the measured decay.
    r=np.arange(-7,8)
    weights=np.exp(-.5*(r/2.36)**2)
    return np.convolve(np.pad(x,(7,7),mode="reflect",reflect_type="odd"),weights/weights.sum(),"valid")


def surface_curves(q,m,e,t,second,method):
    if method in RESOLVED:
        m=finite(m)
        e=np.maximum(0,finite(e))
    mark=contact(q,t,second)
    center=(-132 if method in RESOLVED else -153)*m
    height=(2.1+(45 if method in RESOLVED else 49)*e)*(1-.11*mark)+1.85*mark
    return m,e,mark,center,height


def colored(y,mark,top,opposite,live,gain,sun,v,method):
    # Keep the original program's palette in the valleys. Widen the overhead
    # reflector for the matte variations, narrowing it only at the contact.
    warm=[0xFF9690,RED,0xE12F33,0xBB292D]
    samples=np.array([split(a) for a in warm]).T
    stop=np.array([-140,-140+.46*268,-140+.95*268,128])
    lambert,paper,side,hit={
        "fresh":(.31,.062,.047,.35),
        "print":(.49,.027,.014,.235),
        "cloth":(.62,.087,.032,.308),
        "satin":(.65,.128,.077,.315)
    }[method]
    profile=top**(.48 if method=="print" else .85)
    reflection=live*(paper*profile+side*opposite**.72)
    reflection+=hit*mark*(1-.2*v)
    colors=[]
    for i,channel in enumerate(samples):
        base=(np.interp(y,stop,channel)/255.)**2.16
        light=base*(1+lambert*live*(gain-1))+reflection*sun[i]
        colors.append(np.rint(np.clip(light,0,1)**(1/2.16)*255).astype(np.uint32))
    return 0xFF000000|(colors[0]<<16)|(colors[1]<<8)|colors[2]


def strip(q,m,e,t,second,method):
    v=np.array([-1.,-.947,-.765,-.575,-.38,-.16,.0,.213,.44,.72,.93,1.],np.float32)[:,None]
    x=q*777
    m,e,mark,center,height=surface_curves(q,m,e,t,second,method)
    d=np.gradient(m,x)*(132 if method in RESOLVED else 153)
    roll=(-.04+.76*np.tanh(d*.91))*(.32+.68*np.minimum(1,2.1*e))
    y=center+v*height
    # Field of tangent planes. Transverse depth expresses both the source's
    # tension wave and a small cross-section that takes the local load.
    face=.128+.147*np.sqrt(e)
    arc=(1-v*v)*face+v*roll
    z=m*49+arc*height
    slope_z=np.gradient(z,x,axis=1)
    slope_y=np.gradient(y,x,axis=1)
    transverse_z=roll-2*face*v
    nx=slope_y*transverse_z-slope_z
    ny=-transverse_z
    nz=1/np.sqrt(1+nx*nx+ny*ny)
    nx*=nz
    ny*=nz
    # Upper softbox and a very short white mark where the actual wood hits.
    key=np.maximum(0,-.353*nx-.574*ny+.738*nz)
    top=np.maximum(0,-.133*nx-.291*ny+.947*nz)**43
    opposite=np.maximum(0,.229*nx+.327*ny+.916*nz)**57
    live=np.clip(4.3*e+3.1*np.abs(m)+mark,0,1)
    gauge=np.clip(.5-y/272,0,1)
    # Choose the material by diffuse scatter and specular width, never by
    # changing the displacement or visual timing.
    if method in RESOLVED:
        gain=(.29+.925*key)*(.938+.168*gauge)
        sun=(1.,.817,.715)
        return v,x,y,colored(y,mark,top,opposite,live,gain,sun,v,method)
    if method=="vellum":
        gain=(.49+.637*key)*(.922+.133*gauge)
        shine=(.112*top+.055*opposite+.027*(v+.33)**2)*live
        glaze=.305
    elif method=="enamel":
        gain=(.241+1.027*key)*(.84+.19*gauge)
        shine=(.365*top**2+.219*opposite+.041*v*v)*live
        glaze=.525
    elif method=="wire":
        gain=(.3+.89*key)*(.85+.245*gauge)
        shine=(.155*top+.213*opposite+.192*np.maximum(0,-v)**8)*live
        glaze=.415
    elif method=="lake":
        gain=(.282+.837*key)*(.767+.325*gauge)
        shine=(.10*top**2+.024*opposite+.018*v*v)*live
        glaze=.345
    else:raise ValueError(method)
    shine+=glaze*mark*(1-.28*v)
    colors=[]
    sun=(1.,.817,.715)
    for i,channel in enumerate(split(RED)):
        baseline=(channel/255.)**2.16
        val=baseline*(1-live+live*gain)+shine*sun[i]
        val=np.rint(np.clip(val,0,1)**(1/2.16)*255).astype(np.uint32)
        colors.append(val)
    packed=0xFF000000|(colors[0]<<16)|(colors[1]<<8)|colors[2]
    return v,x,y,packed


def surface(c,x,y,u,t,second,method,q,m,e):
    v,x0,Y0,bits=strip(q,m,e,t,second,method)
    top=tuple(zip(x0,Y0[0]))
    underside=tuple(zip(x0[::-1],Y0[-1,::-1]))
    curve=path(top+underside)
    c.save()
    c.translate(x,y)
    if u<.999:clip(c,0,-184,u*779,184)
    c.clipPath(curve,skia.ClipOp.kIntersect,True)
    # The analytical path supplies exact edge coverage. Extend the material
    # beyond it by one device pixel to avoid stair steps along the silhouette.
    Y0[0]-=2.2
    Y0[-1]+=2.2
    cols=list(range(0,len(q),2))
    if cols[-1]!=len(q)-1:cols.append(len(q)-1)
    pos=np.empty((len(v),len(cols),2),np.float32)
    pos[:,:,0]=x0[cols]
    pos[:,:,1]=Y0[:,cols]
    vertices=[skia.Point(a,b) for a,b in pos.reshape(-1,2).tolist()]
    mesh=skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode,vertices,None,
                                 bits[:,cols].ravel().tolist(),grid(len(cols),len(v)))
    c.drawVertices(mesh,ink(WHITE))
    c.restore()


def test(c,t,mode):
    from stringvoice import tone
    c.clear(argb(BLACK))
    tone(c,1051,358,1,t,False,mode)


if __name__=="__main__":
    from proofplates import compact
    compact("sound",["line","vellum","enamel","wire","lake"],[689,710,722,735,819],
            test,(1027,192,1853,525),312,focus=[722])
