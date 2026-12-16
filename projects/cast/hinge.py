"""Follow the printed side of one stroke as it becomes the insertion point."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from message import arc_insert,INSERT,key_run
from plates import REG
from ink import *
from leaf import center_ribbon,skin,draw_grid,project,light,leaf
from sensors import sample,cross_section


SIZE=345


def exact_side(mid,w,h,xy,ch="h"):
    piece=mid.part(ch)
    contour=piece.screenpath().getPoints()
    # These are points on the true upright segments of Inter's h and r.
    if ch=="h":
        lower_right,lower_left,upper_left,upper_right=contour[1:5]
    elif ch=="r":
        lower_left,upper_left,upper_right=contour[:3]
        lower_right=skia.Point(upper_right.x(),lower_left.y())
    else:raise ValueError(ch)
    x0=upper_left.x()
    x1=upper_right.x()
    y0=upper_left.y()
    y1=lower_left.y()
    if not (x1>x0 and y1>y0):raise RuntimeError("inspect stem topology")
    cx,cy=mid.center
    def where(x,y):
        return sample(xy,(x-cx)/w+.5,(y-cy)/h+.5)
    upper=where((x0+x1)/2,y0)
    lower=where((x0+x1)/2,y1)
    left=where(x0,(y0+y1)/2)
    right=where(x1,(y0+y1)/2)
    return upper,lower,float(np.linalg.norm(right-left))


def shape(c,mid,pivot,option):
    warm=math.sin(PI*pivot)
    yaw=pivot*PI*.50
    N=1+int(max(14,min(66,round(mid.w/20))))*2
    ny=11 if abs(.064*warm)>.035 else 5
    def pose(ax,ay):
        return center_ribbon(mid.w*ax,mid.h*ay,N,ny,(yaw,-.09*warm),(.068*warm,.109*warm),
                             .033*warm,.031*warm,.064*warm,0,pivot-.5)
    ax,ay,x,y,shader=cross_section(c,mid,SIZE,yaw)
    p,n=pose(ax,ay)
    lift=65*warm
    edge=3.0*warm
    cx,cy=mid.center
    xy=project(p,cx,cy,lift)
    counterpoint=option!="face"
    if counterpoint:
        top,bottom,thickness=exact_side(mid,mid.w*ax,mid.h*ay,xy,"r" if option in ("pin","pin2") else "h")
        stem_x=(top[0]+bottom[0])*.5
        target=key_run(0).end+1
        dx=float((target-stem_x)*smooth(pivot,.751,.952)) if option=="slot" else 0
        alpha=1-smooth(pivot,.895,.992)
        if option in ("sky","pin2"):
            col=color(REG,0x2F78DD,smooth(pivot,.746,.958))
        elif option=="contrast":
            col=color(REG,0xCE4C4D,smooth(pivot,.746,.958))
        else:
            col=color(REG,0x6C5165,smooth(pivot,.627,.938))
    else:
        dx=0
        alpha=1.
        col=color(REG,INSERT,smooth(pivot,.66,.99))

    if alpha>.001:
        c.save()
        c.translate(dx,0)
        bx,by,xs,ys,soft=skin(mid.text,mid.run.style,SIZE,True)
        a,b=pose(bx,by)
        shadow=a[:,:,:2]+np.array([cx+4,cy+5],np.float32)
        shadow+=np.clip(a[:,:,2:3]+lift,0,220)*np.array([.069,.108],np.float32)
        draw_grid(c,shadow,soft,[argb(0,.091*warm*alpha)]*(ny*N),xs,ys)
        behind=project(p-n*edge,cx,cy,lift)+np.array([.12,.34],np.float32)*edge
        rim=color(col,0x451F21,.58)
        draw_grid(c,behind,shader,[argb(rim,alpha)]*(ny*N),x,y)
        lighting=light(p,n,col,warm,(pivot,.24*warm),alpha)
        draw_grid(c,xy,shader,lighting,x,y)
        c.restore()

    if counterpoint:
        visible=smooth(pivot,.701,.835)
        if visible<=.0001:return
        # The same stem grows just beyond the typographic overshoot. Close to
        # tangent, give it the width and cap radius of the actual Mail caret.
        k=smooth(pivot,.828,.997)
        w=mix(thickness,6.11,smooth(pivot,.786,.982))
        blend=smooth(pivot,.774,.944)
        start=color(0xBE6268,INSERT,blend)
        location=smooth(pivot,.943,.997) if option in ("sky","pin2","contrast") else k
        x0=mix(top[0]+dx,target,location)
        x1=mix(bottom[0]+dx,target,location)
        y0=mix(top[1]+.467*thickness,611-251*.57,k)
        y1=mix(bottom[1]-.467*thickness,611+251*.57,k)
        line(c,float(x0),float(y0),float(x1),float(y1),start,w,visible)


def pivot_ink(c,t,mid,pivot,option):
    if pivot<.001:
        mid.draw(c,REG)
        return
    if option=="paper":
        if pivot<.999:
            warm=math.sin(PI*pivot)
            col=color(REG,INSERT,smooth(pivot,.66,.99))
            leaf(c,mid,col,depth=65*warm,yaw=(pivot*PI*.50,-.09*warm),
                 twist=(.068*warm,.109*warm),rise=.033*warm,wave=.031*warm,
                 curl=.064*warm,phase0=pivot-.5,shade=warm,shadow=.091*warm,edge=3.0*warm,
                 rake=(pivot,.24*warm),face_size=345)
        return arc_insert(c,t,False,251,smooth(pivot,.955,.998))
    if pivot>=.999:return arc_insert(c,t)
    shape(c,mid,pivot,option)
    if option=="face":
        arc_insert(c,t,False,251,smooth(pivot,.955,.998))


def test(c,t,option):
    from invite import line_up
    c.clear(argb(SNOW))
    q=line_up()
    red=q.part("three")
    p=spine(t,1835,1863,.39,2.64,3.2)
    theta=spine(t,1858,1887,.49,2.15,2.51)
    cy=540+71*spine(t,1848,1881,.47)
    xx=mix(red.center[0],960,p)
    mid=red.posed(xx,cy,mix(1,267/red.size,p))
    pivot_ink(c,t,mid,theta,option)


if __name__=="__main__":
    from proofplates import compact
    from joins import grade
    if "tune" in sys.argv:
        from mass import search
        search()
        compact("pen",["face","stem","sky","pin2","contrast"],[1877,1879,1880,1881,1883],
                test,(861,446,1059,776),198,focus=[1881])
        raise SystemExit(0)
    grade()
    compact("hinge",["paper","face","stem","slot","pin"],[1875,1878,1880,1882,1884],
            test,(817,440,1103,779),252,focus=[1880])
