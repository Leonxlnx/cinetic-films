"""First light. Deterministic 2700-frame master scene graph."""
import music, search, outro
from edit import *
from flight import FENCES,uv_for

def scene(p,f):
    if f<922:search.scene(p,f)
    elif f<DROP:music.scene(p,f)
    else:outro.scene(p,f)

def shutter(f,samples):
    # Hard match cuts remain hard. Contact moves use the short material shutter.
    if f in FENCES or f in (922,1154,1491,1497,1701):return (0.,)
    if 815<=f<=862:
        if f<821 or f>=851:return (0.,)
        if len(samples)>1:return (-.052,0.,.052)
    if 1744<=f<2227 and len(samples)>1:
        # Bound the optical displacement of the most distant corner during
        # the shutter. This keeps the changing scale of the sharp ridge and
        # the quick jump to the valley from developing multiple outlines.
        span=.276
        k,a=uv_for(f-span*.5)
        _,b=uv_for(f+span*.5)
        travel=max(math.hypot(u-x,v-y) for u,v in ((0,0),(1920,0),(0,1080),(1920,1080))
                for x,y in [b.point(a.left+a.width*u/1920,a.top+a.width*v/1920)])
        if travel<.65:return (0.,)
        count=min(17,2*math.ceil(travel/2.7)+1)
        return tuple(span*(i/(count-1)-.5) for i in range(count))
    return samples

