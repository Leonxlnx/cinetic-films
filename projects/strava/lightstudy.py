"""Trace sunlight through the rim onto the first point of the last ascent."""
from sequence import *
from crest import dry
from pilot_audit import pilot_track,projected
from render import clock_time
from alps import norm
def bodyPose(b,t):
    cam,angle=headroom(b)
    frequencyA=2.*pi*1.1*t
    roll=.46*sin(frequencyA)
    x=.55*sin(frequencyA*2.7+.3)+.19*sin(frequencyA*7.9)
    y=.51*sin(frequencyA*2.5+.72)+.22*sin(frequencyA*6.45)
    return replace(cam,bank=cam.bank+roll,target=tuple(np.array(cam.target)+[x,y,0.]))
def ray(cam,pt):
    p=cam.params()
    x,y=(np.asarray(pt)-[960.,540.])/[540.,-540.]
    return norm(np.asarray(p["forward"])*p["lens"]+np.asarray(p["rightAxis"])*x+np.asarray(p["upAxis"])*y)
def spot(cam,sun):
    p=cam.params()
    x=np.dot(sun,p['rightAxis'])
    y=np.dot(sun,p['upAxis'])
    z=np.dot(sun,p['forward'])
    return np.array([960.,540.])+np.array([540.*x,-540.*y])*p['lens']/z
def through(cam,sun):
    origin=np.asarray(cam.eye)
    z=np.array([3.2,-2.])
    t=(z-origin[2])/sun[2]
    joist=origin+t[:,None]*sun
    return np.linalg.norm(joist[:,:2],axis=1).max()
def fcam(i):
    t=clock_time(i)[0]
    return bodyPose(t/BEAT,t)
def guide():
    path=dry()
    path.use(7)
    track=pilot_track(path.route)
    start=clock_time(1909)[0]/BEAT
    aim,r=projected(path,track,start)
    return aim
def survey():
    aim=guide()
    print('First point',aim.round(1))
    for delta in [(.0,.0),(-75.,-133.),(22.,-92.),(-44.,-55.),(97.,-108.),(51.,134.)]:
        at=aim+delta
        sun=ray(fcam(1908),at)
        print('Spot',at.round(1),'sun',sun.round(4))
        for i in [1866,1883,1893,1901,1904,1907,1908]:
            cam=fcam(i)
            x,y=spot(cam,sun)
            r=through(cam,sun)
            print(f'{i} at {x:.0f},{y:.0f} radius {r:.1f} clearance {263.-r:.1f}')
if __name__=='__main__':survey()

