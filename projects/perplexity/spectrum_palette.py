"""A handful of refractive-index swatches for the art department."""
from machine import *
import numpy as np
from lens import illuminant
w,r=illuminant()
d=np.arange(0.,841.,20.)[:,None]
n=1.324+3000/w**2
c=.923
ct=np.sqrt(1-(1-c*c)/n**2)
rs=((c-n*ct)/(c+n*ct))**2
rp=((n*c-ct)/(n*c+ct))**2
p=4*np.sin(2*np.pi*d*(n*ct/w))**2
irr=.5*(rs*p/((1-rs)**2+rs*p)+rp*p/((1-rp)**2+rp*p))
v=np.maximum(0.,irr@r)
x=(v+.009)*np.array([2.74,2.9,3.8])
x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14)
x=1.055*np.clip(x,0.,1.)**(1/2.4)-.055
for nm,val in zip(d,x):
    print(int(nm.item()),'#%02x%02x%02x'%tuple(np.uint8(x[0]*0+val*255)))
