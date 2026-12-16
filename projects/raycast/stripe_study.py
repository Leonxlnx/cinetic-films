"""Static color registration study at full reach."""
from linked import *
import tennis

def register():
    a,b=STAGE[SQUARE],STAGE[STORY]
    # Geometric error in each seam center and width at its narrowest.
    samples=tennis.seam_points(128)
    errors=[]
    for j in (0,64):
        x,y,z,u0,v,w=samples[j]
        dx=BALL_RADIUS*x*cos(PALE_WIDTH)
        dy=BALL_RADIUS*y
        width=2*abs(u0*BALL_RADIUS*sin(PALE_WIDTH))
        errors.append((round(abs(dx)-GAP*.5,6),round(dy,6),round(width-.275*GAP,6)))
    print('Seam',errors,'pitch',round(METER,4),'turn',round(degrees(SKEW),4))
    return errors

def spin_at(t,route):
    a=quick(t,1615,1638)
    b=leave(t,1650,1667)
    v=a-b
    turns=3.0 if route==0 else 2.5 if route==1 else 2.0
    s=lerp(t*.52,turns*360+degrees(SKEW),v)
    if route==0:s+=360*b
    return radians(s),lerp(t*.02,tau*5,v),.038*(1-v),v

def projection(t,route):
    slot=STAGE[AVATAR]
    x,y,r=toys(AVATAR,slot,t,None)
    s,a,b,v=spin_at(t,route)
    x,y,r=tween((x,y,r),(slot.cx,slot.cy,BALL_RADIUS),v)
    pts=np.asarray(tennis.seam_points(144))
    k,m,n=pts[:,0],pts[:,1],pts[:,2]
    u=cos(a)*k+sin(a)*n
    w=cos(a)*n-sin(a)*k
    v0=cos(b)*m-sin(b)*w
    z=sin(b)*m+cos(b)*w
    x1=x+r*(u*cos(s)-v0*sin(s))
    y1=y+r*(u*sin(s)+v0*cos(s))
    within=(x1-slot.cx)**2+(y1-slot.cy)**2<(.5*slot.w)**2
    return x1,y1,within&(z>=0)

def travel(route):
    last=projection(1615,route)
    speeds=[]
    for t in range(1616,1668):
        x,y,ok=projection(t,route)
        xi,yi,seen=last
        v=np.hypot(x-xi,y-yi)
        if np.any(ok&seen):
            speeds.append((round(v[ok&seen].max(),2),t))
        last=(x,y,ok)
    print(route,max(speeds),'p95',round(np.percentile([q for q,t in speeds],95),2),
          'p50',round(np.percentile([q for q,t in speeds],50),2))

def study(c):
    for i,(style,t)in enumerate(((4,1645),(3,1645),(3,1630),(3,1659))):
        with move(c,2+i%2*868,2+i//2*490,.45),cropped(c,0,0,W,H):
            scene(c,t,Cobalt,style)
if __name__=='__main__':
    register()
    if '--travel' in sys.argv:
        for route in (0,1,2):travel(route)
    if len(sys.argv)==1:
        s,c=dest(1738,982,0x211e21)
        study(c)
        write_snapshot(s,D/'proof/stripe-study.png')
