"""Protect the distance between a moving copy and the paper icon it implies.
Inspect the left edge, the graph of both center lines, and the closest approaches.
No movie writer. The geometric test samples quarter positions, without pixels.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json
import numpy as np
from bookmark import position
import memory
from memory import HISTORY,transfer,docks
from ink import *
from leaf import center_ribbon,project
from proofplates import compact


MOVES=((870,953,.46,2.34,2.85),(887,972,.50,2.63,2.45))
VIA=(memory.SITE_PATH,memory.CLOCK_PATH)


def motion(t):
    x=docks()
    for j in (0,1):
        src=x[j*2]
        dst=x[j*2+1]
        q=spine(t,*MOVES[j])
        how=VIA[j]
        goal=(*HISTORY.point(27,107+38*j),HISTORY.k)
        yield src,dst,q,how,goal


def envelope(t,c):
    stats={}
    def wrap(j):
        def capture(_,q,col,*args,**data):
            # A conservative test. Include the negative space and sidebearings.
            sheet,n=center_ribbon(q.w,q.h,83,9,data["yaw"],data["twist"],data["rise"],
                                 data["wave"],data["curl"],0,data["phase0"])
            xy=project(sheet,*q.center,data["depth"]).reshape(-1,2)
            stats[j]=xy
        return capture
    for j,(src,dst,p,via,goal) in enumerate(motion(t)):
        memory.leaf=wrap(j)
        transfer(c,src,dst,p,via,1 if j==0 else -1,1 if j==0 else .88)
        if j not in stats:
            q=src if p<.5 else dst
            l,u,r,d=q.box
            x,y=np.meshgrid(np.linspace(l,r,83),np.linspace(u,d,9))
            stats[j]=np.stack((x,y),axis=-1).reshape(-1,2)
    return stats


def measure():
    no=skia.Canvas(W,H)
    previous=memory.leaf
    best={}
    graph=[[],[]]
    try:
        for i in range(869*4,972*4+1):
            t=i/4
            occupied=envelope(t,no)
            for k,(src,dst,p,via,goal) in enumerate(motion(t)):
                x,y,w,angle=position(src,dst,p,via,goal,1 if k==0 else -1)
                # The moving trace begins on the left border of a page outline.
                l=x+mix(-5.3,-11,smooth(p,.55,.72))*w
                r=x+mix(-5.1,11,smooth(p,.26,.68))*w
                u=y-mix(4.1,11,smooth(p,.38,.72))*w
                d=2*y-u
                radial=abs(math.sin(math.radians(angle)))
                xextra=2.6+(d-y)*radial
                yextra=2.6+(x-l)*radial
                for j,q in occupied.items():
                    a,b=q[:,0],q[:,1]
                    dx=np.maximum(l-xextra-a,a-(r+xextra))
                    dy=np.maximum(u-yextra-b,b-(d+yextra))
                    gap=float(np.min(np.hypot(np.maximum(0,dx),np.maximum(0,dy))))
                    where=f"mark{k} to line{j}"
                    if where not in best or gap<best[where]["minimum"]:
                        best[where]=dict(minimum=gap,frame=t)
                graph[k].append(dict(t=t,x=round(x,3),y=round(y,3),k=round(w,4),p=round(p,6)))
    finally:
        memory.leaf=previous
    print("minimum clearances",best,flush=True)
    (ROOT/"review"/"tracking.json").write_text(json.dumps(dict(gaps=best,points=graph),indent=1),"utf8")


def compare(key="inside"):
    compact(key+"-marks",["off","edge","band"],[732,742,775,854,862],
            lambda c,t,mode:memory.memory(c,t,mode),(995,552,1850,969),285,focus=[742])
    compact(key+"-turn",["off","edge","band"],[881,895,909,919,929,936,945,959],
            lambda c,t,mode:memory.memory(c,t,mode),(116,402,1804,998),228,focus=[929])
    compact(key+"-page",["edge","band"],[911,921,927,932,942,950],
            lambda c,t,mode:memory.memory(c,t,mode),(139,625,965,1005),256)


if __name__=="__main__":
    measure()
    if "audit" not in sys.argv:
        compare(sys.argv[1] if len(sys.argv)>1 else "inside")
