"""A single silk stroke, tangent to each letter at the point of contact.
It travels in arc length over two moving cubic curves. The roll stays
inside the stroke, then the whole strand disappears inside the l.
"""
from stage import *
from reprise import contour,points,packet,BERRY

def cubic(z,a,b,c,d):
    t=z[:,None]
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d

def strip_shape(a,b,p,q):
    ax,ay=a;bx,by=b
    p0=np.column_stack((ax+p*(bx-ax),ay+p*(by-ay)))
    p1=np.column_stack((ax+q*(bx-ax),ay+q*(by-ay)))
    path=sk.Path()
    path.addPoly([tuple(z)for z in np.vstack((p0,p1[::-1])).tolist()],True)
    return path

def endpoints(groups,k):
    t,l=groups[2],groups[0]
    tbase=points(2,t,k)[t.master.contours[-1]]
    # Under the foot of the t. The overlap is inside the bowl.
    x,y=tbase[5]
    w=np.linalg.norm(tbase[64]-tbase[71])*.77
    end=points(0,l,k)[l.master.contours[-1]]
    x1,y1=(end[0]+end[88])*.5
    h=np.linalg.norm(end[0]-end[88])
    return np.array([x,y-.35*w]),np.array([x1,y1-1.6]),w,h

def direction(q):
    if 0<=q<38:return q,29
    if 58<=q<95:return q-58,28
    return None

def limits(t,frames):
    tip=.18*unit(t,0,frames)+.82*u(t,0,frames)
    tail=u(t,frames-7,frames+8)
    return tail,tip

def resample(a,lo,hi):
    length=np.linalg.norm(np.diff(a,axis=0),axis=1)
    dist=np.r_[0,np.cumsum(length)]
    dist/=dist[-1]
    d=np.gradient(a,axis=0)
    d/=np.maximum(.001,np.linalg.norm(d,axis=1)[:,None])
    normal=d[:,[1,0]]*[1,-1]
    step=np.linspace(lo,hi,max(5,round(len(dist)*(hi-lo))))
    field=lambda v:np.column_stack([np.interp(step,dist,v[:,k])for k in (0,1)])
    return field(a),field(normal),step

def pull(q,groups):
    schedule=direction(q)
    if schedule is None:return
    t,frames=schedule
    lo,hi=limits(t,frames)
    if hi-lo<.005:return
    band,k,c,p,d=packet(q)
    start,end,w,h=endpoints(groups,k)
    x,y=start
    x1,y1=end
    # Tension is governed by the real kick. The line travels under the
    # descender of y. It shortens after each clap instead of leaving a tail.
    a=contour(1,groups[1],k)
    clearance=box(a)[-1]+45
    stretch=147+15*band[0]
    low=knots(t,(0,865),(7,764),(16,839),(frames-6,814),
        (frames,796),(frames+8,655))
    depth=max(clearance+42,low+stretch-148,y+86,y1+67)
    mid=np.array([lerp(x,x1,.45+.09*u(t,11,frames)),depth])
    z=np.linspace(0,1,max(122,int(abs(x-x1)/2.75)))
    # Stay nearly vertical at the two tangent points, and let the release
    # become a clean sweep across the underside of the left half of the line.
    part1=cubic(z,start,np.array([x,lerp(y,depth,.83)]),
        np.array([lerp(x,mid[0],.22),depth]),mid)
    part2=cubic(z,mid,np.array([lerp(x1,mid[0],.21),depth]),
        np.array([x1,lerp(y1,depth,.85)]),end)
    a,n,step=resample(np.vstack((part1,part2[1:])),lo,hi)
    relax=np.sin(np.pi*step)**2
    twist=.26+.58*u(t,4,frames+1)
    taper=1.+relax*(.41-.67*np.exp(-((step-twist)/.12)**2))
    r=lerp(w,h,step)*.5*taper
    return a,n,r,step,start,end,twist,lo,hi,t,frames

def underline(c,q,groups,finish=True):
    shape=pull(q,groups)
    if shape is None:return
    a,n,r,step,x,y,twist,lo,hi,t,frames=shape
    left,right=tuple((a-r[:,None]*n).T),tuple((a+r[:,None]*n).T)
    stroke=strip_shape(left,right,0,1)
    dark=blend(BERRY,INK,.27)
    shine='b695ff'
    source=groups[2].motion.ink
    dest=groups[0].motion.ink
    # One fold in the material. The two joins inherit the local ink.
    fade=twist*.5+.26
    base=[source,BERRY,shine,dark,BERRY,dest]
    steps=[0,.16,fade-.075,fade+.05,.83,1.]
    brush=grad(c,tuple(x),tuple(y),base,steps)
    if finish and hi>.998:
        # The bottom of l tilts slightly above the strand's level end on
        # the right. Tuck that half of the join under the actual contour.
        # Neither path moves. Only the thin interior seam is covered.
        foot=groups[0]
        end=points(0,foot,packet(q)[1])[foot.master.contours[-1]]
        left_end,right_end=end[0],end[88]
        x1,y1=a[-1]
        join=sk.Rect.MakeLTRB(x1-2,min(left_end[1],right_end[1])-1.5,
            right_end[0]-.08,y1+1.6)
        c.drawRect(join,brush)
    c.drawPath(stroke,brush)
    bright=.092+.68*np.exp(-((step-twist)/.108)**2)
    glint=strip_shape(left,right,bright,bright+.10)
    c.drawPath(glint,grad(c,tuple(x),tuple(y),[source,shine,blend(shine,SNOW,.65),BERRY,dest],
                         [0,.16,.53,.88,1]))
    for j,fraction,side in ((0,lo,-1),(-1,1-hi,1)):
        cap=u(fraction,0,.074)
        if cap<.01:continue
        angle=np.linspace(0,np.pi,19)
        tan=np.array([-n[j,1],n[j,0]])
        p=a[j]+np.outer(np.cos(angle)*r[j],n[j])
        p+=side*np.outer(np.sin(angle)*r[j]*cap,tan)
        cover=sk.Path()
        cover.addPoly([tuple(z)for z in p.tolist()],True)
        c.drawPath(cover,brush)
