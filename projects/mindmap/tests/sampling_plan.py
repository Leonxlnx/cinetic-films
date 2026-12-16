"""Forecast native inter-sample gaps at the contours crossed by the camera.

Each entry refers to an actual edge or to a clearly labeled UI bounding
rectangle. We project the same local point at the beginning and end of the
shutter. This predicts how many screen pixels a contour covers between time
samples. Use decoded image tests for the final judgment. This test never
opens a GL context.
"""
from pathlib import Path
import math,sys,time,json
sys.path.insert(0,str(Path(__file__).parents[1]))
import camera as body
from space import *
from math import *
from viewport import B as launch
import optics,triad

def title_points():
    upright=body.plate('yellow',885,.009,92,8)
    contours,_=cv.findContours(np.uint8(upright>127),cv.RETR_LIST,cv.CHAIN_APPROX_NONE)
    paths=[]
    for c in contours:
        p=c.reshape(-1,2).astype('f')
        if len(p)<13:continue
        p=(p+.5-np.float32([1424,584]))/1.615
        v=np.roll(p,-7,axis=0)-np.roll(p,7,axis=0)
        v/=np.maximum(.05,np.sqrt(np.sum(v*v,axis=1,keepdims=True)))
        paths.append(np.concatenate([p,v],axis=1)[::4])
    return np.vstack(paths)
def segments(paths):
    all=[]
    for i,coords in enumerate(paths):
        for a,b in zip(coords,coords[1:]):
            a=np.float32(a);b=np.float32(b)
            t=np.linspace(0.,1.,40).astype('f')[:,None]
            d=b-a;v=d/max(.01,float(np.linalg.norm(d)))
            all.append(np.column_stack([a+t*d,v+np.zeros_like(t),t*0+i]))
    return np.vstack(all)
def viewport(x,y,w,h):
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)]
def lens(t,p):
    # The moving type has reached its simple two-channel offset by b2.695.
    inv,z,roll,tilt=optics.camera(t)
    cx,cy=inv(0.,0.)
    x=(p[:,0]-cx-.34)*z
    y=(p[:,1]-cy-2.)*z*cos(tilt)
    den=1.-x*tilt/3220.-y*tilt/1900.
    invz=1./np.maximum(den,.025)
    u=invz*(x*cos(roll)-y*sin(roll));v=invz*(x*sin(roll)+y*cos(roll))
    return np.stack((u,v),axis=1)
def answer(t,p):
    arrive=ease(t,46.64,48.091)
    start=ease(t,47.635,48.575)
    punch=exp(-((t-48.033)/.207)**2)
    z=exp(mix(log(24.),log(.964),arrive))*(1.-.058*punch+.052*start)
    angle=sin((t-47.83)*3.11)*.047*soft(t,47.704,48.206)
    xy=p[:,:2]-np.float32([126.,-24.])*(1.-ease(t,47.265,47.958))
    x=xy[:,0]*z;y=xy[:,1]*z
    return np.stack((x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle)),axis=1)
def windows(t,p):
    z,cx,cy,origin=launch.camera(t)
    x=p[:,0]-cx+(origin-415.)*(p[:,4]<5)
    y=p[:,1]-cy
    return np.stack((x*z,y*z),axis=1)
def mapview(t,p):
    a=ease(t,22.46,24.81)
    b=ease(t,25.57,27.21)
    e=ease(t,30.87,32.53)
    f=ease(t,32.72,33.78)
    base=mix(6.97,2.09,a)
    z=mix(base,6.97,b)
    track=mix(0.,max(25.,min(279.,867./base-118.)),soft(t,22.13,22.871))
    where=mix((612.696-track)*base,(612.696-506.7)*6.97,b)
    cx=612.696-where/z;cy=0.
    if 27.44<=t<=30.94:cx,z=triad.generation(t)[:2]
    elif t>30.94:
        z=mix(mix(2.63,2.75,e),8.48,f)
        cx=mix(mix(708.,708.7,e),929.424,f);cy=mix(-.6*e,-119.,f)
    return (p[:,:2]-np.float32([cx,cy]))*z
def hinges(t):
    opened=ease(t,55.836,56.926);travel=ease(t,56.424,58.994);shut=ease(t,57.038,58.818)
    expansion=exp(-((t-56.915)/.52)**2)
    flex=ease(t,55.809,56.863);pivot=ease(t,56.882,58.877)
    omega=4.64*(t-56.18);settle=1.-shut
    angle=(.535*opened*cos(omega*.725)+.564*sin(pi*travel))*settle
    bend=flex*settle*(.38+1.236*sin(omega))
    lean=flex*settle*(.13+.47*cos(omega))
    width=mix(108.,735.,opened)*(1.04-.043*opened+.09*expansion)
    scale=mix(mix(210.,width,opened),29.25,shut)
    x=-327.*pivot-290.*sin(pi*pivot);y=133.*pivot-190.*sin(pi*pivot)
    pts=[]
    for k in range(4):
        phase=k%2-.5
        a=k-1.5
        depth=(phase*bend+a*lean)*.48
        amount=scale/(1.-depth*.275)
        h=mix(1.4,1.39167-.00834*(k%2),flex)
        b=(.00833-phase*.3083)*flex+.36*depth
        for sign in (-1.,1.):
            dx=a*amount;dy=(b+sign*h)*amount
            pts.append([x+dx*cos(angle)-dy*sin(angle),y+dy*cos(angle)+dx*sin(angle)])
    return np.float32(pts)
def folded(t,p):
    points=hinges(t)
    a=p[:,0].astype(int)
    b=p[:,1].astype(int)
    return points[a]+(points[b]-points[a])*p[:,2:3]
def fold_path():
    samples=[]
    for a,b in ([(i,i+1) for i in (0,2,4,6)]+[(i,i+2) for i in range(6)]):
        for x in np.linspace(0.,1.,65):samples.append([a,b,x])
    return np.float32(samples)
def inspect(file,view,points,a,b):
    if view==folded:
        next_point=points+np.float32([0.,0.,.07])
    else:
        next_point=points.copy()
        next_point[:,:2]+=points[:,2:4]
    data=[]
    for f in range(frame(a),frame(b)+1):
        n,w=body.exposure(f)
        t=beat(f)
        start=view(beat(f-w*.5),points)
        end=view(beat(f+w*.5),points)
        pos=view(t,points)
        vis=(abs(pos[:,0])<964.)&(abs(pos[:,1])<544.)
        if not np.any(vis):continue
        tangent=view(t,next_point)-pos
        path=end-start
        speed=np.abs(tangent[:,0]*path[:,1]-tangent[:,1]*path[:,0])
        distance=speed/np.maximum(np.linalg.norm(tangent,axis=1),.01)
        distance[~vis]=0.
        i=int(np.argmax(distance));cover=float(distance[i])
        if cover<.25:continue
        data.append(dict(frame=f,samples=n,distance=round(cover,2),gap=round(cover/n,3),
                         origin=[round(float(v),1) for v in pos[i]]))
    if data:
        print(file,'largest intervals',[(a['frame'],a['gap'],a['distance']) for a in sorted(data,key=lambda d:-d['gap'])[:4]],flush=True)
    return data
def forecast():
    labels=segments([
      viewport(947,502,233,36),viewport(461,242,230,62),
      viewport(462,347,624,64),viewport(415,0,812,940),
      viewport(464,417,323,32),viewport(13,116,369,225),
      viewport(1308,550,180,22),viewport(1262,435,352,82)])
    tree=segments([viewport(-111.664,-37,223.328,74),viewport(385.,-37.,201.696,74.),
      [(608.396,5.7),(617.696,0.),(608.396,-5.7)],
      viewport(413.,-17.,145.,32.),viewport(874.,-135.,111.,32.),
      viewport(864.,-156.,130.848,74.),viewport(385.,-156.,142.,74.),
      viewport(864.,-37.,113.472,74.)])
    title=title_points()
    hinge=fold_path()
    report={}
    for title,fn,anchors,a,b in (
      ('first o',lens,title,2.71,3.54),('the return',answer,title,46.99,48.04),
      ('launch boxes',windows,labels,12.95,16.22),('saved map',windows,labels,19.27,21.98),
      ('root',mapview,tree,22.69,24.814),('arrow',mapview,tree,25.57,27.87),
      ('reveal',mapview,tree,30.278,30.889),('leaf',mapview,tree,32.77,33.78),
      ('hinges',folded,hinge,55.94,58.94)):
        report[title]=inspect(title,fn,anchors,a,b)
    return report
if __name__=='__main__':
    t0=time.process_time()
    data=forecast()
    (C/'sampling.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print('CPU seconds',round(time.process_time()-t0,3))
