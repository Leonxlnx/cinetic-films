"""One continuous aperture closes around three intervals of the design."""
from clockwork import *
from brand import CREAM
from sweater import cubic,reverse_cubic

def coords(t,left,right):
    # There is no scaling of the illustration. The two sides of the
    # aperture move independently, with the head's side closing last.
    left_x=key(t,(2404,-124),(2418,192,28),(2422,324,41),
               (2427,585,46),(2436,819,17),(2443,878))
    right_x=key(t,(2406,W+121),(2418,1777,-33),(2422,1614,-56),
                (2427,1272,-57),(2437,1080,-12),(2443,1032))
    top=key(t,(2403,-141),(2411,14,24),(2418,160,20),(2424,275,19),
               (2429,418,21),(2433,451,4),(2443,467))
    low=key(t,(2405,H+164),(2414,927,-44),(2421,749,-13),(2427,667,-12),
             (2432,619,-4),(2443,610))
    mel=smooth(t,2429,2443)
    # This side spline becomes an actual stripe boundary when t approaches
    # 2443. The four corner arcs have zero radius by the handoff.
    def side(x,negative,q):
        d=-1 if negative else 1
        a=top+7*arc(t,2408,2439)*d
        b=low+11*arc(t,2408,2439)*d
        radius=min(.483*(b-a),257,.48*(right_x-left_x))
        radius*=1-smooth(t,2432,2443)
        q1=[]
        for i,(u0,v)in enumerate(q):
            yy=lerp(a+radius,b-radius,i/3)
            x1=lerp(x,u0+d*5.9,mel)
            y1=lerp(yy,v+4*(1-2*i/3),mel)
            q1.append((x1,y1))
        # Circular quarters on a moving axis. Separate tangents let the
        # lower edge follow the seam without bending the neighboring edge.
        r=radius*(1-mel)
        la,ly=q1[0];lb,by=q1[-1]
        l,r0=r*.55228474983,r*(1-.55228474983)
        def slope(n,m):
            ax,ay=q1[n][0]-q1[m][0],q1[n][1]-q1[m][1]
            f=l/max(.001,hypot(ax,ay))
            return q1[n][0]+ax*f,q1[n][1]+ay*f
        above=((la-d*r,ly-r),(la-d*r0,ly-r),slope(0,1),(la,ly))
        below=((lb,by),slope(3,2),(lb-d*r0,by+r),(lb-d*r,by+r))
        return above,q1,below
    return side(left_x,True,left),side(right_x,False,right)
def extract(c,t,raw):
    if t<2403:return
    if t>=2446:
        rr(c,0,0,W,H,0,CREAM)
        return
    l,r=coords(t,raw[0].left,raw[-1].right)
    t0=l[0][0];t1=r[0][0]
    b0=l[-1][-1];b1=r[-1][-1]
    xt,yt=tween(t0,t1,.5)
    xb,yb=tween(b0,b1,.5)
    p=path([t0,*[cubic(q)for q in l],
            (xb,yb+8*arc(t,2407,2432),*b1),
            *[reverse_cubic(q)for q in reversed(r)],
            (xt,yt-8*arc(t,2407,2432),*t0)],True)
    p.addRect(R(-4,-4,W+8,H+8))
    p.setFillType(sk.PathFillType.kEvenOdd)
    shape(c,p,CREAM)
    if t>2441:rr(c,0,0,W,H,0,CREAM,quick(t,2441,2445))
def compare(c,alt=False):
    import signature as sign
    for i,version in enumerate((2,0)):
        for j,t in enumerate((2418,2425,2432,2440)if not alt else (2412,2422,2428,2435)):
            with move(c,2+j*472,2+i*266,.245),cropped(c,0,0,W,H):
                sign.signature(c,t,version)
if __name__=='__main__':
    alt=len(sys.argv)>1
    s,c=dest(1890,536,0x151819)
    compare(c,alt)
    write_snapshot(s,D/f'proof/lens{int(alt)}.png')
