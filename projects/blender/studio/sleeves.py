"""A faster handover between the edge loop and the iris.

Build the focus rim, then telescope each of the real sleeves through its
own throw. The orange selection catches two components in turn. At the end
of the move the aperture center and view coincide with the cut to leaves.
"""
from direction import *

def seat(f,t):
    v=progress(t,432,452)
    az=8.+31.*v
    marks=float(np.interp(f,[432,439,443,447,451],[3.,3.35,3.7,3.82,4.0]))+1.e-4
    p=replace(CLAY,stage=marks,az=az,el=6.+12.6*v,ui=1.89,
              aim=(8.5,-20.45,-1.45),dest=(988.,549.),span=139.-16.*v,
              dist=221.-16.*v,chosen=4,edge=.90,cavity=.75,ridge=1.0,edit=1.,lensEdit=1.)
    return Plan(p,n=8,shutter=.39)

def sleeves(f,t):
    # One mechanical click seats the fluted focus ring. Advance the outer
    # and inner sleeves, let them register, then return to the closed length.
    phase=float(np.interp(f,[452,454,455,458,459,462,464,469,473,477,479,483,488,490],
                            [4.30,4.43,4.45,4.85,4.9,5.10,5.32,5.4,5.71,5.88,6.,6.15,6.27,6.30]))+.0001
    v=progress(t,452,493)
    opening=soft(t,451,465)
    returnA=soft(t,467,482)
    returnB=soft(t,471,488)
    a=cam.SLIDE_A*(1.-returnA)
    b=cam.SLIDE_B*(1.-returnB)
    v_pan=.19*smooth(t,452,493)+.81*soft(t,466,493)
    v_zoom=.18*v+.82*soft(t,469,493)
    cap=vec(8.5,-26.4-.54*(a+b),-1.45)
    p=replace(CLAY,stage=phase,az=68.-55.*v_pan,el=18.-13.3*v_pan,
              roll=-5.4-9.6*v,ui=1.62,aim=blend(cap,SLIT,smooth(t,467,493)),
              dest=(922.+38.*v_pan,517.+23.*v_pan),span=138.-82.*v_zoom,
              slide=a,cell=b,focus=6.5*(1.-opening),dist=246.-89.*v_zoom,
              chosen=17 if f<462 else 5 if f<479 else 12,
              edge=1.08,cavity=.80,ridge=1.24,edit=1. if f<479 else 0.,lensEdit=1.)
    return Plan(p,n=9,shutter=.39)
PROGRAM={432:seat,452:sleeves}
def install():
    for frame,fn in PROGRAM.items():
        scene=REGISTRY[frame]
        REGISTRY[frame]=replace(scene,fn=fn)

