"""Title envelopes and moving toys, evaluated before the drawing pass."""
from clearance import *
def title_box(pt,s):
    x,y,z=pt
    p=bp.word(s,100,541,-.046)
    return x-z*.005*p.w,y+z*.01*p.y0,x+z*.005*p.w,y+z*.01*p.y1
def ball_gap(box,q):
    a,b,d,f=box
    x,y,r=q[:3]
    return hypot(max(0,a-x,x-d),max(0,b-y,y-f))-r
def gap(a,b):
    # Positive Euclidean clearance, negative minimum depth if overlapping.
    x=max(a[0]-b[2],b[0]-a[2]);y=max(a[1]-b[3],b[1]-a[3])
    return max(x,y)if max(x,y)<0 else hypot(max(0,x),max(0,y))
def limits(slot,a):
    return min(a[0]-slot.x,a[1]-slot.y,slot.right-a[2],slot.bottom-a[3])
def record(t,arrange=bp.letter_positions):
    slot=bp.geometry(t)
    a,b,d=arrange(t)
    u=title_box(a,'Sunday');v=title_box(b,'Fetch')
    q=bp.orb(t)
    x,y,r=q
    m,n=bp.blend(t)[:2]
    h,k,s=bp.garden.sun_frame(slot.w,slot.h,1-m,n)
    orb=(slot.x+h,slot.y+k,s)
    body=bp.place_dog(t)
    dog=face(body)
    return {'words':gap(u,v),'bead and day':ball_gap(u,q),'bead and fetch':ball_gap(v,q),
            'eye and day':ball_gap(u,(*dog[2:],22*body[2])),
            'eye and fetch':ball_gap(v,(*dog[2:],22*body[2])),
            'day in frame':limits(slot,u),'fetch in frame':limits(slot,v),
            'ball in frame':limits(slot,(x-r,y-r,x+r,y+r)),
            'sun and day':ball_gap(u,orb),'sun and fetch':ball_gap(v,orb)}
def aperture_check():
    start=[]
    for t in np.arange(0,54,.5):
        a,b,r,k=ball_at_intro(t)
        rr=r*(1-.138*k)
        start.append((b-rr,t))
    print('opening clearance',min(start))
    for k in (54,163):
        if k==54:a=ball_at_intro(k)
        else:a=ball_at_word(k-1.e-7)
        b=ball_at_word(k)
        print(k,'pivot',tuple(round(v,3)for v in a),'center error',round(hypot(a[0]-b[0],a[1]-b[1]),4))
def period():
    for a,b in ((733,803),(803,915),(915,976),(976,1038),(1038,1067)):
        obs=[record(t)for t in range(a,b)]
        print(a,b,'through')
        print(*(k+' '+str(min((round(q[k],2),t+a)for t,q in enumerate(obs)))for k in obs[0]),sep='\n')
def trace(arrange=bp.letter_positions):
    print('f,Sunday x2,Fetch x1 y1 x2 y2, eye x y, ball x y, margin, sky, eye, ball')
    for t in range(916,973,3):
        ax,bx,d=arrange(t)
        a=title_box(ax,'Sunday');b=title_box(bx,'Fetch')
        xy=face(bp.place_dog(t))
        q=bp.orb(t)
        n=record(t,arrange)
        print(t,*(round(v)for v in (a[2],*b,*xy[2:],*q[:2],n['words'],n['day in frame'],n['eye and fetch'],n['bead and fetch'])))
if __name__=='__main__':
    if 'trace' in sys.argv:trace()
    else:aperture_check();period()
