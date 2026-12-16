"""Absolute frame timing. Every hold and impelled movement can be inspected numerically."""
from functools import lru_cache
import math
from bisect import bisect_right

FPS=60
LENGTH=2700
STILL=2587
def beat(n):
    return round(FPS*(.184+n*60/123))
def bar(n):
    return beat(n*4)

def segments(f,knots):
    return max(0,bisect_right(knots,f)-1)

@lru_cache(1024)
def prepare(keys):
    x=tuple(k[0] for k in keys)
    y=tuple(k[1] for k in keys)
    widths=tuple(b-a for a,b in zip(x,x[1:]))
    if min(widths)<=0:
        raise ValueError(f'Unordered keys {x}')
    slopes=tuple((b-a)/w for a,b,w in zip(y,y[1:],widths))
    out=[0.]*len(keys)
    for i,k in enumerate(keys):
        if len(k)>2 and k[2] is not None:
            out[i]=k[2]
        elif i>0 and i+1<len(keys):
            a,b=slopes[i-1:i+1]
            if a*b>.00000000001:
                p,q=widths[i-1:i+1]
                l=2.*q+p
                r=q+2.*p
                out[i]=(l+r)/(l/a+r/b)
    return x,y,out

def curve(f,*keys):
    """Cubic Hermite interpolation with shape-preserving velocity defaults.
    Supply a third value for an authored velocity, in state units per frame."""
    x,y,v=prepare(keys)
    if f<=x[0]:return y[0]
    if f>=x[-1]:return y[-1]
    i=bisect_right(x,f)-1
    dx=x[i+1]-x[i]
    u=(f-x[i])/dx
    h=u*u*(3.-2.*u)
    return y[i]+(y[i+1]-y[i])*h+dx*(v[i]*u*(1.-u)**2-v[i+1]*u*u*(1.-u))

def windows(f,starts):
    """Clamp exposures to the exact shot of their output position."""
    i=bisect_right(starts,f)-1
    lo=starts[i]
    hi=starts[i+1] if i<len(starts)-1 else LENGTH
    return lo,hi

def shutter(f,count,width,cuts):
    if count<2 or width<=0:
        return (float(f),)
    lo,hi=windows(f,cuts)
    return tuple(min(hi-.501,max(lo-.499,f+width*((n+.5)/count-.5))) for n in range(count))

def aperture(f,fast,quality):
    """Use enough samples for moving strokes, fewer for subtly lit material."""
    if quality==0:
        return 1,0.
    for a,b,n,exposure in fast:
        if a<=f<b:
            return (n if quality>=2 else max(1,n//2)),exposure
    return 1,0.
