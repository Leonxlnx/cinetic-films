"""Footprints for a highlighted copy edge and its sounding string."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from desk import listing_lines
from stringvoice import propagate
from wirelight import surface_curves
from ink import release,clamp,lru_cache


@lru_cache(488)
def trace(t,second):
    q=np.linspace(0,1,276)
    m,e=propagate(q,t,second)
    f=1 if second else release(t,664,697,3.2)
    _,_,_,center,height=surface_curves(q,f*m,f*e,t,second,"fresh")
    return np.stack([358+center-height,358+center+height])


@lru_cache(1)
def selections():
    out=[]
    for second,tc in enumerate((((696,729),(816,850)),((2112,2145),(2193,2226)))):
        lines=listing_lines(bool(second))
        for (start,end),q in zip(tc,lines):
            lo=q.box[0]-8-960*second
            cy=q.baseline-q.size*.345
            half=q.size*.59+7
            out.append((start,end,lo,cy-half,q.w+18,cy+half))
    return out


def moving(t,scale):
    # The paper above the copy is separate from the moving highlight below.
    # Limit accounting to the region that could change inside this exposure.
    if 688<=t<869:second=False
    elif 2093<=t<2236:second=True
    else:return ()
    items=[]
    dx=960 if second else 0
    before=trace(t-.5,second)
    after=trace(t+.5,second)
    # A small stationary tip must not force a long exposure. Use the actual
    # downward/upward velocity of the fastest sustained portion of the string.
    speed=np.abs(after-before).ravel()
    top=np.partition(speed,-14)[-14]
    if top*scale>=9.8:
        y0=max(161,int(min(before.min(),after.min()))-8)
        y1=min(566,int(max(before.max(),after.max()))+9)
        items.append((float(top),(1039-dx,y0,1844-dx,y1)))
    for a,b,x,y,width,d in selections():
        if not a<t<b:continue
        from_x=x+release(t-.5,a,b,2.15)*width
        to_x=x+release(t+.5,a,b,2.15)*width
        if (to_x-from_x)*scale>=9.8:
            items.append((to_x-from_x,(from_x-8,y,to_x+8,d)))
    return items


def geometry():
    records={}
    for second,(a,b) in enumerate(((688,869),(2093,2236))):
        guard.budget(ROOT,10)
        values=np.stack([trace(t+.5,bool(second)) for t in range(a-1,b)])
        delta=np.abs(np.diff(values,axis=0))
        motion=[(t,moving(t,1.)) for t in range(a,b)]
        ranges=[z for t,items in motion for z in items]
        print("program",second,round(float(values.min()),1),round(float(values.max()),1),
              "edge",round(float(delta.max()),2),"measured",len(ranges),
              "fastest",max(ranges),flush=True)


if __name__=="__main__":
    geometry()
    from proofplates import compact
    from wirelight import test
    compact("pigment",["line","fresh","print","cloth","satin"],[699,711,724,812,831],
            test,(1027,192,1853,525),293,focus=[711])
