"""Measure the last breakpoint against four tracked facial landmarks."""
from measure import *
from dataclasses import replace
from clockwork import arc,quick,on,hz,eye

def port(t):
    x,y,r=960,512,265
    return *jump.badge_figure(x,y,r),*relay.jump_logo(t)
def face(actor):
    x,y,z,g,e=actor
    m,n=dog.nose(g,e)
    a,b=dog.eyes(g,e)
    return x+z*m,y+z*n,x+z*a,y+z*b
def assess(subject,orb):
    x,y,z,g,e=subject
    a,b,r,*_=orb
    nx,ny,xx,yy=face(subject)
    d,_,_,_=projection(subject,(a,b,r,0.))
    return round(d,2),round(hypot(a-xx,b-yy)-r-z*25,2)
def placement(label,subject,orb):
    vals=[(*assess(subject(t),orb(t)),t) for t in range(1041,1068)]
    print(label,'minimum nose',min(vals),'minimum eye',min(vals,key=lambda q:q[1]))
    for t in (1043,1053,1060,1064,1067):
        dog=subject(t)
        ball=orb(t)
        print(t,'nose and eyes',*(round(x) for x in face(dog)),'ball',*(round(x)for x in ball),'margins',assess(dog,ball))
def sun_gap(t):
    # Sun with respect to the nearest point of the Sunday ink rectangle.
    a,b,d=bp.blend(t)
    slot=bp.geometry(t)
    sx,sy,sr=bp.garden.sun_frame(slot.w,slot.h,1-a,b)
    sun=slot.x+sx,slot.y+sy,sr
    x,y,z=bp.letter_positions(t)[0]
    p=bp.word('Sunday',100,541,-.046)
    dx=max(0,abs(sun[0]-x)-z*p.w/200)
    dy=max(0,y+p.y0*z/100-sun[1],sun[1]-y-p.y1*z/100)
    return hypot(dx,dy)-sun[2]
def all_checks():
    placement('story',bp.place_dog,bp.orb)
    placement('badge',port,bp.badge_ball)
    print('minimum sky margin',min((round(sun_gap(t),2),t)for t in range(797,1040)))
    print('earlier nose',min((*assess(bp.place_dog(t),bp.orb(t)),t)for t in range(797,1043)))
    print('profile stand',min((*assess(port(t),bp.badge_ball(t)),t)for t in range(1067,1113)))
if __name__=='__main__':all_checks()
