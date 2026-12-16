"""One unbroken impulse goes from the heel of t into the downstroke of l.
The i stays untouched and the impulse ends at the instant of the clap.
"""
from premise import *
from full_word import points,contour
from thread_pass import cubic,strip_shape

def endpoints(groups,k,mode=SILK):
    t,l=groups[2],groups[0]
    tbase=points(2,t,k)[t.master.contours[-1]]
    # Under the foot of the t. The overlap is inside the bowl.
    x,y=tbase[5]
    w=np.linalg.norm(tbase[64]-tbase[71])*.77
    if mode==TIP:
        start=tbase[149]
        edge=tbase[155]-start
        w=np.linalg.norm(edge)
        x,y=start+.5*edge-1.6*edge[[1,0]]*[1,-1]/w
        y+=.35*w
    end=points(0,l,k)[l.master.contours[-1]]
    x1,y1=(end[0]+end[88])*.5
    h=np.linalg.norm(end[0]-end[88])
    return np.array([x,y-.35*w]),np.array([x1,y1-1.6]),w,h

def direction(q):
    if 0<=q<38:return q,29
    if 58<=q<95:return q-58,28
    return None

def limits(t,frames,mode):
    if mode in (SILK,TIP):
        tip=.18*unit(t,0,frames)+.82*u(t,0,frames)
        tail=u(t,frames-7,frames+8)
    else:
        tip=.24*unit(t,0,frames)+.76*u(t,0,frames)
        tail=u(t,frames-16,frames+7)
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

def pull(q,groups,mode):
    schedule=direction(q)
    if schedule is None:return
    t,frames=schedule
    lo,hi=limits(t,frames,mode)
    if hi-lo<.005:return
    band,k,c,p,d=packet(q)
    start,end,w,h=endpoints(groups,k,mode)
    entry=start
    turn=np.empty((0,2))
    if mode==TIP:
        # The line bends out of the tongue of the t, flush with the slant
        # of its terminal. A quarter turn and a little more make it drop.
        tbase=points(2,groups[2],k)[groups[2].master.contours[-1]]
        edge=tbase[155]-tbase[149]
        normal=edge/w
        tangent=normal[[1,0]]*[1,-1]
        radius=min(1.16*w,(groups[3].x-23-start[0]-.51*w)/(1+normal[0]))
        assert radius>.5*w
        center=start+normal*radius
        angle=np.linspace(atan2(-normal[1],-normal[0]),0,52)
        turn=center+radius*np.column_stack((np.cos(angle),np.sin(angle)))
        entry=turn[-1]
    x,y=entry
    x1,y1=end
    # Tension is governed by the real kick. The line travels under the
    # descender of y. It shortens after each clap instead of leaving a tail.
    a=contour(1,groups[1],k)
    clearance=box(a)[-1]+45
    stretch=147+15*band[0] if mode in (SILK,TIP) else 128+18*band[0]
    low=knots(t,(0,865),(7,764),(16,839),(frames-6,814),
        (frames,796),(frames+8,655))
    depth=max(clearance+42,low+stretch-148,y+86,y1+67)
    mid=np.array([lerp(x,x1,.45+.09*u(t,11,frames)),depth])
    z=np.linspace(0,1,max(122,int(abs(x-x1)/2.75)))
    # Stay nearly vertical at the two tangent points, and let the release
    # become a clean sweep across the underside of the left half of the line.
    part1=cubic(z,entry,np.array([x,lerp(y,depth,.83)]),
        np.array([lerp(x,mid[0],.22),depth]),mid)
    part2=cubic(z,mid,np.array([lerp(x1,mid[0],.21),depth]),
        np.array([x1,lerp(y1,depth,.85)]),end)
    a,n,step=resample(np.vstack((turn[:-1],part1,part2[1:])),lo,hi)
    relax=np.sin(np.pi*step)**2
    twist=.26+.58*u(t,4,frames+1)
    taper=1.+relax*(.41-.67*np.exp(-((step-twist)/.12)**2))
    r=lerp(w,h,step)*.5*taper
    return a,n,r,step,start,end,twist,lo,hi,t,frames

def underline(c,q,groups,mode):
    shape=pull(q,groups,mode)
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
