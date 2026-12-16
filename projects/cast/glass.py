"""Light on the glass comes from three broad sources in panel space.
The surface is evaluated analytically. It does not sample a screenshot.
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


def shoulder(x,a,b):
    v=np.clip((x-a)/(b-a),0,1)
    return v*v*(3-2*v)


def light(x,y,illum=0):
    # Grazing left field. The curved reflector breaks into a soft foreground,
    # a charcoal trough and a narrower return near the lower-right controls.
    a=x-illum
    bend=np.logaddexp((a-63)/22,0)*22
    horizon=y+.58*bend
    skirt=20+11.4*shoulder(a,55,216)
    broad=36.3/(1+np.exp(np.clip((horizon-231)/skirt,-25,25)))
    radial=a+y*1.12-728
    rim=np.where(radial<0,65.,193.).astype(np.float32)
    high=(.129+.88*shoulder(y,0,142))*(1-shoulder(y,178,395))
    lower=17.7*np.exp(-.5*(radial/rim)**2)*high
    shade=8.1*np.exp(-.5*((a+(.31*y)-113)/160)**2-.5*((y-427)/48)**2)
    result=17.02+broad+lower+shade
    return np.clip(result,17,53.35)


@lru_cache(4)
def panel(illum=0):
    u=(np.arange(1500,dtype=np.float32)+.5)[None,:]/2
    v=(np.arange(950,dtype=np.float32)+.5)[:,None]/2
    D=light(u,v,illum)
    # Sub-code rounding with a fixed, zero-mean isotropic dither. The field
    # remains still while the commands move. No per-frame noise synthesis.
    rng=np.random.default_rng(35872)
    r=rng.random(D.shape,dtype=np.float32)-.5
    L=np.rint(D+.68*r).astype(np.uint8)
    image=np.empty((950,1500,4),dtype=np.uint8)
    image[:,:,:3]=L[:,:,None]
    image[:,:,3]=255
    return skia.Image.fromarray(image,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType,copy=True)


def draw(c,outline,illum):
    c.save()
    c.clipPath(outline,skia.ClipOp.kIntersect,True)
    c.scale(.5,.5)
    c.drawImage(panel(illum),0,0)
    c.restore()
