"""Adaptive temporal sampling, in exposure angles at 60 fps.

The integer-frame edit remains the master. Only the optics and the subject
are exposed over the shutter interval. Type is the center exposure. A live
selection stays legible while speculars and rapidly moving geometry integrate.
"""
from math import floor
from bisect import bisect_right

# Beat, fully sampled angle, temporal samples for a high resolution plate.
PROFILE=[
    (0.,74.,2),(3.4,88.,3),(4.,115.,3),(7.41,128.,5),(9.83,91.,3),
    (11.72,119.,5),(12.48,128.,7),(13.65,79.,3),(14.,54.,2),(16.52,42.,2),
    (17.75,0.,1),(19.82,57.,3),(20.02,82.,5),(20.69,0.,1),
    (21.34,68.,5),(21.54,78.,9),(21.87,69.,4),(22.,106.,5),
    (23.37,103.,3),(25.91,0.,1),(29.27,96.,4),(29.89,124.,7),
    (31.46,63.,3),(32.,88.,3),(32.87,119.,5),(33.79,129.,7),
    (35.56,117.,5),(36.16,89.,3),(39.58,112.,5),(41.97,93.,3),
    (44.27,122.,5),(46.57,132.,7),(48.04,111.,5),(52.79,119.,5),
    (54.96,97.,3),(60.7,106.,4),(61.51,133.,7),(63.19,87.,3),
    (64.75,67.,2),(70.07,102.,5),(71.79,91.,3),(72.,97.,3),
    (74.09,93.,4),(75.58,71.,2),(76.35,0.,1),(77.31,116.,5),
    (77.61,128.,9),(77.98,112.,5),(78.21,52.,2),(78.89,85.,3),
    (80.56,53.,2),(81.42,0.,1)
]
BEATS=[row[0] for row in PROFILE]

def plan(b,limit,fps=60,width=1920):
    _,degrees,ideal=PROFILE[max(0,bisect_right(BEATS,b)-1)]
    samples=min(limit,ideal)
    if samples<=1:return [(0.,1.)]
    if 21.43<=b<=21.88:
        # A camera push over sharp, persistent letterforms needs closer
        # sampling than the moving highlights. Keep positions near a pixel.
        degrees=46.
        ideal=samples=max(samples,round(width*.021))
    span=(degrees/360.)*max(.5,samples/ideal)/fps
    weights=[.8 if samples>3 and j in (0,samples-1) else 1. for j in range(samples)]
    total=sum(weights)
    return [(((i+.5)/samples-.5)*span,weights[i]/total) for i in range(samples)]

if __name__=='__main__':
    for limit in [1,2,3,5,7,9]:
        v=[len(plan(i*117./3600.,limit)) for i in range(2646)]
        print(limit,sum(v),round(sum(v)/2646.,3))
