"""AFTER HOURS — original 86-beat director's score and camera blocking.
Distances are centimetres. Times use the recording's 117 BPM master clock.
"""
from core import *
from light import Filaments
from boulevard import Boulevard as City
from phone import Phone
from typeplate import Words
from scorestage import Score,duet
from scoreglass import Glass
from weave import CENTER
from shutter import plan

BEAT=60./117.
FPS=60
LENGTH=round(86*BEAT*FPS)
TAP=20*BEAT
CUTS=[0,4,14,22,32,42,56,72,86]
def zoom(a,b,x):return a*(b/a)**x
def place(i,p):return ear(i,*p)
def blend(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
def sweep(a,b,c,t,breakpoint=.5):
    if t<breakpoint:return blend(a,b,ease(t,0.,breakpoint))
    return blend(b,c,ease(t,breakpoint,1.))
def point(m,q):return (m@vec(*q,1.))[:3]
def atpoint(m,p,q):return T(*(np.array(q)-point(m,p)))@m
def dock(i,slide=0.,openrot=0.):
    r=2*i-1
    return T(1.9081*r,-2.1106+slide,.4151)@Rz(r*(-17.208+openrot))@Rx(-21.245+openrot*.5)@Ry(r*(-46.69+openrot*2.35))@T(-1.867*r,-1.19,.107)

def approach(i,m,curve=True):
    # The upper cavity is wide. Below its shoulder the channel is inclined.
    # Approach the mouth aligned, then follow the long axis of the stem.
    # A C1 blend keeps the turn-in and the final magnetic travel separate.
    r=2*i-1
    wide=s(m,.418,.966)
    cap=.139
    width=.024
    axis=min(m,cap)-max(.0,width-abs(m-cap))**2/(4.*width)
    x=mix(1.456*axis,.78,wide)
    z=mix(-1.908*axis,.21,wide)
    pose=T(x*r,0.,z)@dock(i,4.7*m,23.*wide)
    if not curve:return pose
    # Turn around the charging contact as the head crosses the shoulder.
    # Release the correction as the narrow stem reaches its fitted axis.
    shoulder=(1.-exp(-m/.044))*(1.-s(m,.18,.37))
    origin=point(pose,(1.867*r,1.19,-.107))
    return T(*origin)@R(4.62*shoulder,.0,3.90*shoulder*r)@T(*-origin)@pose

def seat(b,i,guided):
    if not guided:return 1.-s(b,72.3+.54*i,75.71+.46*i)
    landing=2326.+16.*i
    remain=max(.0,landing-b*BEAT*FPS)
    slide=1.-s(b,72.3+.54*i,landing/(BEAT*FPS))
    # The final click coincides with the end of the magnetic capture. Match
    # velocity to the approach before the last 2.5 mm of travel.
    assist=.0287*(1.-exp(-(remain/2.16)**2))*exp(-remain/10.3)
    return slide+assist*(1.-s(remain,10.,26.))

def recoil(frame,contact,tau):
    x=max(.0,(frame-contact)/tau)
    return x*exp(1.-x)

def closing(b,guided=True):
    q=u(b,72,80)
    d=18.
    k=arrive(b,72.,75.3,2.8)
    closure=ease(b,77.37,78.15)
    if guided:closure=.88*closure+.12*u(b,77.37,78.15)**2
    collapse=ease(b,78.23,81.33)
    aim=(.89+.37*arrive(b,72.,73.,3.))*(1.-s(b,73.43,75.2))
    dip=roll=0.
    if guided:
        frame=b*BEAT*FPS
        left=recoil(frame,2326.,1.43)
        right=recoil(frame,2342.,1.43)
        shut=recoil(frame,2404.54,1.73)
        dip=.011*(left+right)+.023*shut
        roll=.089*(left-right)
    parent=T(0.,-.62+1.06*k+.39*closure+2.01*collapse-aim-dip,0.)@R(21.-8.*k-10.*closure-3.*collapse,23.-27.*k+4.*closure,-11.+11.*k+roll)
    poses=case(parent,1.-closure)
    for i in [0,1]:
        r=2*i-1
        movement=seat(b,i,guided)
        if closure<1.:
            poses[i]=parent@approach(i,movement,guided)
    h=mix(11.45,7.31,s(b,73.2,75.24))*zoom(1.,1.64,collapse)
    return h,d,poses,closure,collapse,q

class Film:
    def __init__(self,width=960,samples=4):
        self.lens=Lens(width,samples)
        self.lens.bokeh_depth=True
        self.pods=Pods(self.lens,joined_edges=True)
        self.pods.vehicle_gain=1.04
        self.city=City(self.lens)
        self.scorestage=Score(self.lens,self.city,self.pods)
        glass=self.scorestage.glass=Glass(self.lens)
        glass.style=2
        glass.axis=.74
        glass.scale=.72
        glass.phase=-.94
        glass.gain=.93
        glass.camber=(.26,-.77,.41)
        self.lines=self.scorestage.lines
        self.phone=Phone(self.lens)
        # Rigid camera fit from register.py, measured against Apple's
        # actual volume silhouette. The last exposure is the iPhone's key.
        self.register=(.00340,.06222,24.805,-8.756,9.656,1.06285)
        self.panel=1.17
        self.withdraw=1
        self.guided=True
        self.words=Words(self.lens)
        self.env=None
        if (HERE/'levels.npy').exists():self.env=np.load(HERE/'levels.npy')
    def mood(self,t):
        b=t/BEAT
        pulse=exp(-((b%1.)/.236)**2)+exp(-((1.-b%1.)/.069)**2)
        bass=.72+.21*cos(b*pi/2)
        harm=.64+.15*sin(3.2*t)
        if self.env is not None:
            pos=t*FPS
            i=min(int(pos),len(self.env)-2)
            v=self.env[i]+(self.env[i+1]-self.env[i])*(pos-i)
            pulse=.34*pulse+.66*v[0]
            bass=float(v[1])
            harm=.58+.41*v[2]
        return pulse,bass,harm
    def expose(self,t,locked=None):
        b=max(0.,t/BEAT)
        master=b if locked is None else locked/BEAT
        da=self.lens
        draw=self.pods.draw
        title=self.words.show
        def fil(mode,**kwargs):
            self.lines.draw(kwargs.pop('t',t),mode,pulse=pl,bass=bass,harm=harm,**kwargs)
        pl,bass,harm=self.mood(t)
        bloom=.126;exposure=1.
        if master<4:
            # Outer microphone. A light from the boulevard slides over the enamel.
            q=u(b,0,4)
            release=s(b,2.1,4.)
            p=R(18.-12.*q,162.-23.*q,-52.+14.*q)
            track=vec(-1.879,3.54,-.304)
            m=atpoint(p,track,(.06+.54*q,.09+.12*q,0))
            da.begin(-1.,.31)
            d=9.4
            h=zoom(1.08,1.83,.56*q+.44*release)
            draw({0:m},h,d,t=t,key=.32+.54*s(b,-.7,2.9),warm=1.84,contrast=2.93,rig=-31.+24.*q,
                 street=lookat((.44,2.32,14.),(0,1.94,-3.65),-5.))
            bloom=.132
        elif master<14:
            # One ride. Keep the boulevard and moving vehicles continuous as
            # focus shifts from the street, to air, to the white volume control.
            q=u(b,4.,14.)
            crane=arrive(b,4.,10.4,2.4)
            zoomline=arrive(b,4.,8.15,2.)
            enter=arrive(b,7.44,10.92,2.84)
            exit=ease(b,11.75,14.23)
            pivot=ease(b,12.19,14.03)
            da.begin(-1.)
            view=lookat((.44-.71*zoomline+.78*s(b,7.,14.),6.51-4.18*crane,14.-8.56*q),
                        (.0,1.35+.64*crane,-3.65-4.81*q),-15.+15.*crane+1.11*q)
            power=.65+.11*enter-.28*pivot
            self.city.draw(t,view,5.91-.58*zoomline,12.,power=power)
            da.rack(7.5+17.*enter+15.*pivot,13.-9.*pivot,1.52)
            k=arrive(b,4.,5.46,3.)
            out=s(b,6.85,7.91)
            title('Rush hour.',960,532+22.*(1.-k),177+9*q,k*(1.-out),k='Semibold',tracking=-.037,reveal=1.18*arrive(b,4.,5.33))
            if b>7.44:
                y=sin(u(b,8.,14.)*pi)
                l=blend((-3.83,-5.24,.91,31.,218.,-53.),(-1.41,-.09,-.21,8.,146.,-21.5),enter)
                l=blend(l,(-3.87,-1.37,.1,9.,82.,-67.),exit)
                r=blend((3.83,5.43,-1.06,-29.,-17.,12.),(1.33,.23,.22,-10.,45.,31.),enter)
                # Map the metal end of the right stem to the end of the
                # corresponding white volume capsule in the next shot.
                ratio=.665/(205.*.0125)
                px,py,rx,ry,rz,scale=self.register
                rot=(rx,ry,rz)
                pin=point(R(18.,-12.,9.),(.0,(977.-924.)*.0125*ratio,.0))
                alignment=T(*(pin+vec(px,py,.0)))@R(*rot)@T(-1.867,-1.064,.107)
                target=(*point(alignment,centers[1]),*rot)
                r=blend(r,target,pivot)
                h=zoom(5.85,4.78,enter)*zoom(1.,8.4*ratio*scale/4.78,pivot)
                d=zoom(16.,14.*ratio,pivot)
                left=T(.0,.13*y,.0)@Ry(-7.*y)@place(0,l)
                right=T(.03*y,.08*y,.0)@Ry(4.*y)@place(1,r)
                lit=self.panel*s(b,13.07,13.98)
                draw({0:left,1:right},h,d,t=t,key=1.062+.28*pivot+.81*lit,warm=1.29-.62*pivot-.32*lit,contrast=1.68-.45*lit,rig=-22.+21.*q,
                     street=view,roadpower=1.-pivot)
            bloom=.215-.052*enter
        elif master<22:
            da.begin(-1.)
            q=u(b,14,22)
            k=ease(b,14.15,18.05)
            z=ease(b,20.24,21.64)
            iris=ease(b,21.31,22.025)
            citypower=.49*(1.-s(b,19.92,20.73))
            if citypower>.002:
                self.city.draw(t,lookat((.51,2.33,5.44-1.6*q),(0,1.99,-8.46-1.3*q),1.),5.33,12,power=citypower)
                da.rack(39.,4.,1.52)
            base=zoom(8.4,3.92,k)*zoom(1.,.928,z)
            height=zoom(base,.515,iris)
            ax=320.+6.*q+12.*z
            ay=mix(977.,1088.,k)+2.*z
            tx=blend((18.,-12.,9.),(9.8,-5.,2.8),k)
            tx=blend(tx,(2.,-3.,.21),z)
            pin=s(b,21.38,22.035)
            aim=(486.+(ax-486.)*height/base*(1.-pin),1062.13+(ay-1062.13)*height/base*(1.-pin))
            self.phone.draw(t,TAP,aim=aim,tilt=blend(tx,(0.,0.,0.),pin),height=height,light=1.-.91*k)
            bloom=.059
        elif master<32:
            # The blue arc around the listener becomes the silicone rim.
            # Center, radius, and axis are specified at the same shot boundary.
            q=u(b,22,32)
            recoil=arrive(b,22.,25.27,2.28)
            travel=ease(b,22.31,25.46)
            spin=ease(b,22.27,26.11)
            out=ease(b,29.28,32.)
            dark=1.-(s(b,22.11,23.53) if self.withdraw else s(b,22.94,24.27))
            rad=.518+6.6*u(b,22.,24.5)**1.39
            h=zoom(1.63,5.28,recoil)*zoom(1.,.212,out)
            da.begin(-dark,.27+.31*out)
            if dark>.002:
                camera=lookat((0,2.31,13.),(0,1.92,0))
                if self.withdraw:
                    # The street close to the camera goes dark first. A
                    # moving boundary follows the structures down the road.
                    fade=s(b,22.,23.76)
                    self.city.draw(t,camera,5.,13,power=.75*dark,radius=-1.85+31.7*fade)
                    da.rack(22.+18.*fade,12.,1.37)
                else:
                    self.city.draw(t,camera,5.,13,power=.75*dark)
                    da.rack(23.,12.,1.37,silence=rad/h*14./12.72)
            p=R(-6.7+14.*spin-10.4*q-out*3.6,31.28-159.*spin-18.*q-out*183.,
                (32.*spin+3.1*sin(q*pi))*(1.-out)-4.*out)
            anchor=blend(CENTER,tuple(centers[1]),recoil)
            anchor=blend(anchor,CENTER,out)
            m=atpoint(p,anchor,((2.21-.11*q)*travel*(1.-out),(-.17+.28*q)*spin*(1.-out),.0))
            fine=b>30.39 or b<24.84
            draw({1:m},h,14.,t=t,key=1.12-.29*out,warm=dark*1.52,cool=out*.94+.66*(1.-recoil),contrast=1.67,rig=-12.+21.*q,wire=fine)
            if fine:self.scorestage.wire.draw(t,h,14.,T(0,0,-14.),m,excitement=.06)
            if self.scorestage.needle and b>31.42:
                da.rack(.99,14.-.0038,1.14,minimum=.95*s(b,31.42,31.98))
            if b<24.5 and not self.withdraw:
                fil(4,h=h,d=14,pose=T(.0,.0,1.28),power=3.09*(1.-s(b,23.5,24.5)),spread=rad,lines=48,width=1.57)
            reveal=arrive(b,24.,25.67)
            mask=1.-s(b,28.96,30.05)
            title('Active Noise',155,473+23.*(1.-reveal),141,reveal*mask,'Semibold',-.039,0.,reveal=1.23*reveal)
            reveal=arrive(b,24.38,26.11)
            title('Cancellation.',155,618+23.*(1.-reveal),141,reveal*mask,'Semibold',-.039,0.,reveal=1.23*reveal)
        elif master<42:
            bloom=self.scorestage.passage(b,t,pl,bass,harm)
        elif master<56:
            bloom=self.scorestage.tidal(b,t,pl,bass,harm)
        elif master<72:
            # At the crest the music lifts off the surface. Both halves of
            # the stereo pair are in one continuous rotation into the chord.
            wrap=ease(b,70.01,71.98)
            da.begin(.95-.26*wrap,.65-.14*s(b,62.,68.)-.05*wrap)
            q=u(b,56.,64.)
            h=zoom(5.18,4.82,s(b,56.09,59.56))*zoom(1.,5.72/4.82,ease(b,61.1,66.11))
            h=zoom(h,11.45,wrap)
            d=16.+2.*wrap
            k=arrive(b,64.12,68.11,2.4)
            out=ease(b,69.67,70.94)
            if b<64.72:
                settle=s(b,56.,59.82)
                draw(duet(b),h,d,t=t,key=1.28+.12*settle,cool=.64+.21*pl+.13*bass,
                     contrast=1.66-.13*settle,rig=-23.+11.*settle+13.*s(b,60.,64.),pulse=pl)
            self.scorestage.silk(b,h,d,pl,bass,harm)
            v=arrive(b,63.84,65.53)
            title('Your song',960,338+31.*(1.-v),162+11.*k,v*(1.-out),'Semibold',-.043,reveal=1.23*v)
            v=arrive(b,64.36,66.11)
            title('takes over.',960,514+31.*(1.-v),162+11.*k,v*(1.-out),'Semibold',-.043,reveal=1.23*v)
            bloom=.159+.018*k
        else:
            h,d,poses,closure,collapse,q=closing(b,self.guided)
            da.begin(.69*(1.-collapse),.46-.31*collapse)
            draw(poses,h,d,t=t,key=1.23+.24*collapse,cool=.54*(1.-closure),contrast=1.54,rig=-18.+24.*q-13.*s(b,80,86),led=(.11+1.07*s(b,75.46,76.32))*(1.-.53*collapse),pulse=pl)
            if b<77.:self.scorestage.silk(b,h,d,pl,bass,harm)
            bloom=.124-.055*closure
            logo=arrive(b,79.7,81.56,2.4)
            title('@AirPods Pro 3',960,778+43.*(1.-logo),139.+4.*logo,logo,'Semibold',-.048)
        return dict(t=t,bloom=bloom,exposure=exposure,overlay=self.words.finish)
    def frame(self,t,temporal=1):
        samples=plan(t/BEAT,temporal,FPS,self.lens.w)
        if len(samples)==1:
            kw=self.expose(t)
            return self.lens.end(**kw)
        self.lens.open()
        for i,(offset,weight) in enumerate(samples):
            self.words.queue.clear()
            kw=self.expose(max(0.,t+offset),locked=t)
            if i==len(samples)//2:
                options=kw.copy()
                labels=self.words.queue.copy()
            self.lens.deposit(weight)
        self.words.queue=labels
        options['t']=t
        return self.lens.end(**options,multisample=True)
