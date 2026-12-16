"""One continuous passage from the port to the transformed boulevard.

A letterbox-sized opening in the weave frames the street below. Both the
road and the architecture use their original object IDs throughout. Camera
travels from macro-probe to boom. The rings and the music are in one space
when the reflecting surface reaches the city.
"""
from weave import Wire,CENTER,ORIENT
from reservoir import Reservoir
from light import Filaments
from core import *

def zoom(a,b,x):return a*(b/a)**x
def interpolate(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))

PARK=(.0,1.89,-2.46)
def duet(b):
    a=ease(b,55.8,60.03)
    release=ease(b,60.32,64.68)
    turn=3.7*sin(u(b,56.,64.)*pi)
    l=interpolate((-1.49,.12,-.36,17.,-31.,-34.),(-1.485,-.08,-.1,-7.,-82.,-23.),a)
    r=interpolate((1.51,-.14,.47,-11.,-177.,34.),(1.465,.2,.26,12.,-143.,24.),a)
    l=interpolate(l,(-7.47,-2.83,-.78,-7.,-269.,-79.),release)
    r=interpolate(r,(7.47,3.11,-.23,-48.,32.,78.),release)
    return {0:Ry(-turn)@ear(0,*l),1:Ry(turn)@ear(1,*r)}

def glide(b):
    high=ease(b,53.3,56.)
    lift=2.16+1.16*high
    inview=arrive(b,46.34,49.61,2.76)
    turn=ease(b,48.91,55.19)
    pair=ease(b,51.57,55.43)
    a=interpolate((6.83,1.56,.54,-35.,126.,47.),(.02,.0,.06,-10.,40.,31.),inview)
    a=interpolate(a,(1.51,-.14,.47,-11.,-177.,34.),turn)
    left=arrive(b,51.98,55.79,2.61)
    c=interpolate((-8.81,.66,-2.42,25.,95.,-67.),(-1.49,.12,-.36,17.,-31.,-34.),left)
    drift=.142*sin((b-47.)*1.55)*(1.-high)
    p={1:T(0,lift+drift,0)@ear(1,*a)}
    if b>=51.98:p[0]=T(0,lift-drift,0)@ear(0,*c)
    return p

def avenue(b):
    flight=u(b,34.4,47.6)
    boom=ease(b,37.41,44.48)
    crab=ease(b,40.81,44.74)
    lift=ease(b,42.66,47.6)
    bank=(s(b,37.2,41.55)-s(b,41.55,44.41))
    center=s(b,40.76,43.89)
    tilt=mix(10.4-3.1*flight,90.,boom)
    pan=23.*ease(b,37.7,41.22)-23.*crab
    through=ease(b,46.27,49.46)
    level=ease(b,52.4,56.)
    reveal=ease(b,49.91,52.06)
    tilt=mix(tilt,22.-5.6*reveal,through)*(1.-level)
    pan=mix(pan,-11.+18.*reveal,through)*(1.-level)
    tx=mix(-.25*bank,.12-.19*reveal,through)*(1.-level)
    ty=mix(mix(-(1.95-.4*flight+.29*lift),-PARK[1],center),-PARK[1]-1.21-.11*reveal,through)
    ty=mix(ty,-PARK[1]-3.32,level)
    tz=mix(-1.6+4.5*flight,-PARK[2],center)
    target=T(tx,ty,tz)
    d=13.7-1.4*flight
    h=5.47+.47*flight-1.48*lift+.84*bank
    d=mix(mix(d,13.8,through),16.,level)
    h=mix(mix(h,5.63-.48*reveal,through),5.18,level)
    head=.68*s(b,46.7,47.7)-.43*s(b,47.95,49.49)+.134*s(b,50.,51.8)-.384*s(b,53.0,53.96)
    view=T(0,-head,-d)@Rz(7.7*bank)@Rx(tilt)@Ry(pan)@target
    return h,d,view

class Score:
    def __init__(self,lens,city,pods):
        self.lens=lens
        self.city=city
        self.wire=Wire(lens)
        self.oblique=False
        self.needle=True
        self.glass=None
        self.clearance=1.28
        self.pods=pods
        self.water=Reservoir(lens)
        self.lines=Filaments(lens)

    def passage(self,b,t,pulse,bass,harm):
        da=self.lens
        close=ease(b,32.06,36.73)
        close=.33*close+.67*u(b,32.,36.42)**1.11
        sway=sin(pi*u(b,32.,35.65))**1.3
        burn=arrive(b,32.,33.34,2.1)
        # Revisit the actual architecture behind the open weave.
        road=s(b,34.42,35.63)
        light=.27+.31*(1.-s(b,32.28,33.73))
        da.begin(.95,light)
        if road>.0001:
            h,d,v=avenue(b)
            color=s(b,36.49,37.29)
            shape=ease(b,37.93,41.64)
            front=-1.+44.*u(b,36.4,40.85)**1.41
            self.city.draw(t,v,h,d,power=road*(.91-.17*shape),
                           color=color,front=front,shrink=shape,pulse=pulse)
            da.rack(4.8+51.*(1.-s(b,34.62,36.33)),d,1.31)
        if b<36.59:
            h=zoom(1.11936,.0042,close)
            d=zoom(14.,.053,close**.86)
            pitch,pan,bank,x,y=(33.7,-28.4,53.,-.13,.15) if self.oblique else (18.,-15.4,30.,-.078,.113)
            m=R(pitch*sway,pan*sway,-9.035+9.035*s(b,32.,35.73)+bank*sway)@ORIENT@T(*-CENTER)
            m=T(x*sway*h,y*sway*h,0)@m
            if b<34.42:
                self.pods.draw({1:m},h,d,t=t,key=.83+.41*burn,cool=.94+.2*burn,
                    contrast=1.67,rig=9.+15.*sway,pulse=pulse,wire=True)
            excitement=.06+.94*burn
            self.wire.draw(t,h,d,T(0,0,-d),m,signal=u(b,32.,35.6),bass=bass,
                           excitement=excitement,power=1.-s(b,35.83,36.56),pulse=pulse)
            stop=128.*s(b,32.,33.43)*(1.-s(b,34.39,35.12))
            if self.oblique:
                tilt=.013*sway*(1.-2.*s(b,33.23,34.61))
                stop=1.13+184.*s(b,32.01,33.33)*(1.-s(b,34.16,35.22))
                if b<35.18:da.rack(stop,d-.0038-tilt,1.13,minimum=.97/stop)
            elif self.needle:
                # The silicone aperture limits the probe angle. Keep the
                # axis within the bore and transfer the focus onto the
                # first crossing before the weave fills the image.
                floor=.94*(1.-s(b,32.74,33.42))
                opening=max(.99,stop)
                pull=.0049*sway*(1.-2.*s(b,33.28,34.36))
                if b<35.12:da.rack(opening,d-.0038-pull,1.14,minimum=floor/opening)
            elif stop>1.3:da.rack(stop,d-.0038,1.17,minimum=.0)
        return .132+.079*s(b,32.,34.)

    def silk(self,b,h,d,pulse,bass,harm):
        anchor=None; intensity=1.
        if self.glass is not None:
            self.glass.draw(b,h,d,pulse,bass,harm)
            if self.glass.style==1:return
            anchor=self.glass.anchor
            intensity=self.glass.brilliance
        rise=ease(b,53.88,57.49)
        fall=ease(b,61.29,65.34)
        release=ease(b,61.83,64.73)
        finale=ease(b,70.01,71.98)
        disappear=s(b,72.,77.)
        y=-1.87*(1.-rise)-1.59*release-.21*finale
        z=-1.58-.94*release
        if self.glass is not None:z-=2.38*(1.-release)
        arc=-17.+14.*fall
        play=.14+(b-59.59)*.287
        # Move the loop radially away from the eye. Its projection stays
        # registered during the case cut, while the near side of the loop
        # clears the tilted lid instead of entering the rear pocket.
        farther=self.clearance
        ring=T(.0,-.2*farther,d-(d+2.1)*farther)@R(36.,17.,11.)@S(2.07*farther)
        self.lines.draw(play,7,h,d,pose=T(0,y,z)@R(13.,2.,arc),
                        power=rise*(1.12-.54*release-.08*finale)*(1.-disappear)*intensity,pulse=pulse,bass=bass,harm=harm,
                        lines=146,focus=d*mix(1.,farther,finale),width=1.33+.09*finale,hue=.3+.32*finale,
                        spread=1.-.49*release,head=1.15*arrive(b,53.53,56.46,2.),
                        wrap=finale,ringPose=ring,ringTime=b*60./117.,anchor=anchor)

    def tidal(self,b,t,pulse,bass,harm):
        da=self.lens
        da.begin(.95,.27+.38*s(b,46.,55.))
        h,d,v=avenue(b)
        view=v@T(*PARK)
        crest=(b-44.32)*60./117.
        water=-2.08*(1.-ease(b,44.68,47.39))
        if b<46.91:
            vanish=s(b,46.51,46.91)
            self.city.draw(t,v,h,d,power=.74*(1.-vanish),color=1.,shrink=1.,
                           pulse=pulse,crest=crest,water=water,bass=bass,wetContrast=self.water.contrast)
        poses=glide(b) if b>46.34 else {}
        cool=.64+.21*pulse+.13*bass
        rig=-26.+17.*s(b,47.,51.5)-14.*s(b,51.5,56.)
        def actor(camera):
            self.pods.draw(poses,h,d,camera,t=t,key=1.28,cool=cool,contrast=1.66,rig=rig,pulse=pulse)
        if b>43.61:
            self.water.mirror(view,actor if poses else None,water)
            power=(.48+.63*s(b,44.,47.))*(1.-s(b,53.93,55.88))
            self.water.draw(crest,h,d,view,water,amplitude=1.07,pulse=pulse,bass=bass,
                            source=(.13,.14,-1.34,.0),mode=4,rig=.36,power=power,mirrorheight=2.18,
                            blocks=.77*(1.-s(b,44.45,47.15)))
        blur=4.8-2.27*s(b,46.,48.)+6.76*s(b,53.61,56.)
        da.rack(blur,d,1.23)
        if poses:actor(view)
        if b>53.88:self.silk(b,h,d,pulse,bass,harm)
        return .211-.052*s(b,43.,47.4)

    def proof(self,b,t,pulse,bass,harm):
        play=self.passage if b<42. else self.tidal
        bloom=play(b,t,pulse,bass,harm)
        return self.lens.end(t,bloom)
