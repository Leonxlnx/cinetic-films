"""Miso's tapered tail, evaluated from its center cubic and both normals.

The tan flag begins at the same actual parameter on the two outlines.
An analytic derivative feeds a direct cubic approximation of each offset.
"""
from paint import *

KNOTS=(0.,.16,.31,.456,.592,.714,.822,.915,1.)
FLAG=5
def handles(wag,curl):
    wag=max(-1.35,min(1.35,wag))
    curl=max(-1.15,min(1.15,curl))
    a=radians(4+31*wag)
    b=radians(87+18*curl+22*wag)
    x,y=-2.,-3.
    d=[(x,y)]
    for q,r in ((a,64),(lerp(a,b,.37),70),(b,60)):
        x-=r*cos(q)
        y-=r*sin(q)
        d.append((x,y))
    return d
def measure(points,t):
    (ax,ay),(bx,by),(cx,cy),(dx,dy)=points
    u=1-t;uu=u*u;tt=t*t;ut=u*t;tu=2*ut
    x=uu*u*ax+3*ut*(u*bx+t*cx)+tt*t*dx
    y=uu*u*ay+3*ut*(u*by+t*cy)+tt*t*dy
    vx=3*(uu*(bx-ax)+tu*(cx-bx)+tt*(dx-cx))
    vy=3*(uu*(by-ay)+tu*(cy-by)+tt*(dy-cy))
    gx=6*(u*(cx-2*bx+ax)+t*(dx-2*cx+bx))
    gy=6*(u*(cy-2*by+ay)+t*(dy-2*cy+by))
    length=hypot(vx,vy)
    w=17.3-9.6*tt*(3-2*t)
    r=w/length
    # d(r T_perp)/dt has both change of thickness and local curvature.
    dr=(-57.6*ut-w*(vx*gx+vy*gy)/(length*length))/length
    return x,y,vx,vy,-r*vy,r*vx,-dr*vy-r*gy,dr*vx+r*gx
def edge(pt,sign):
    x,y,vx,vy,k,m,n,b=pt
    return x+sign*k,y+sign*m,vx+sign*n,vy+sign*b
def arc_points(p,q,dt):
    h=dt/3
    return p[0]+p[2]*h,p[1]+p[3]*h,q[0]-q[2]*h,q[1]-q[3]*h,q[0],q[1]
def layout(wag,curl):
    pts=handles(wag,curl)
    strand=[measure(pts,t)for t in KNOTS]
    right=[edge(v,1)for v in strand]
    left=[edge(v,-1)for v in strand]
    curv=[KNOTS[i+1]-at for i,at in enumerate(KNOTS[:-1])]
    forward=[arc_points(right[i],right[i+1],h)for i,h in enumerate(curv)]
    back=[arc_points(left[i+1],left[i],-h)for i,h in enumerate(curv)]
    def shape_end(j):
        return path([right[j][:2],*forward[j:],left[-1][:2],*reversed(back[j:])],True)
    gleam=[edge(measure(pts,t),-.41)[:2]for t in (.39,.47,.56,.67)]
    return shape_end(0),shape_end(FLAG),strand[-1][:2],gleam

def test(k=15):
    maximum=(0,)
    old=(0,)
    from sweater import hem_position
    for wag in (-1.35,-.65,0.,.65,1.35):
        for curl in (-1.15,-.5,0,.5,1.15):
            pts=handles(wag,curl)
            for sign in (-1,1):
                def pt(t):return edge(measure(pts,t),sign)
                for i,(lo,hi)in enumerate(zip(KNOTS,KNOTS[1:])):
                    a,b=pt(lo),pt(hi)
                    mid=arc_points(a,b,hi-lo)
                    for j in range(1,7):
                        f=j/7
                        c=pt(lerp(lo,hi,f))
                        x,y=hem_position((a,mid[:2],mid[2:4],b),f)
                        maximum=max(maximum,(hypot(x-c[0],y-c[1]),wag,curl,sign,i))
                for i in range(k):
                    a,b=pt(i/k),pt((i+1)/k)
                    c=pt((i+.5)/k)
                    old=max(old,(hypot(c[0]-.5*(a[0]+b[0]),c[1]-.5*(a[1]+b[1])),wag,curl,sign,i))
    print('taper errors',old,maximum)
    return maximum[0]

if __name__=='__main__':test()
