"""Two real stems are exactly as thick as one another. Keep them on
screen while their rails curve into the two halves of the product sign.
The last motion changes the visible bounds of the sign into the bounds
of the full signature. No decorative layer survives the arrival.
"""
from sentence import *
from signature import badge,signature,emblem
from song import bar,half_beat

PT=232
TARGET=146
IN=f(84)
JOIN=f(88)
LOCK=2602
MARK_SIZE=1.62
BEND_TIME=2512

@lru_cache(maxsize=1)
def line_up():
    L=bar('Play','again',PT).line
    x,y=L.origin()
    p=tx(L.slice(0,1),x,y)
    l=tx(L.slice(1,2),x,y)
    ay=tx(L.slice(2,4),x,y)
    i=tx(L.slice(5,6),x,y)
    z=i.computeTightBounds()
    stem=meet(i,square(750,z.top()+42,970,830))
    dot=meet(i,square(750,240,970,z.top()+42))
    t=tx(L.slice(6,7),x,y)
    tail=tx(L.slice(8),x,y)
    assert abs(stem.computeTightBounds().width()-l.computeTightBounds().width())<.005
    return p,l,ay,stem,dot,t,tail

def rail(part,side,sweep,turn,scale=MARK_SIZE,x=960,y=540):
    # A rectangle and a half-loop are the same strip at zero and pi
    # radians. Bend at constant arc length, ease from flat to round caps.
    # The terminal is hewn on a 1:2 cut, continuous with the custom l's.
    b=part.computeTightBounds()
    s=1 if side==0 else -1
    total=60+pi*20+17.6
    factor=lerp(b.height()/total,scale,sweep)
    w=lerp(b.width()*.5,10*scale,sweep)
    sx=b.centerX()
    sy=b.centerY()+s*b.height()*((60+pi*10)/total-.5)
    X=lerp(sx,x-s*40*scale,sweep)
    Y=lerp(sy,y-s*20*scale,sweep)
    # Opposite routes ensure the two incoming rails never strike one another.
    Y-=s*171*sin(pi*sweep)
    X-=s*31*sin(pi*sweep)
    beta=turn*pi
    h=20*pi*factor
    tt=np.linspace(-.5,.5,59)
    if beta<.00001:
        arc=np.column_stack([0*tt,h*tt])
    else:
        arc=np.column_stack([h*(1-np.cos(beta*tt))/beta,h*np.sin(beta*tt)/beta])
    tangent=np.column_stack([np.sin(beta*tt),np.cos(beta*tt)])
    normal=np.column_stack([-tangent[:,1],tangent[:,0]])
    first=arc[0]-tangent[0]*60*factor
    last=arc[-1]+tangent[-1]*17.6*factor
    tip=normal[-1]*w-tangent[-1]*(turn*w*.5)
    t=np.linspace(pi,0,31)[:,None]
    cap=first+w*(np.cos(t)*normal[0]-turn*np.sin(t)*tangent[0])
    path=np.vstack([first+w*normal[0],arc+normal*w,last+tip,last-tip,
                    (arc-normal*w)[::-1],cap])
    result=sk.Path()
    xy=path*s+[X,Y]
    result.addPoly(list(zip(xy[:,0].tolist(),xy[:,1].tolist())),True)
    return result

def coil(c,t):
    _,l,_,i,_,_,_=line_up()
    for part,side,col in [(i,0,LILAC),(l,1,YOLK)]:
        sweep=biased(t,BEND_TIME,JOIN,.404 if side else .485)
        turn=u(t,2518-side*3,2543)
        p=rail(part,side,sweep,turn)
        paint(c,p,col)

def closing_word(c,t):
    a=bar('Play','again',PT)
    L=a.line
    lead=bar('Play','louder',PT).line
    advance=u(t,IN,2449)
    x=960-lerp(lead.cx,L.cx,advance)
    y=540-lerp(lead.cy,L.cy,advance)
    p0,p1,p2,p3=a.pieces
    if t<2481:
        with local(c,x,y):
            clap(c,p0.path,t,f(85),SNOW,YOLK,1.1)
            kick(c,p1.path,t,f(84),SNOW,LILAC,1.13)
            with local(c,-12*plateau(t,2462,2467,2472,2482)):
                half_beat(c,p2.path,t,f(85.5),SNOW,YOLK,1.14)
            if t<2458:
                strips(c,p3.path,t,2437,SNOW,LILAC,14)
            else:paint(c,p3.path,SNOW)
        return
    p,l,ay,i,dot,tbar,tail=line_up()
    t1=u(t,2491,2507)
    t2=u(t,2493,2509)
    if t<BEND_TIME:
        paint(c,l,blend(SNOW,YOLK,t1))
        paint(c,i,blend(SNOW,LILAC,t2))
    if t<BEND_TIME:
        # Both surrounding cuts end precisely when the two remaining
        # stems are free to turn. Each passing edge stays in its own gap.
        for item,sgn,k in [(p,1,2501),(ay,-1,2502),(tbar,-1,2503)]:
            v=u(t,k,BEND_TIME)
            with local(c,sgn*8*v,0):
                silk_gate(c,item,1-v,SNOW,YOLK if k<2503 else LILAC,1,36,sgn>0)
        silk_gate(c,dot,1-u(t,2504,BEND_TIME),SNOW,LILAC,1,33)
    if t<BEND_TIME:
        for index,j in enumerate(range(8,13)):
            item=tx(L.slice(j,j+1),x,y)
            k=2487+max(0,index-1)*2
            stress=beat(t,k,6,11) if index else 0
            hold=plateau(t,k-2,k+2,k+10,k+18) if index else 0
            col=blend(SNOW,LILAC,hold*.84)
            # A little flutter at the release. All five letters lose
            # their ink together, leaving no loose final n in the air.
            v=u(t,2501+.96*index,BEND_TIME+2)
            mod(c,item,-58*v,-14*stress-77*v,col=col,alpha=1-u(t,2503,BEND_TIME))
    if t>=BEND_TIME:coil(c,t)

def aperture_edge(t):
    b3=badge()[2].computeTightBounds()
    amount=biased(t,2549,2589,.46)
    margin=b3.height()*.28
    return lerp(b3.left()-margin,b3.right()+margin,amount)

def aperture(tip):
    z=badge()[2].computeTightBounds()
    return stripe_gate(z.left()-130,tip,z.top()-3,z.bottom()+3,z.centerY())

@lru_cache(maxsize=1)
def visible_extent():
    # A wipe across a space adds visible width in a single instant. Track
    # the real cut edge of each contour, including a partial S, but pass
    # those jumps to one smooth dolly. Constrain both resting poses exactly.
    p,q,r=badge()
    edge=q.computeTightBounds().right()
    grid=np.arange(JOIN,LOCK+1,dtype=float)
    ext=np.zeros(len(grid))
    for j,k in enumerate(grid):
        shapes=meet(r,aperture(aperture_edge(k)))
        if not shapes.isEmpty():
            ext[j]=max(0.,shapes.computeTightBounds().right()-edge)
    # Least squares with a cost on the third derivative of the trajectory.
    unit=np.eye(len(grid))
    jerk=np.diff(unit,n=3,axis=0)
    cost=unit+620*jerk.T@jerk
    held=(grid<=2547)|(grid>=2587)
    cost[held,:]=unit[held,:]
    camera=np.linalg.solve(cost,ext)
    camera=np.maximum.accumulate(np.clip(camera,0,ext[-1]))
    return grid,camera

def signature_pose(t):
    p,q,r=badge()
    b1=p.computeTightBounds()
    b2=q.computeTightBounds()
    center_x=(b1.left()+b2.right())*.5
    center_y=(b1.top()+b2.bottom())*.5
    scale=lerp(MARK_SIZE/.98,TARGET/131,u(t,JOIN,LOCK))
    cx=960-np.interp(t,*visible_extent())*scale*.5
    cy=lerp(540,540+center_y*scale,u(t,2555,2572))
    return cx-center_x*scale,cy-center_y*scale,scale,aperture_edge(t)

def release(c,t):
    wash(c,INK)
    if t<JOIN:closing_word(c,t)
    elif t<LOCK:
        x,y,s,tip=signature_pose(t)
        p,q,r=badge()
        with local(c,x,y,s):
            paint(c,p,LILAC);paint(c,q,YOLK)
            with mask(c,aperture(tip)):paint(c,r,SNOW)
    else:
        signature(c,960,540,TARGET)

if __name__=='__main__':still(lambda c:release(c,int(sys.argv[1])),f'finale-{sys.argv[1]}.png')
