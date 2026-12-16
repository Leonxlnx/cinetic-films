"""Color and time tests for the two returns in the measured centre of the patch."""
from machine import *
import numpy as np
import study,lens
from math import *
wave,rgb=lens.illuminant()
cosine=cos(study.PHI)
def s(w,a,b):
    v=max(0.,min(1.,(w-a)/(b-a)))
    return v*v*(3.-2.*v)
def spectral_integral(d):
    n=1.324+3000/wave**2
    c=np.sqrt(1-(1-cosine*cosine)/n**2)
    rs=((cosine-n*c)/(cosine+n*c))**2
    rp=((n*cosine-c)/(n*cosine+c))**2
    x=4*np.sin(2*np.pi*d*(n*c/wave))**2
    response=.5*(rs*x/((1-rs)**2+rs*x)+rp*x/((1-rp)**2+rp*x))
    return np.maximum(0.,response@rgb)
def probe(f,y=340.):
    v=study.camera(f)
    d=study.thickness(f)
    rx=study.solve(d,v.mag,v.angle)
    p,q=v.intercept(rx.a,rx.first,y),v.intercept(rx.c,rx.second,y)
    resp=spectral_integral(d)
    R=np.array([.2126,.7152,.0722])@resp
    # Geometric width projected on screen. Reference values, no shader
    # quantisation or perceptual transfers in the linear-light readings.
    W=.0084*pow(2220./v.r,.43)*(1.-.191-.089*(study.POLISH-1.))
    reach=(p-v.x)/v.r/sin(v.angle)
    width=W*(1.+.068*abs(reach))*v.r
    return float(d),float(R),float(q-p),float(width),float(s(d,2.,39.))
if __name__=='__main__':
    peak=max((probe(f)[1],f) for f in range(1588,1804))
    print('photopic maximum',peak)
    print('frame | nm | R % | separation | width | final tail guard')
    for f in (1588,1622,1651,1664,1698,1725,1749,1772,1786,*range(1788,1804)):
        d,R,x,w,g=probe(f)
        print('%4d %7.2f %8.4f %8.2f %6.2f %6.3f'%(f,d,100.*R,x,w,g))
    print('relative return',probe(1803)[1]/peak[0])
    print('first below 0.1% reflectance',next(f for f in range(1779,1804) if probe(f)[1]<.001))
    print('index and projected ray speed',study.NW,study.SPEED)
