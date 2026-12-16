"""Route a strip of light along the refracted lane and onto the real shell.

A short section of the wire carries a moving caustic. Each sample on the
receiving strip is placed in 3D by reflecting the camera ray about the true
normal at the measured contact with the case. The product surface receives
the virtual strip through the same reflection vector and Fresnel response
as the original lights. The cut is still instantaneous.
"""
import numpy as np

# Positions and normal samples measured by glint_path.trace. Coordinates
# belong to the case model, in cm. The front is curved in both directions.
SHELL=[
 (2.723,-1.380,.828,.645,-.001,.764),
 (2.645,-1.507,.888,.567,-.006,.824),
 (2.600,-1.681,.914,.524,-.025,.851),
 (2.527,-1.853,.948,.456,-.066,.888),
 (2.384,-1.994,.996,.334,-.102,.937),
 (2.233,-2.153,1.021,.241,-.141,.960),
 (2.100,-2.329,1.020,.194,-.198,.961),
 (1.948,-2.454,1.019,.146,-.245,.959),
 (1.765,-2.558,1.012,.093,-.296,.951),
 (1.537,-2.609,1.011,.036,-.323,.946),
 (1.322,-2.672,.991,.007,-.378,.926),
 (1.095,-2.705,.978,.000,-.408,.913),
 (.740,-2.717,.972,.000,-.419,.908),
 (.391,-2.730,.966,.000,-.432,.902),
 (.046,-2.742,.961,.000,-.444,.896),
 (-.417,-2.733,.964,.000,-.436,.900),
 (-.872,-2.724,.969,.000,-.426,.905),
]
LANE=(.57862809,.87673861,.007,.0105)
GAIN=.98

def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),.000001)

def sample(path,t):
    p=np.asarray(path,'f4')
    def key(k):
        a=p[np.clip(k,0,len(p)-1)]
        return a+np.minimum(k,0)[:,None]*(p[1]-p[0])+np.maximum(k+1-len(p),0)[:,None]*(p[-1]-p[-2])
    ix=np.floor(t).astype(int);v=(t-ix)[:,None]
    a,b,c,d=[key(ix+k) for k in (-1,0,1,2)]
    return b+.5*v*(c-a+v*(2.*a-5.*b+4.*c-d+v*(-a+3.*b-3.*c+d)))

def source_strip(pose,t):
    offsets=np.array([-5.8,-4.5,-3.3,-2.1,-.97,.0,.82,1.55,2.4,3.3])
    weight=np.exp(-.5*(offsets/np.where(offsets<0.,2.55,1.49))**2)
    raw=sample(SHELL,t+offsets)
    # Anchor the moving light to the rigid product as it rotates and seats.
    pos=raw[:,:3]@pose[:3,:3].T+pose[:3,3]
    normal=normalize(raw[:,3:]@pose[:3,:3].T)
    ray=normalize(pos)
    reflected=ray-2.*normal*(ray*normal).sum(1,keepdims=True)
    emitter=pos+reflected*4.62
    return np.ascontiguousarray(np.c_[emitter,weight],np.float32),tuple(pos[5])


def place_glint(p,poses,view,t):
    from core import s,bind
    frame=t*60.-2216.
    level=GAIN*(1.-s(frame,9.5,19.5))
    if level>.001 and frame>-.6 and 2 in poses:
        bar,center=source_strip(view@poses[2],frame)
        p['strip'].write(bar)
        spread=s(frame,-.32,5.83)
        level*=2.38+1.79*spread
        radius=.119*(1.22+.55*spread)
        bind(p,causticAim=(level,radius,2.,0.),causticCenter=center)
    else:
        bind(p,causticAim=(0.,0.,0.,0.))
