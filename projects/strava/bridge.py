"""The contact point and the real road share one camera ray.
Map the visible portion of a circular aperture onto a tight off-axis frustum.
All glass coordinates are unscaled display points, film points use the native gate.
"""
from prep import ROOT,C,np
from dataclasses import dataclass
SIZE=np.array([400.,864.])
GATE=np.array([1920.,1080.])
RATE=np.array([1536.,-864.])
CENTRE=SIZE*.5
TARGET=np.array([363.,758.])
def smooth(x,a,b):
    v=max(.0,min(1.,(x-a)/(b-a)))
    return v*v*(3.-2.*v)
def unproject(pose,pixel):
    delta=np.asarray(pixel)-pose.focus
    turn=pose.turn()
    A=turn[:2,:2]+np.outer(delta/pose.focal,turn[2,:2])
    return np.array(pose.anchor)[:2]+np.linalg.solve(A,delta/pose.zoom)
def to_local(projection,zoom=1.):
    return CENTRE+(projection-.5*GATE)*.8/zoom
def to_uv(point,zoom=1.):
    return .5+(point-CENTRE)*zoom/RATE
@dataclass
class Aperture:
    shift:tuple=(0.,0.)
    crop:tuple=(0.,0.,1.)
    def sample(self,point,appZoom=1.):
        x,y,z=self.crop
        return .5+(to_uv(np.asarray(point)+self.shift,appZoom)-[.5+x,.5+y])*z
def support(t):
    # Include the 1.6 pt soft edge of the opening and the minification kernel.
    r=max(3.,t*1024.+1.45)
    return np.maximum(TARGET-r,0.),np.minimum(TARGET+r,SIZE)
def aperture(pose,projection,opening,appZoom=1.,mode=3):
    if mode==0 or opening>=.9999:return Aperture()
    pilot=to_local(projection,appZoom)
    lo,hi=support(opening)
    if mode==1:
        shift=(pilot-TARGET)*(1.-smooth(opening,.095,.64))
    elif mode==2:
        desired=unproject(pose,[1030.,550.])
        shift=(pilot-desired)*(1.-smooth(opening,.04,.733))
    else:
        desired=unproject(pose,[1030.+36.*opening,550.+58.*opening])
        shift=(pilot-desired)*(1.-smooth(opening,.154,.734))
    # Keep the source terrain inside the portrait boundary as the gate opens.
    limit=.5*np.abs(RATE)/appZoom
    shift=np.maximum(CENTRE-limit-lo,np.minimum(CENTRE+limit-hi,shift))
    center=.5*(lo+hi)+shift
    span=(hi-lo)*appZoom/np.abs(RATE)
    # Fit the revealed aperture. Sampling more finely than one film pixel
    # per displayed pixel at the centre avoids a soft first frame on Play.
    scale=min(max(1.,pose.zoom*.8/appZoom*1.03),1./max(span))
    block=to_uv(center,appZoom)-.5
    return Aperture(tuple(shift),(*block,scale))
def quantify():
    from crest import dry
    from sequence import deviceCut,BEAT,FPS
    from render import clock_time
    from pilot_audit import pilot_track
    e=dry()
    e.use(7)
    track=pilot_track(e.route)
    report=[]
    for mode in range(4):
        rows=[]
        for i in range(985,1034):
            t=clock_time(i)[0]
            b=t/BEAT
            pose,scene,touch,expand,open_,zoom,dot=deviceCut(b)
            cam=e.camera(b)
            d=cam.distance
            a=2*int(d*.5)
            p=track[a]*(1.-.5*(d-a))+track[a+2]*.5*(d-a)
            p[2]+=max(.29,.00022*np.linalg.norm(p-cam.eye))
            uv=cam.project(p)
            app=aperture(pose,uv,open_,zoom,mode)
            pilot=to_local(uv,zoom)
            at=pilot-app.shift
            physical=pose.project([*at,0.])
            gap=np.linalg.norm(at-TARGET)-open_*1024.+2.
            lo,hi=support(open_)
            raw=np.stack([app.sample(lo,zoom),app.sample(hi,zoom)])
            tol=float(min(raw.min(),1.-raw.max()))
            if tol<-.00001:raise ValueError((mode,i,tol,raw))
            anchor=app.sample(at,zoom)
            x,y,z=app.crop
            orig=uv/GATE
            xx=np.array([orig[0],1.-orig[1]])
            a0=.5+(xx-[.5+x,.5+y])*z
            if np.linalg.norm(anchor-a0)>1.e-6:raise AssertionError((anchor,a0))
            rows.append([i,b,open_,*physical,gap,*app.shift,x,y,z,tol])
        a=np.array(rows)
        report.extend([[mode,*r] for r in a])
        visible=a[a[:,5]<0.]
        speeds=np.linalg.norm(np.diff(visible[:,3:5],axis=0),axis=1)
        print(mode,'on screen',int(visible[0,0]),'at',np.round(visible[0,3:5]).astype(int),
              'max speed',round(float(speeds.max()),1),'x',np.rint([visible[:,3].min(),visible[:,3].max()]).astype(int),
              'y',np.rint([visible[:,4].min(),visible[:,4].max()]).astype(int))
        if mode==3:
            for i,b,step,x,y,d,sx,sy,cx,cy,z,tol in a[::3]:
                print(f'{int(i)}  {b:.3f} {step:.3f}  {x:4.0f},{y:4.0f}  zoom {z:.2f}× offset {sx:4.0f},{sy:4.0f}   crop {cx:.3f},{cy:.3f}')
    np.savetxt(ROOT/'review'/'bridge-targets.csv',np.asarray(report),delimiter=',',fmt='%.6f',
        header='mode,frame,beat,opening,x,y,aperture_gap,shift_x,shift_y,crop_x,crop_y,zoom,margin',comments='')
if __name__=='__main__':quantify()

