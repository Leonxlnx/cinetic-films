"""Independent geometric measurements. No image output.

Use the same cubic as the muzzle and the true ellipse of the squash to
check clearance for a run-in, support and release. A separate set checks
the handoff of the period and the planted toe positions.
"""
from paint import *
import character as dog
import opening as intro
import pinning as pin
import breakpoints as bp
import jump
import relay
import linked
import course
import fieldday as hero
import signature as sign
import typeplay
from functools import partial
from typing import Callable
from itertools import chain
import json

def at_intro(t):
    x,y,z=intro.PORTRAIT
    g,e=intro.portrait_pose(t)
    return x-z*(intro.POR_BACK+46),y+z*286,z,g,e
def at_o(t):return (*jump.badge_figure(*jump.profile_layout(t)),*jump.logo_pose(t))
def at_banner(t):return pin.ANCHOR,pin.FLOOR,pin.Z,*pin.body_act(t)
def at_word(t):return intro.ANCHOR,intro.FLOOR,intro.Z,*intro.enter(t)
def at_relay(q,t):return relay.place(q,t,relay.slot_at(q,t))
def visible_catcher(q,t):
    if q==bp.AVATAR and t<relay.CUT:return relay.close_up(t)
    return at_relay(q,t)
def at_ink(q,t):return linked.easel_pose(t,q,linked.slot_motion(t,q))
def at_poster(q,t):return linked.toys(q,linked.slot_motion(t,q),t,at_ink(q,t))
def ball_at_intro(t):
    x,y,f=intro.ball_at_nose(t)
    return x,y,intro.RADIUS,f
def ball_at_word(t):
    m=intro.rims(t)
    x,y,f=intro.rolling(t,m)
    return x,y,m.radius,f
def ball_at_hero(t):
    x,y,f=hero.hold_ball(t)
    return x,y,hero.BALL_SIZE,f

def feature_points(seq):
    x,y,z,g,e=seq
    def pt(xy):return x+z*xy[0],y+z*xy[1]
    result=[pt(dog.nose(g,e)),pt(dog.eyes(g,e))]
    for f,n,r,sole in g.legs():
        j=dog.joint(r,sole,f,n)
        result+=list(map(pt,(j.shoulder,j.elbow,j.wrist,j.ankle)))
    return result

def pair(a,b):return tuple(float(v)for v in a[:2]),tuple(float(v)for v in b[:2])
def length(a,b):return hypot(a[0]-b[0],a[1]-b[1])

def handoff(a,b,subject=False):
    if subject:
        aa=feature_points(a)
        bb=feature_points(b)
        return {'max_px':round(max(length(x,y)for x,y in zip(aa,bb)),4),
                'nose_px':round(length(aa[0],bb[0]),4)}
    return {'px':round(length(a,b),5),'point':[round(float(x),1)for x in b[:2]]}

def projection(actor,orb):
    x,y,z,g,e=actor
    m,n=dog.nose(g,e)
    q=dog.motion(g,e)
    ax=radians(5+q.pitch)
    s,c=sin(ax),cos(ax)
    sx=(1+.043*q.boop)*z
    sy=(1-.18*q.boop)*z
    x+=z*m;y+=z*n
    a,b,r,k=orb
    ry=1-.138*k
    rx=1/sqrt(ry)
    def f(t):
        j=1-t
        xx=sx*(-21*j*j*j-57*t*j*j+69*t*t*j+22*t*t*t)
        yy=sy*(-10*j*j*j-57*t*j*j-63*t*t*j-6*t*t*t)
        px=x+c*xx-s*yy
        py=y+s*xx+c*yy
        return hypot((px-a)/rx,(py-b)/ry)-r,px,py,t
    # Bracket the minimum over the whole curved upper surface first.
    _,_,_,seed=min(f(i/24)for i in range(25))
    low=max(0.,seed-.055)
    high=min(1.,seed+.055)
    for _ in range(24):
        l=low+(high-low)/3;u=high-(high-low)/3
        if f(l)[0]<f(u)[0]:high=u
        else:low=l
    return min(f(low),f(high),f(0.),f(1.))

INTERVALS=[
    ('opener',30,32,at_intro,ball_at_intro),
    ('counter',1139,1141.7,at_o,jump.punctuation),
    *((q.id,t,t+relay.CONTACT,partial(visible_catcher,q),relay.track)for q,t in zip(relay.SHAPES,relay.HITS)),
    ('catch',2280,2282.6,course.player,course.follow),
    ('balance',2297,hero.LIFT,lambda t:course.player(t)if t<2298 else hero.wearing(t),
     lambda t:course.follow(t)if t<2298 else sign.orbit(t))
]
def support(label,a,b,figure,ball):
    def mark(t):return projection(figure(t),ball(t))
    def row(t):
        d,x,y,u0=mark(t)
        return t,round(d,4),round(x,3),round(y,3)
    at=row(a)
    steady=[abs(mark(t)[0])for t in np.linspace(a,b,18,endpoint=False)]
    nearest=lambda j:min(j,key=lambda q:q[1])
    pre=nearest([row(a-i*.5)for i in range(1,21)])
    post=nearest([row(b+i*.5)for i in range(1,21)])
    return dict(name=label,contact=at,approach=pre,leave=post,
                maximum_gap=round(float(max(steady)),4))

def continuity():
    h={}
    def point(label,x,y):h[label]=handoff(x,y)
    def actor(label,x,y):h[label]=handoff(x,y,True)
    point('054 period cut',ball_at_intro(54),ball_at_word(54))
    point('232 grip',ball_at_word(232),(pin.XR,pin.PIN_TOP))
    actor('232 editor',at_word(232),at_banner(232))
    actor('651 invitation',at_banner(651),bp.place_dog(651))
    point('733 campaign',bp.title(bp.WIDE)[3],bp.orb(733))
    point('1067 profile',bp.orb(1067),bp.badge_ball(1067,bp.geometry(1067)))
    point('1067 nose',feature_points(bp.place_dog(1067))[0],feature_points(at_o(1067))[0])
    point('1110 counter',bp.badge_ball(1110),jump.punctuation(1110))
    point('1225 turn',jump.punctuation(1225),relay.track(1225))
    point('1380 contact',dog.contact_point(*jump.vault(1380),relay.SIZE),relay.tap(bp.AVATAR,1380))
    actor('1380 iris',relay.close_up(1380-1e-8),at_relay(bp.AVATAR,1380))
    for q in relay.SHAPES:
        actor('1572 '+q.id,at_relay(q,1572),at_ink(q,1572))
    actor('2004 active pose',at_ink(bp.STORY,2004),course.player(2004))
    point('2004 poster ball',at_poster(bp.STORY,2004),course.follow(2004))
    actor('2298 stance',course.player(2298),hero.wearing(2298))
    point('2298 catch',course.follow(2298),ball_at_hero(2298))
    point('2400 turnover',ball_at_hero(2400),sign.orbit(2400))
    point('2584 final dot',sign.orbit(2584),sign.at(*sign.POINT))
    return h

def margins():
    # Physical gap between the nose silhouette and the first letter. The
    # gripper clips an entering figure. Use the actual clipping interval.
    ink=[]
    crop=[]
    for t in range(100,204):
        m=intro.rims(t)
        pad=32*intro.quick(t,96,116)
        left=m.left+19;right=m.right-19
        x,y,z,g,e=at_word(t)
        a,b=dog.nose(g,e)
        tip=x+z*(a+22.9)
        ink.append((m.right+pad-min(right,tip),t))
        if t>=154:crop.append((right-tip,t))
    return dict(word_gap=min(ink),handle_gap=min(crop))

def land():
    out=[]
    for i in range(841,868):
        x,y,z,g,e=bp.place_dog(i)
        out.append((i,round(max(p.y*z for f,n,r,p in g.legs()),3)))
    return out

def points():
    result={}
    result[30]=ball_at_intro(30)
    for t in (60,75,85,118,158,226):result[t]=ball_at_word(t)
    result[299]=(pin.ANCHOR+20*pin.Z,pin.PIN_TOP)
    result[325]=(pin.ANCHOR+pin.Z*(pin.BACK-26),pin.PIN_TOP)
    result[365]=(pin.ANCHOR+pin.Z*(pin.BACK-26-41-3*64),pin.FLOOR-150)
    result[710]=bp.title(bp.WIDE)[3]
    for t in (804,862,947,1057):result[t]=bp.orb(t)
    for t in (1139,1194,1211,1284,1380,1437,1493,1554):
        result[t]=relay.track(t)
    result[1624]=linked.toys(bp.AVATAR,linked.slot_motion(1624,bp.AVATAR),1624,at_ink(bp.AVATAR,1624))
    for t in (2094,2155,2280):result[t]=course.follow(t)
    for t in (2400,2441,2491,2528,2584):result[t]=sign.orbit(t)
    return {f:[round(float(q),1)for q in row[:2]]for f,row in result.items()}

def solve():
    return dict(joins=continuity(),nose=[support(*i) for i in INTERVALS],
                type=margins(),post_touch=land(),coordinates=points())
if __name__=='__main__':
    data=solve()
    print('Handoffs',data['joins'])
    print('Clearance',data['type'])
    for mark in data['nose']:print(mark)
    print('Contact',data['post_touch'][-9:])
    print('Locations',data['coordinates'])
    (D/'proof/geometry.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf-8')
