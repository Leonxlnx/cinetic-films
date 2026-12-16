"""Cymatics. A view from inside the grains, a 7-lobed pattern, 16 spokes
and an overhead resolve into the exact proportions of Ableton's mark.
"""
from resonator import *
from typekit import title,rr,PAPER,BLACK,mark,xf
from rhythms import kerned,YELLOW,BG

DEST_DIST=2.94
DEST_FOV=44.
DEST_WIDTH=1920.*(45.*.0295)/(2.*tan(radians(DEST_FOV*.5))*DEST_DIST)
def dust_camera(b):
    if b<78.:
        t=advance(b,76.,78.)
        aim=(.044-.13*t,-.127-.058*t,.104+.031*t)
        return orbit(aim,1.235-.446*t,27.-43.*t,5.61+5.4*t,3.-8.*t,46.-4.25*t,.029)
    if b<80.:
        t=advance(b,78.,80.)
        aim=(.12-.19*t,-.412+.128*t,.049-.012*t)
        return orbit(aim,.426+.078*t,-14.+37.*t,24.-8.*t,-8.+15.*t,42.,.019)
    if b<83.:
        t=advance(b,80.,83.)
        radial=.31+.69*arrival(b,80.,83.,2.43)
        aim=(.063-.14*t,-.065,.104)
        return orbit(aim,.571+1.53*radial,45.-59.*t,6.+31.*t,-3.+13.*t,49.-7.*t,.024-.009*t)
    if b<85.75:
        t=advance(b,83.,85.75)
        return orbit((0.,0.,.016),3.417+.24*t,-25.+18.*t,76.+12.9*t,-7.+8.*t,47.,.012)
    if b<88.:
        t=advance(b,85.75,88.)
        return orbit((.276-.107*t,.144-.061*t,.013),1.389-.324*t,-54.+83.*t,21.+27.*t,7.-17.*t,44.,.024-.012*t)
    t=smooth(b,88.,91.82,1.77)
    return orbit((.0,.0,.024*(1.-t)),mix(3.685,DEST_DIST,t),13.*(1.-t),mix(56.5,89.999,t),
                 10.*(1.-t),mix(48.,DEST_FOV,t),.016*(1.-t))

def symphony(b):
    h,m=striker_clock(b)
    cam=dust_camera(b)
    gold=.55*soft(b,88.36,91.87)+.45*u(b,88.36,91.87)
    power=(1.-gold)*(.89+.106*sin(b*pi*.5)**2)
    exits=soft(b,80.,81.6)
    harmonic=soft(b,75.91,77.64)+soft(b,80.,83.17)+soft(b,84.86,86.53)+soft(b,87.74,89.)
    boost=soft(b,75.9,76.72)*(1.-soft(b,80.03,82.64))
    t=(.48*76.)+.58*(b-76.)
    size=1.162+.105*gold-.19*boost
    s=Sounding(h,power,m+exits*1.81,gold,t,1.,size,harmonic=harmonic,boost=boost)
    ex=Exposure(gain=1.078,vignet=.393,flash=(.119*pulse(h,.019,.079),.031,.003),
                key=(-.628,.676,.774),extent=2.52)
    # This gate stays inside the last ring of keys.
    return cam,ex,s,kit(s,b<81.6,142000)

def count(c,b):
    rr(c,0,0,1920,1080,0,YELLOW)
    for i,(n,r) in enumerate(((7,1),(16,3))):
        y=321+i*424
        digit=playhead(display_beat(b),r)
        hit=attack(b,r,width=.49)
        z=333.+12.*hit if i==0 else 307.+11.*hit
        x=246.
        kerned(c,str(n),x,y,z,BLACK,'Jost740',-.036)
        left=494.
        gap=(1784.-left)/n
        for j in range(n):
            held=bool(velocity(b,r,j))
            active=digit==j
            late=tail(b,onsets(r,j))
            next_=before(b,onsets(r,j))
            body=1.-arrival(late,0.,.497,2.4)
            press=max(body,soft(.142-next_,0.,.142))
            h=191.+91.*press+39.*active
            ink=BLACK if held else (0x4C3200 if active else 0xD59400)
            rr(c,left+gap*j,y-h*.5,gap-13.,h,0,ink)

