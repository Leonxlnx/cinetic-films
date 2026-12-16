"""The active edge splits into its three physical pairs of color channels."""
from space import *
from math import *
LEFT=627.696
RIGHT=857.
SPAN=RIGHT-LEFT
def pulse(t,c,w):return exp(-((t-c)/w)**2)
def shape(t):
    click=ease(t,27.428,28.126)
    sweep=ease(t,27.93,29.845)
    back=ease(t,29.79,30.94)
    peak=soft(t,27.81,28.43)*soft(t,30.612,29.817)
    fan=soft(t,28.16,28.9)*soft(t,30.36,29.43)
    cX=mix(506.7,617.6,ease(t,27.44,27.944))
    cX=mix(cX,629.4,ease(t,27.936,28.15))
    cX=mix(cX,748.6,sweep)
    cX=mix(cX,708.,back)
    z=mix(6.97,36.,click)
    z=mix(z,8.85,ease(t,28.05,29.546))
    z=mix(z,2.63,ease(t,29.47,30.86))
    angle=peak*(.271*cos((t-28.68)*3.11)-.065)
    depth=peak*(.25+.095*sin(t*5.7))
    twist=peak*(7.2*sin((t-28.56)*2.8))
    return cX,z,angle,depth,twist,peak,fan
def scope(t):
    return soft(t,29.046,29.665)*soft(t,30.366,30.044)
def generation(t,panorama=True):
    if not panorama:return shape(t)
    cx,z,angle,depth,twist,peak,fan=shape(t)
    broad=scope(t)
    face=soft(t,29.046,29.665)
    # Bring the three ends into one readable image, then let the camera
    # land on the unmodified graph before the light changes.
    cx=mix(cx,749.,broad)
    z=mix(z,2.63,ease(t,29.274,30.479))
    z=mix(z,5.94,broad)
    angle*=1.-.938*face
    depth*=1.-.891*face
    fan=max(fan,.968*broad)
    return cx,z,angle,depth,twist,peak,fan

