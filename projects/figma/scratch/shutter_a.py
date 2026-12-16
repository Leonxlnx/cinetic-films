"""Shots and cues are tied to the absolute music clock, 128 bpm."""
from court import court
from prototype import prototype
from common import *

def frame(g,b):
    if g.center<4. or 45<=g.center<56:court(g,b)
    elif g.center<45.:prototype(g,b)
    else:
        from rally import rally
        rally(g,b)

def exposure(b):
    # The sports insert uses a shorter shutter where the lens almost
    # touches the seam. The lettering remains readable in the fast pans.
    stop=max(pulse(b,47.91,.73),pulse(b,74.59,.78),pulse(b,.2,1.04))
    stop=max(stop,pulse(b,50.15,.59),pulse(b,2.07,.26),pulse(b,54.077,.39))
    stop=max(stop,.81*pulse(b,72.395,.50))
    for k in (5.33,9.98,22.64,36.64,42.38,70.93):
        stop=max(stop,.73*pulse(b,k,.69))
    return .44-.217*stop

def shutter(b,q):
    if q==0:return 1
    if 74.11<b<75.27:return 14 if q>=2 else 8
    if 47.11<b<48.74:return 12 if q>=2 else 7
    if 72.04<b<72.96:return 10 if q>=2 else 6
    if q>=2:
        for a,d in [(4.73,5.89),(9.63,10.66),(22.,23.37),(36.08,37.14),(42.,43.33),(70.66,71.19)]:
            if a<b<d:return 9
    if 42.<b<43.29:return 6
    if 70.31<b<77.9:return 6
    if 55.96<=b<70.31 or 77.9<=b<80.46:return 4
    if 80.46<=b<83.55 or 85.81<=b<88.47:return 4
    if 0<=b<4. or 45.6<b<55.96:return 5
    for a,d in [(4.24,6.51),(7.7,11.02),(12.47,13.8),(15,18.43),(18.66,20.2),(21.42,23.9),
                (25.5,26.99),(27.,28.57),(29.98,31.31),(34.41,37.57),(38.21,39.27),(41.98,43.89)]:
        if a<b<d:return 4
    return 1
