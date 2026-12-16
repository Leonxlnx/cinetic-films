"""Off-axis aperture sampling for the product inserts.

A point on the focus plane has identical screen coordinates in all views.
The camera physically samples different sides of each out-of-focus part.
The nine-sided pupil belongs to the taking camera for the insert. It is
independent of the pictured object's own animated nine blades.
"""
from functools import lru_cache
from dataclasses import replace
import math
import numpy as np

@lru_cache(maxsize=32)
def unobscured(n):
    if n<=1:return ((0.,0.),)
    # A spiral over the lens, normalized to a nine-sided pupil and scheduled
    # to put opposed rays at adjacent subframe times. Center the centroid so
    # subpixel exposure and defocus have independent first moments.
    radius=np.sqrt((np.arange(n)+.5)/n)
    angle=np.arange(n)*math.pi*(3.-math.sqrt(5.))+.38
    sector=math.tau/9.
    radius*=math.cos(sector*.5)/np.cos((angle+sector*.5)%sector-sector*.5)
    pts=np.asarray([radius*np.cos(angle),radius*np.sin(angle)]).T
    # Interleave center and rim. Preserve an average radius throughout both
    # halves of a shutter, even during a rapid focus change.
    half=n//2
    indices=np.arange(n)
    indices[0:2*half:2]=np.arange(half)
    indices[1:2*half:2]=np.arange(n-1,n-1-half,-1)
    if n%2:indices[-1]=half
    pts=pts[indices]
    return tuple(map(tuple,pts-np.mean(pts,axis=0)))

def shift(p,k,n):
    if not p.thinLens or p.aperture<.1 or n<=1:return p
    x,y=unobscured(n)[k]
    # The 2D filter on each subsample covers its remaining part of the iris.
    # Reduce the discrete ray radius to conserve the second moment.
    residue=min(.85,1.30/math.sqrt(n))
    radius=p.aperture*math.sqrt(1.-residue*residue)
    px,py=radius*x,radius*y
    dx=px*(p.dist+p.focusOff)/p.focal
    dy=py*(p.dist+p.focusOff)/p.focal
    u,v,_=p.axes
    aim=np.asarray(p.aim)+u*dx+v*dy
    dest=(p.dest[0]+px,p.dest[1]-py)
    return replace(p,aim=tuple(aim),dest=dest,aperture=p.aperture*residue)

