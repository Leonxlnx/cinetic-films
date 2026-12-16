"""Keyframes of the final crane above the Stelvio pass.
Coordinates are metres relative to UTM 612000 E, 5154000 N, 0 m.
"""
from prep import np,gaussian_filter1d
from scipy.interpolate import CubicSpline,PchipInterpolator
from alps import Camera
# b, eye, aim, vertical focal angle, roll, projected width
CUSTOM = [
 [70.,-244.,-136.,2872.,  -85.,132.,2608., 37.2,-11.,10.3],
 [71.3,-289.,-233.,2953., -170.,50.,2649., 37., -8.,10.3],
 [72.7,-348.,-336.,3053., -166.,79.,2677., 35., -6.,10.25],
 [74.4,-482.,-427.,3130., -183.,55.,2729., 35., -4.,10.2],
 [76.6,-815.,-556.,3270., -202.,45.,2775., 37., -1.,10.6],
 [78.1,-998.,-613.,3378., -204.,106.,2791.,39., -1.6,11.],
 [80.3,-1146.,-675.,3390.,-206.,212.,2804.,39., -3.1,11.36],
 [82.2,-1298.,-707.,3377.,-199.,249.,2802.,38.,-3.85,11.9],
 [90.,-1546.,-580.,3331., -182.,316.,2821.,37., -5.,12.3]
]
SWEEP = [
 [70.,  34.,-156.,2917.,-138.,153.,2586.,36.,-11.,10.3],
 [71.6,-47.,-231.,2959.,-235., 94.,2607.,34., -9., 9.9],
 [73.3,-188.,-277.,3013.,-249., 56.,2635.,33.,-4., 9.6],
 [74.6,-356.,-335.,3108.,-243., 37.,2669.,34.,1., 9.8],
 [76.3,-668.,-439.,3230.,-225., 51.,2722.,36.,4.,10.5],
 [78.4,-1006.,-556.,3320.,-206.,124.,2783.,39.,0.,11.1],
 [80.8,-1230.,-649.,3380.,-202.,230.,2814.,38.,-3.,11.6],
 [83.7,-1350.,-679.,3394.,-198.,282.,2836.,37.,-4.,12.1],
 [90.,-1546.,-626.,3348.,-180.,333.,2839.,37.,-5.,12.3]
]
class Crane:
    def __init__(self,keys=SWEEP):
        pts=np.asarray(keys)
        self.spline=CubicSpline(pts[:,0],pts[:,1:],bc_type='natural')
    def at(self,b,d):
        p=self.spline(b)
        return Camera(tuple(p[:3]),tuple(p[3:6]),p[6],p[7],width=p[8],distance=d)
class RoadTime:
    """Let the line decelerate through the hairpins. Retain the edit anchors."""
    def __init__(self,track,curve):
        self.base=curve
        path=track[:,:2]
        tang=np.gradient(gaussian_filter1d(path,3.,axis=0),axis=0)
        theta=np.unwrap(np.arctan2(tang[:,1],tang[:,0]))
        k=gaussian_filter1d(abs(np.gradient(theta)),10.)
        weight=1.+1.78*np.clip((k-.005)/.07,0.,1.)**.87
        intervals=[17400,18835,20011,21108,21980,22640,24650]
        canon=np.arange(24651,dtype=float)
        for start,end in zip(intervals[:-1],intervals[1:]):
            seg=weight[start:end+1].copy()
            t=np.minimum(np.arange(len(seg)),np.arange(len(seg))[::-1])
            blend=np.minimum(1.,t/64.)
            seg=1.+(seg/np.average(seg,weights=blend)-1.)*blend
            time=np.cumsum(seg)
            time=(time-time[0])/(time[-1]-time[0])
            canon[start:end+1]=start+(end-start)*time
        self.invert=PchipInterpolator(canon,np.arange(len(canon)))
    def __call__(self,b):
        return self.invert(self.base(b))

