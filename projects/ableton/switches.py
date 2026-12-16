"""Alternate acoustic actions for the expanded grid and four subdivision keys."""
from iron import *

def bellows(q):
    # Accordion boot wrapping the post, with round moulded creases.
    m=Mesh();n=64 if q else 36
    turns=4
    profiles=[]
    for f in np.linspace(.0,turns*pi*2.,turns*(14 if q else 8)+1):
        radius=.121-.0245*cos(f)
        z=f/(turns*pi*2.)
        slope=.0245*sin(f)*turns*pi*2.
        s=1./sqrt(1.+slope*slope)
        profiles.append((radius,z,s,-slope*s,.67-.26*cos(f)))
    m.lathe(profiles,n,23)
    return m

def slider(q):
    m=Mesh();n=42 if q else 28
    m.block(.936,.523,-.253,-.153,.047,.021,14,6)
    m.block(.948,.537,-.189,-.164,.041,.005,7,5)
    m.block(.929,.52,-.259,-.236,.043,.005,6,5)
    for x in (-.257,.257):
        p=(x,0,0)
        m.ring(.162,-.292,-.235,.009,14,n,pos=p)
        m.ring(.163,-.272,-.255,.004,2,n,pos=p)
        m.ring(.157,-.298,-.284,.004,7,n,pos=p)
        m.ring(.129,-.305,-.287,.003,6,n,pos=p)
        m.ring(.076,-1.333,-.283,.007,2,n,pos=p)
        m.ring(.083,-.574,-.375,.006,6,n,pos=p)
        m.ring(.095,-.548,-.513,.005,20,n,pos=p)
    return m

def ferrule(q):
    m=Mesh();n=56 if q else 28
    for x in (-.257,.257):
        p=(x,0,0)
        m.ring(.171,-.193,-.127,.009,14,n,pos=p)
        m.ring(.166,-.147,-.116,.007,2,n,inside=.123,pos=p)
        m.ring(.152,-.129,-.101,.006,7,n,inside=.112,pos=p)
    return m
def core():
    return dict(case=slider,boot=bellows,holder=ferrule)

def stems(q,position,x,y,z):
    ob=[Item('case',q),Item('holder',position@transform((x,y,0.)))]
    length=z-.181
    if length>.009:
        for d in (-.257,.257):
            ob.append(Item('boot',position@transform((x+d,y,-.101),scale=(1.,1.,length))))
    return ob

def spring_camera(b):
    if b<54.64:return motion_gate(b)
    t=u(b,54.64,56.)
    l=smooth(b,55.25,56.,1.61)
    return orbit((-.112+.218*t,-.214,.638-.102*l),
                 5.46-.18*t-2.41*l,-7.+21.*t,7.+4.*t+13.*l,2.-7.4*t,45.,.019+.004*l)

