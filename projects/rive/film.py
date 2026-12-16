"""A continuous 60 Hz composition. Instant times remain in native frame units."""
from motion import *
import opening,craft,connection,duet,performance,finale

def show(c,f):
    if f<744:craft.show(c,f)
    elif f<1036:connection.show(c,f)
    elif f<1391:duet.show(c,f)
    elif f<2073:performance.show(c,f)
    else:finale.show(c,f)

# The different motions need different shutter widths. Slow text stays sharp.
# Sharp turns and fast near edges get additional temporal samples only in flight.
# Intervals below are half-open. There are no frame-rate jumps or interpolations.
EXPOSURE=[
    (0,11,4,.34),(11,24,19,.28),(24,30,3,.25),(30,49,18,.26),(49,72,7,.3),
    (72,80,2,.25),(124,139,3,.3),(139,164,24,.23),(164,178,4,.25),
    (209,246,21,.23),(246,260,6,.26),(266,322,5,.23),(322,354,18,.27),
    (386,423,6,.29),(423,454,2,.28),(455,488,2,.23),(488,535,5,.34),
    (535,559,3,.25),(559,624,7,.23),(624,664,8,.27),(665,686,4,.24),
    (686,717,4,.32),(718,738,2,.29),(738,775,9,.29),(775,809,3,.22),
    (809,861,9,.26),(861,903,5,.24),(903,948,6,.3),(948,990,2,.27),
    (990,1027,4,.32),(1027,1037,2,.33),(1037,1065,11,.31),
    (1065,1117,1,0),(1117,1156,12,.29),(1196,1198,4,.26),(1198,1215,20,.216),(1215,1229,9,.31),
    (1229,1285,3,.28),(1285,1327,2,.28),(1327,1353,3,.26),
    (1353,1410,6,.28),(1410,1438,4,.3),(1438,1471,2,.26),
    (1471,1506,6,.35),(1506,1542,5,.36),(1542,1578,10,.36),
    (1578,1626,3,.27),(1626,1663,15,.29),(1663,1694,8,.29),
    (1694,1718,6,.25),(1718,1755,6,.25),(1755,1793,3,.32),
    (1793,1877,3,.27),(1877,1903,2,.28),(1903,1925,4,.26),
    (1952,1982,9,.29),(1988,2020,5,.28),(2020,2074,4,.32),
    (2074,2105,14,.32),(2105,2148,3,.29),(2148,2192,8,.28),
    (2192,2268,2,.26),(2268,2301,5,.33),(2301,2338,13,.29),
    (2338,2357,3,.25),(2362,2364,2,.27),(2364,2489,5,.24),(2491,2497,5,.25),
    (2497,2514,21,.236),(2514,2519,6,.24),(2519,2555,4,.28),
    (2555,2564,8,.23),(2564,2587,31,.23),(2587,2603,5,.27)
]
LATCH=(0,32,41,59,78,174,205,246,259,325,387,544,622,744,809,864,1036,1098,1194,
       1228,1391,1718,1754,1911,1921,1952,1998,2073,2295,2362,2491,2519,2603)
@memo(1800)
def edges(f):
    if f<1754:
        x,y,h,gap=performance.camera(f)
        v=replace(live(f),spread=gap)
    else:
        v,x,y,h=performance.played(f)
    return np.vstack([points(v,-1),points(v,1)])*(h/960)+np.array((x,y))
def adaptive(frame,n,w):
    """Keep the rapid rim below a projected 1.25 pixels per sample."""
    if not (1391<frame<1925 or 1998<frame<2073):return n,w
    if 1471<=frame<1718:w=.252
    if 1913<=frame<=1919 or 2001<=frame<=2009:return 28,.23
    a,b=edges(frame-w*.5),edges(frame+w*.5)
    speed=np.linalg.norm(a-b,axis=-1).max()
    floor=2
    if 1391<=frame<1431 or 1540<=frame<1578 or 1627<=frame<1668 or 1718<=frame<1755:floor=5
    if 1792<=frame<=1874 or 1902<=frame<=1924 or 1998<=frame<=2046:floor=4
    if speed<.4 and floor==2:return 1,0
    return max(floor,min(32,math.ceil(speed/1.25))),w
def gate(frame,mode='native'):
    if mode=='pin' or frame in LATCH:return 1,0
    for a,b,n,w in EXPOSURE:
        if a<=frame<b:
            n,w=adaptive(frame,n,w)
            if n==1:return 1,0
            if mode=='draft':return (1 if n<3 else 2 if n<6 else 3),w*.9
            if mode=='preview':return min(10,max(2,round(n*.62))),w
            if mode=='wide':return min(28,round(1.43*n)),w*1.14
            return n,w
    return 1,0
class Renderer:
    def __init__(self,height=1080,mode='native'):
        self.owner,self.canvas,self.rgba=sheet(height)
        self.mode=mode
        self.add=np.empty(self.rgba.shape,'uint16')
        self.img=np.empty_like(self.rgba)
        self.cv=cv()
    def still(self,f):
        self.canvas.save()
        show(self.canvas,f)
        self.canvas.restore()
        return self.rgba
    def exposed(self,frame):
        count,interval=gate(frame,self.mode)
        if count<=1:return self.still(frame)
        t0=frame-.5*interval
        amount=interval/count
        t=t0+.5*amount
        cv2=self.cv
        self.add[:]=self.still(t)
        for i in range(1,count):
            px=self.still(t+amount*i)
            cv2.add(self.add,px,dst=self.add,dtype=cv2.CV_16U)
        cv2.convertScaleAbs(self.add,dst=self.img,alpha=1/count)
        return self.img
