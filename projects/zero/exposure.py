"""Exposure plan for each independent 60 Hz position of the film.

The cut, selected word and numerals latch at integer frame indices. For
a held botanical layer during rapid moving UI, the first sample is the
true midpoint and only the foreground is exposed again. Everywhere else
the surface, shadows, depth gather and typography are fully resampled.
"""
from pathlib import Path
import math,sys,functools
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from motion import LENGTH,STILL,shutter
from boards import scene
from stage import Stage

H = True
M = False
# First and exclusive last frame, samples, temporal width in 60Hz frames,
# hold only slow botanical motion at its exact midpoint, integration curve.
# Foreground type uses regular display-referred antialias coverage.
# Bright high-contrast cutouts use a gentle light-linear weighting.
CUES=(
    (0,12,2,.34,M,1.58),
    (12,40,3,.342,M,1.68),
    (40,49,2,.318,M,1.42),
    (49,67,5,.345,H,1.),
    (115,154,5,.323,M,1.),
    (154,188,2,.354,M,1.47),
    (188,222,3,.367,M,1.42),
    (222,246,3,.336,M,1.),
    (285,337,3,.32,H,1.),
    (376,409,3,.25,H,1.),
    (431,465,3,.303,M,1.15),
    (465,482,2,.333,M,1.37),
    (508,552,2,.372,M,1.48),
    (552,596,3,.283,M,1.52),
    (645,656,2,.325,M,1.53),
    (656,692,3,.318,M,1.42),
    (692,702,2,.336,M,1.37),
    (750,792,3,.34,H,1.),
    (810,917,2,.346,M,1.42),
    (920,946,3,.308,H,1.),
    (966,990,3,.32,H,1.),
    (1130,1164,3,.324,H,1.),
    (1214,1247,3,.246,M,1.38),
    (1247,1267,2,.285,M,1.34),
    (1271,1288,2,.296,M,1.),
    (1288,1316,3,.305,M,1.),
    (1316,1317,5,.31,H,1.),
    (1317,1347,5,.252,H,1.39),
    (1347,1366,3,.325,H,1.),
    (1367,1416,3,.307,M,1.38),
    (1429,1490,2,.361,M,1.41),
    (1516,1563,2,.358,M,1.42),
    (1610,1638,3,.35,H,1.),
    (1654,1704,5,.291,H,1.),
    (1803,1844,3,.312,H,1.),
    (1859,1884,3,.261,M,1.27),
    (1896,1927,3,.343,H,1.),
    (1942,1962,2,.371,M,1.44),
    (1962,2007,3,.32,M,1.48),
    (2047,2069,2,.36,M,1.45),
    (2069,2098,3,.304,M,1.61),
    (2098,2114,2,.32,M,1.5),
    (2130,2186,2,.34,M,1.46),
    (2197,2245,2,.343,M,1.46),
    (2271,2284,2,.37,M,1.46),
    (2284,2324,3,.32,M,1.49),
    (2324,2338,2,.36,M,1.46),
    (2370,2395,2,.337,M,1.47),
    (2395,2441,3,.314,M,1.53),
    (2441,2470,2,.379,M,1.47),
    (2470,2515,2,.348,M,1.51),
    (2515,2542,3,.282,M,1.29),
    (2542,2557,3,.326,M,1.58),
    (2557,2583,5,.319,M,1.72),
    (2583,STILL,3,.335,M,1.67),
)
EDGES=(0,119,128,139,197,245,328,376,431,596,643,713,803,928,1009,1057,1077,
       1094,1192,1214,1274,1294,1316,1318,1321,1358,1416,1650,1710,1738,1796,1859,
       1884,2118,2353,2470,STILL)
assert all(0<=a<b<=LENGTH and (not lock or n%2==1) for a,b,n,w,lock,g in CUES)
assert all(i[1]<=j[0] for i,j in zip(CUES,CUES[1:]))

def capture(k,level='native'):
    if not 0<=k<LENGTH:raise ValueError(k)
    for a,b,count,w,held,power in CUES:
        if k<a:break
        if a<=k<b:
            if level=='single':break
            if level=='screening':
                if count<3:break
                if count==3 and not held:count=2
                else:count=3
                power=1.
            elif level=='sequence':
                count=min(3,count)
            elif level=='soft':power=1.
            elif level!='native':raise ValueError(level)
            offsets=shutter(k,count,w,EDGES)
            if held:offsets=sorted(offsets,key=lambda t:abs(t-k))
            return tuple(offsets),held,power
    return (float(k),),False,1.

@functools.lru_cache(maxsize=48)
def transfer(count,gamma):
    # 13 bits per term leave room in a uint16 accumulator. A lookup
    # avoids materializing a float32 RGB frame for every sub-exposure.
    quantum=8191.
    encoded=np.arange(256,dtype=np.float32)/255.
    forward=np.rint(encoded**gamma*quantum).astype(np.uint16)
    inverse=np.rint(np.minimum(np.arange(65536,dtype=np.float32)/(quantum*count),1.)**(1./gamma)*255.).astype(np.uint8)
    return forward,inverse

class Camera:
    def __init__(self,width=1920,quality=3,level='native',variant='A'):
        self.stage=Stage(width,quality,variant,cached=True)
        self.width=width
        self.height=self.stage.height
        self.level=level
        self.sum=None
        self.tmp=None
        self.exposures=0

    def close(self):
        self.stage.close()
        self.sum=None
        self.tmp=None

    def draw(self,k):
        views,held,power=capture(k,self.level)
        n=len(views)
        st=self.stage
        st.cursor_times=()
        st.surface_times=()
        st.foreground_times=()
        if n>1 and (
            69<=k<246 or 431<=k<596 or 810<=k<917 or
            1214<=k<1654 or 1859<=k<1884 or 1942<=k<STILL
        ):
            if not held:st.surface_times=views
            st.foreground_times=views
            st.cursor_times=views
            views=(float(k),)
            n=1
            light=False
        if held and n>1 and (285<=k<337 or 750<=k<1192 or 1610<=k<1855 or 1896<=k<1927):
            st.cursor_times=views
            views=(float(k),)
            n=1
        st.freeze_specimen=held and n>1
        self.exposures+=n
        bgra=st.buf
        if n>1 and self.sum is None:
            self.sum=np.empty_like(bgra,dtype=np.uint16)
            self.tmp=np.empty_like(self.sum)
        light=(n>1 and power!=1.)
        if light:forward,inverse=transfer(n,power)
        for i,t in enumerate(views):
            st.begin(t,k,n)
            scene(st)
            if n==1:return bgra
            if light:
                cv.LUT(bgra,forward,dst=self.sum if i==0 else self.tmp)
                if i:cv.add(self.sum,self.tmp,dst=self.sum)
            elif i==0:
                np.copyto(self.sum,bgra)
            else:
                cv.add(self.sum,bgra,dst=self.sum,dtype=cv.CV_16U)
        if light:
            # OpenCV 5 reads each 16-bit phase sum without converting the
            # index buffer to native-width Python integers on the host.
            cv.LUT(self.sum,inverse,dst=bgra)
        else:
            cv.convertScaleAbs(self.sum,dst=bgra,alpha=1./n)
        return bgra

def tally():
    import collections
    for level in ('native','sequence','screening'):
        total=0;calls=0;integrations=0
        counts=collections.Counter()
        for k in range(LENGTH):
            times,held,power=capture(k,level)
            assert all(-.49<t-k<.49 for t in times)
            n=len(times)
            counts[n]+=1
            total+=n
            if n>1 and power>1.:integrations+=1
            draws=1 if held else n
            if 1192<=k<=1316:draws*=2
            if not (235<=k<431 or k>=STILL):calls+=draws
        print(level,'vector passes',total,'surface passes ≤',calls,'nonlinear',integrations,counts)

if __name__=='__main__':tally()
