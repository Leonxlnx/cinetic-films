"""Find a two-copy path that keeps each paper icon with the correct item.
One synchronous search on the control vertices. No image sequences.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,itertools
import numpy as np
from bookmark import position as paper_position,outline as rim_outline
from memory import HISTORY,location,docks
from ink import *
import memory
import pagecheck
from leaf import center_ribbon,project


def candidate_set():
    return (memory.CLOCK_PATH,*itertools.product(
        (1520,1630,1730,1810,1870,1930),(605,656,721,780,837,903,964,1012,1070),
        (955,1090,1210,1330,1440,1548),(901,963,1011,1048,1112,1176,1221)))


def bowed_set():
    return tuple(itertools.product(
        (1650,1710,1760,1800,1840,1890),(1110,1190,1270,1350,1430),
        (0,20,38,53),(.039,.071),(.345,.395,.439),(20,34,48)))


def projected_offsets(p,src,dst,controls,old):
    x,y=src.center
    goalx,goaly=dst.center
    sx,sy=memory.route((x,y),(goalx,goaly),old,p)
    a,b,kick,lo,hi,extra=controls.T
    z=.42
    k1,k2=1.58,2.4
    m=k2*z/(k1*(1-z)+k2*z)
    u=phase(p,0,.12)
    s=np.clip((p-lo)/(hi-lo),0.,1.)
    v=np.where(s<z,m*(s/z)**k1,1-(1-m)*((1-s)/(1-z))**k2)
    settle=spine(p,.49,.995,.42,1.4,1.55)
    y-=kick*math.sin(PI*u)**2
    x=memory.cubic(x,a,b,goalx,p)
    return (x-sx)[:,None],(mix(y,goaly,v)+extra*(v-settle)-sy)[:,None]


def bound(t,line,base,records):
    poses=list(pagecheck.motion(t))
    x0,x1,p,via,goal=poses[0]
    rim=rim_outline(x0,x1,p,via,goal,HISTORY)
    a,u,b,h=rim.extent()
    src,dst,p,via1,goal=poses[1]
    q,col,surface=location(src,dst,p,via1,-1,.88)
    if surface:
        pts,n=center_ribbon(q.w,q.h,29,3,surface["yaw"],surface["twist"],surface["rise"],
                               surface["wave"],surface["curl"],0,surface["phase0"])
        xy=project(pts,*q.center,surface["depth"]).reshape(-1,2)
        ap=2190/(2190-surface["depth"]-pts[:,:,2].reshape(-1))
    else:
        l,y,r,d=q.box
        xy=np.array([(l,y),(l,d),(r,y),(r,d)])
        ap=np.ones(4)
    bx,by,m,ang=paper_position(src,dst,p,via1,goal,-1)
    left=bx-m*mix(5.2,11,smooth(p,.56,.915))-3
    dY=m*mix(4.1,11,smooth(p,.28,.845))+3
    # Change in projected vertices is affine in the two intermediate points.
    c=3*(1-p)**2*p
    d=3*(1-p)*p*p
    if base.shape[1]==6:
        dx,dy=projected_offsets(p,src,dst,base,via1)
    else:
        dx=(c*base[:,0]+d*base[:,2])[:,None]
        dy=(c*base[:,1]+d*base[:,3])[:,None]
    X=xy[:,0]+dx*ap
    Y=xy[:,1]+dy*ap
    date_left=np.minimum(X.min(axis=1),left+dx[:,0]*ap[0])
    date_right=X.max(axis=1)
    date_top=np.minimum(Y.min(axis=1),by-dY+dy[:,0]*ap[0])
    date_low=np.maximum(Y.max(axis=1),by+dY+dy[:,0]*ap[0])
    xgap=date_left-b
    ygap=np.maximum(u-date_low,date_top-h)
    gap=np.maximum(xgap,ygap)
    records["clearance"]=np.minimum(records["clearance"],gap)
    records["bottom"]=np.maximum(records["bottom"],date_low)
    records["right"]=np.maximum(records["right"],date_right)
    if 923<=t<=953:
        records["into_row"]=np.minimum(records["into_row"],np.maximum(xgap,date_top-h))
    rise=(dx[:,0]+q.center[0])
    fall=(dy[:,0]+q.center[1])
    if len(line)>0:
        vx=rise-line[-1][0]
        vy=fall-line[-1][1]
        records["speed"]=np.maximum(records["speed"],np.hypot(vx,vy))
    line.append((rise,fall))


def solve(bowed=False):
    rows=bowed_set() if bowed else candidate_set()
    routes=np.asarray(rows,dtype=np.float32)
    count=len(rows)
    records=dict(clearance=np.full(count,2500.),bottom=np.zeros(count),right=np.zeros(count),speed=np.zeros(count),into_row=np.full(count,2500.))
    line=[]
    for f in range(887,973):
        if not (f%24):guard.budget(ROOT,10)
        bound(f,line,routes if bowed else routes-routes[0,:],records)
    loss=np.maximum(0,16-records["clearance"])**2*1.72
    loss+=np.maximum(0,27-records["into_row"])**2*.65
    loss+=np.maximum(0,records["bottom"]-1020)**2*1.05
    loss+=np.maximum(0,records["right"]-1820)**2*.95
    loss+=np.maximum(0,records["speed"]-34)**2*6.2
    loss+=np.maximum(0,records["bottom"]-991)*.27
    loss+=records["speed"]*.96
    def output(k):
        return dict(path=rows[k],score=round(float(loss[k]),3),**{x:round(float(u[k]),2) for x,u in records.items()})
    order=list(map(int,np.argsort(loss)))
    peaks=[output(0)]+[output(i) for i in order[:12]]
    print("path search",count,"best",peaks[1],"old",peaks[0],flush=True)
    (ROOT/"review"/("bows.json" if bowed else "routes.json")).write_text(json.dumps(peaks,indent=2),"utf8")
    return peaks[1]["path"]


def test():
    from proofplates import compact
    old=(1655,566,1120,949)
    memory.CLOCK_PATH=old
    pagecheck.VIA=(memory.SITE_PATH,old)
    bowed='bow' in sys.argv
    title='bows' if bowed else 'routes'
    path=solve(bowed)
    memory.CLOCK_PATH=path
    pagecheck.VIA=(memory.SITE_PATH,path)
    pagecheck.measure()
    def trial(c,t,mode):
        memory.CLOCK_PATH=old if mode=="old" else path
        return memory.memory(c,t,"off" if mode=="old" else mode)
    compact(title,["old","edge","band"],[890,901,910,916,922,929,939,954],
            trial,(78,385,1856,1068),228,focus=[910,922,929])
    compact("bind-"+title,["edge","band"],[878,891,906,921,937,945],
            trial,(0,0,1920,1080),296)


if __name__=="__main__":
    test()
