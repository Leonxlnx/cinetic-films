"""An edit clock, the desktop clock and the cursor share the same control events."""
from desktop import *
from ephemeris import position
from dataclasses import dataclass
from scipy.interpolate import PchipInterpolator
FPS=60
CONTACT=25.
# 13:40:43 CDT rounded to the closest 60 Hz frame after the 100× click.
SECOND_CONTACT=1798
LAST_BEAD=SECOND_CONTACT/FPS-CONTACT
SHOW=534
YEAR1=622
YEAR2=660
HIDE=679
UP=(930,960)
NORMAL=1865
DOWN=(2068,2083,2098,2113,2128)
RETURNS=1980
CONTROLS=((UP[0],10),(UP[1],100),(NORMAL,1),*zip(DOWN,(0,-1,-10,-100,-1000)))
CLICKS=(SHOW,YEAR1,YEAR2,*UP,*DOWN)
def clock_value(f):
    seconds=17*60+15.-8.5
    k=0
    warp=1
    for frame,rate in CONTROLS:
        if f<frame:break
        seconds+=(frame-k)*warp/FPS
        warp=rate
        k=frame
    return seconds+(f-k)*warp/FPS,warp
def track(*rows,log=None):
    v=np.array(rows,'float64')
    if log is not None:v[:,log+1]=np.log(v[:,log+1])
    curve=PchipInterpolator(v[:,0],v[:,1:],axis=0)
    def sample(t):
        result=curve(min(v[-1,0],max(v[0,0],t)))
        if log is not None:result[log]=exp(result[log])
        return tuple(float(x)for x in result)
    return sample
PFWD=(FORWARD[0]-10.,FORWARD[1]+9.)
PREV=(REWIND[0]-6.,REWIND[1]+9.)
pointer_a=track(
    (7.2,1107.,321.),(7.7,1009.,393.),(8.13,765.,493.),(8.39,164.,429.),(8.66,*ARROW),
    (8.95,*ARROW),(9.46,177.,437.),(9.92,303.,363.),(10.21,*YEAR),(11.09,*YEAR),
    (11.52,463.,402.),(11.91,998.,782.),(12.15,1367.,909.),(12.47,1416.,917.),
    (12.95,1240.,817.),(13.71,1238.,811.),(14.20,1385.,909.),(14.58,*PFWD),
    (16.15,*PFWD),(16.6,1530.,1060.))
pointer_b=track((32.8,*PFWD),(33.47,1469.,992.),(33.83,1345.,984.),(34.15,*PREV),
    (35.52,*PREV),(35.9,1232.,1063.))
# Each point gives the physical position at the centre of the composition,
# image magnification, horizontal aim, vertical aim and roll in degrees.
eye_a=track(
    (7.00,1087,536,1.43,11.,4.,-4.1),(7.52,963,528,.893,6.,-1.,-2.7),
    (7.94,771,532,.904,-1.,-.1,-.28),(8.64,253,476,2.52,-16.,4.,1.4),
    (8.99,244,463,2.83,-16.,4.7,1.17),(9.67,605,286,1.914,-3.,-4.,-.98),
    (9.94,547,267,2.01,-.4,-5.,-.78),(10.435,421,275,3.535,13.,-2.7,.24),
    (10.91,390,274,3.79,11.,-2.21,.15),(11.046,396,277,3.78,10.,-1.6,.02),
    (11.54,1150.,534,1.024,-4.,.12,-.91),(12.13,1152.,542,1.003,-1.,-.51,-.37),
    (12.45,1092.,540,1.143,-.1,-.33,-.28),
    (12.96,958,532,1.84,1.,2.,.18),(13.38,981,550,1.69,3.,2.8,.48),
    (14.11,936,730,.945,-1.,-1.,.0),(14.63,955,774,.955,-4.,-1.6,-.67),
    (15.22,1418,975,3.786,-18.,-7.,-1.57),(15.52,1446,998,4.379,-17.,-6.,-.98),
    (15.96,1483,1014,5.439,-9.,-3.,-.36),(16.12,1493,1019,6.195,-6.,-2.,-.11),
    (16.52,1494,1020,28.6,-1.,-.2,.0),log=2)
eye_b=track(
    (32.90,960.,549.,.785,0.,0.,.0),(33.11,961.,549.,.786,0.,0.,.0),
    (33.46,985.,613.,.908,-3.1,-2.5,-.51),(33.90,1129.,846.,1.334,-.72,-6.,-1.16),
    (34.29,1368.,965.,2.35,8.3,-4.,1.32),(34.83,1387.,972.,2.807,11.1,-3.6,1.81),
    (35.46,1395.,984.,3.036,7.3,-1.23,.54),(35.726,1379.,987.,3.141,4.7,-1.,.17),
    (36.01,1268.,1018.,8.88,.97,-.21,.0),(36.28,1266.,1020.,14.1,.2,.0,.0),log=2)
@dataclass
class Screen:
    time:float
    def __post_init__(self):
        f=self.time*60
        k=floor(f+.5)
        self.frame=k
        self.late=k>=RETURNS
        self.camera=(eye_b if self.late else eye_a)(self.time)
        p0=(pointer_b if self.late else pointer_a)(self.time)
        self.tap=max(g.pulse(f,k+.56,3.02) for k in CLICKS)
        self.pointer=(*p0,1.-.139*self.tap)
        self.open=int(SHOW<=k<HIDE)
        self.year=2026-int(k>=YEAR1)-int(k>=YEAR2)
        sim,self.rate=clock_value(k)
        dt=floor(sim+1.e-5)+13*3600
        self.clock=(self.year,dt//3600,dt//60%60,dt%60)
        self.body=position(self.year,clock_value(f)[0])
        x,y,r,d,alt,az=self.body
        self.sun=(x,y,r,d/FOV*540.)
        self.hint=0 if 508<=k<548 else 1 if 861<=k<991 else 2 if 2040<=k else -1
    def uniforms(self):
        x,y,z,yaw,pitch,roll=self.camera
        return dict(mount=(x,y,z),rotation=tuple(radians(v)for v in (yaw,pitch,roll)),
          stamp=self.clock,lunar=self.sun,arrow=self.pointer,rate=self.rate,isOpen=self.open,
          hover=self.hint,button=self.tap,returning=int(self.late))
if __name__=='__main__':
    for k in (450,SHOW,YEAR1,YEAR2,HIDE,*UP,1500,1798,NORMAL,RETURNS,*DOWN):
        w=Screen(k/FPS)
        print(k,w.clock,w.rate,tuple(round(x,4)for x in w.body))

