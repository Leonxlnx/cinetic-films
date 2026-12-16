"""Check the launch screenshot against the traveling camera apertures.

The position of the center panel changes as the camera moves from the
source list to the Mind Map chip. Check the right seam as it first appears.
The preview here is a typography study. It omits color, lens and hover FX.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from director import *
from math import *
from dataclasses import dataclass
@dataclass
class Study:
    z:float
    room:float
    power:float
    end:tuple
    click:tuple=(1072.,524.)
    def camera(self,t):
        def ride(a,b):return ease(t,a,b)
        a,b,c,e,f=(ride(lo,hi) for lo,hi in [(12.88,14.33),(14.20,15.87),(17.,18.43),(18.22,19.27),(20.73,21.98)])
        zoom=exp(mix(log(4.26),log(1.05),a))
        for d,k in [(self.z,b),(2.1,c),(4.27,e),(13.12,f)]:zoom=mix(zoom,d,k)
        x=mix(198.5,737.,a);y=mix(218.,376.,a)
        for X,Y,k in [(1063.5,520.,ride(14.08,15.55)),(1207.,518.,c),(1445.,self.room,ride(18.,19.17)),(1426.4305,560.,f)]:
            x=mix(x,X,k);y=mix(y,Y,k)
        pos=415.+(1.-a)**self.power*190.
        return zoom,x,y,pos
    def overlap(self):
        data=[]
        for i in range(4*535,4*619):
            f=i*.25;t=beat(f)
            z,x,y,a=self.camera(t)
            extent=min(a+812,x+960./z)-1246.
            if extent>0:data.append((f,round(extent*z,2)))
        return data
    def render(self,f):
        t=beat(f)
        z,x,y,j=self.camera(t)
        p,c=ui.page(1920,1080,.4,0xEDFAF8)
        c.translate(960,540)
        c.scale(z,z);c.translate(-x,-y)
        for u,w,draw in [(0,397,ui.sources),(j,812,launch.with_ideas),(1246,397,ui.studio)]:
            if u+w+18<x-960/z or u-18>x+960/z:continue
            ui.panel(c,u,0,w,990)
            g.xf(c,u,0)
            draw(c)
            if t>19 and draw==ui.studio:ui.saved(c)
            c.restore()
        if t>16.5:
            a,b=self.click if t<17. else self.end
            g.pointer(c,a,b,.21+.53/z,-17)
        data=ui.result(p)[:,:,:3][:,:,::-1]
        return cv.resize(data,(384,216),interpolation=cv.INTER_AREA)
A=Study(6.93,543.,1.,(1445.,567.))
B=Study(7.716,553.5,3.,(1289.,568.),(1078.,529.))
CANDIDATE=Study(7.662,555.5,2.52,(1498.,573.),(1098.,529.))
if __name__=='__main__':
    grid=[]
    for plan in [A,B,CANDIDATE]:
        area=plan.overlap()
        print('Right edge',len(area),'quarter-samples',max(area,key=lambda f:f[1]) if area else 0,flush=True)
        grid.append(np.vstack([plan.render(f) for f in (550,574,590,frame(16.583),frame(19.887))]))
    cv.imwrite(str(F/'clearance.png'),np.hstack(grid))
