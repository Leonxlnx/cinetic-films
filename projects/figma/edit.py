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
    wide=.44-.217*stop
    # At closest approach the same fibres can move more than 150 pixels
    # in a frame. Keep the two wipes directional without losing the nap.
    seam=.44-.29*max(pulse(b,47.988,.36),pulse(b,74.62,.39))
    pan=.44-.25*max(pulse(b,10.10,.33),pulse(b,36.67,.33))
    brisk=.44-.117*max(pulse(b,k,.62) for k in (7.55,35.35,37.31,53.35,67.1,86.51))
    poster=.44-.122*ramp(b,56.15,57.4)*(1.-ramp(b,65.2,66.58))
    return min(wide,seam,pan,brisk,poster)

# Peaks measured from the projected viewport corners, pointer tip and
# fixed points on the hemisphere. Order the shorter bursts before the holds.
MASTER_BURSTS=(
    (16,47.72,48.28), (16,36.51,36.88), (14,9.93,10.28),
    (9,1.94,2.38), (9,53.87,54.41),
    (8,57.70,58.25), (8,60.80,61.25), (8,64.59,65.19),
    (8,73.30,74.11), (8,86.16,86.91),
    (7,37.14,37.78), (7,48.74,49.19), (7,52.53,53.81),
    (6,2.,2.34), (6,6.82,8.12), (6,35.04,35.65),
    (6,43.33,43.56), (6,54.,54.32), (6,56.71,65.96), (6,66.59,67.48),
    (3,24.,25.5), (3,31.31,32.53), (3,39.27,39.77), (3,45.11,45.62),
    (2,6.51,6.82), (2,13.8,14.79), (2,20.2,20.47), (2,28.57,29.98),
    (2,40.13,41.80),
)

def shutter(b,q):
    if q==0:return 1
    if q>=2:
        # A regular row of samples can leave fine bands on high-contrast
        # oblique type. Follow the fastest moving headline through its ease.
        half=.5/(B*FPS)
        if 42.<b<43.92:
            speed=2099.*(out(b+half,42.,43.92)-out(b-half,42.,43.92))
            return max(4,min(16,ceil(speed*exposure(b)/1.35)))
        for a,d in ((58.64,60.68),(62.53,64.49)):
            if a<b<d:
                speed=1080.*1.04*(ease(b+half,a,d)-ease(b-half,a,d))
                return max(6,min(12,ceil(speed*exposure(b)/1.35)))
        for n,a,d in MASTER_BURSTS:
            if a<b<d:return n
    if 74.11<b<75.27:return 14 if q>=2 else 8
    if 47.11<b<48.74:return 12 if q>=2 else 7
    if 72.04<b<72.96:return 10 if q>=2 else 6
    if q>=2:
        for a,d in [(4.73,5.89),(9.63,10.66),(22.,23.37),(36.08,37.14),(70.66,71.19)]:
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
