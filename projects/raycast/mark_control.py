"""Analytic clearance at the last bounce and stationary optical comparison."""
from signature import *
from dataclasses import replace
def segment(i,t):
    # Centerline and exact round radius from both sides of each stroke.
    s=goal(i,t)
    a=four(s.left[0],s.right[0],.5)
    b=four(s.left[-1],s.right[-1],.5)
    return a,b,hypot(*s.up)
def scaled_gap(x,y,rx,ry,p,q,r):
    # Find the point on the stroke with shortest distance to the true
    # ellipse. Roundcaps are part of the shape, not an axis-aligned box.
    def g(a):
        u=x+rx*cos(a);v=y+ry*sin(a)
        d=sub(q,p)
        f=sat(((u-p[0])*d[0]+(v-p[1])*d[1])/sum(m*m for m in d))
        b=four(p,q,f)
        return hypot(*sub(b,(u,v)))-r
    sample=[(g(a*tau/28),a*tau/28)for a in range(28)]
    _,b=min(sample)
    lo=b-tau/28;hi=b+tau/28
    for _ in range(26):
        a=(2*lo+hi)/3;c=(lo+2*hi)/3
        if g(a)<g(c):hi=c
        else:lo=a
    return min(g(lo),g(hi))
def gap(t,i=1):
    x,y,r,b=orbit(t)
    rr=1-.138*b
    return scaled_gap(x,y,r/sqrt(rr),r*rr,*segment(i,t))
def print_guards():
    steps=[2487+i/8 for i in range(82)]+list(range(2498,2549))
    for k in range(3):
        print('rib',k+1,'minimum',min((round(gap(f,k),4),f)for f in steps))
    for f in (2488,2489,2490,2491,2492,2493,2493.6,2494,2495,2500,2527,2528,2529.5,2544,2584):
        print(f, 'ball',*(round(x,2)for x in orbit(f)),'gaps',*(round(gap(f,j),4)for j in range(3)))
def optical():
    # Two vector paths at one identical timestamp. A geometry-only
    # comparison isolates an unwanted change in rasterization on the hold.
    x=624;y=402;w=672;h=276
    def mark(direct):
        s,c=dest(w,h,CREAM)
        with move(c,-x,-y):
            if direct:SIGN.draw(c,960,540,HEIGHT)
            else:
                moving(c,LOCK,source(2444))
                imprint(c,LOCK)
                closing_ball(c,LOCK)
        return s.makeImageSnapshot().toarray()
    err=cv2.absdiff(mark(False),mark(True))
    yy,xx=np.where(np.max(err,axis=2)>1)
    print('stationary endpoint difference',len(yy),'pixels of',w*h,'max',int(err.max()))
    if len(yy):print('bounds',x+int(xx.min()),y+int(yy.min()),x+int(xx.max()),y+int(yy.max()))
def step():
    t0=2527
    samples=range(t0,LOCK+1)
    dx=[carry(t)-carry(t+1)for t in samples]
    print('step',min(dx),max(dx),sum(dx),'final',dx[-2])
    raw=source(2444.)
    for t in (2444,2475,2500):
        arr=[swung(i,t,s)for i,s in enumerate(raw)]
        print('upper distance',t,*[round(hypot(*sub(s.left[0],s.right[0])),3)for s in arr])
if __name__=='__main__':
    print_guards();optical();step()
