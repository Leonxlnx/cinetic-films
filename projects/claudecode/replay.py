"""The result. Playback position and reverse motion derive from the same clock as the music."""
from emboss import *
import bounds
from reprise import volume
from signature import mark_size,finish,QUIET

FIRST=hit(64)
PUNCH=hit(67)
DOWN=hit(PULL)
UP=hit(LET_GO)
RETURN=hit(76)
AGAIN=hit(79)
CHORD=hit(88)

@dataclass(frozen=True)
class Touch:
    lift:float=122.
    radius:float=206.
    pitch:float=23.5
    roll:float=.82
    zoom:float=.274
    surge:float=.0
    foot:float=.0
    enamel:float=.0
    pulse:float=.0
    face:float=.0
    arc:float=.0
    crest:float=.0
    compensate:float=.0
    contact:float=.0

TOUCH=Touch(lift=134.,pitch=45.,radius=146.,roll=1.96,surge=.24,
            enamel=.90,pulse=1.53,face=116.,arc=24.,zoom=.175,
            crest=22.,compensate=1.,contact=1.09)

def travel(t):
    a=160.+position_at(DOWN)*1600.+214.
    b=160.+position_at(UP)*1600.-260.
    return lerp(a,b,wind(DOWN+4.,UP-8.,t,.421,2.24))

def pressure_field(t):
    return travel(t),TOUCH.surge*load(t),106.,TOUCH.foot*load(t)

def face_height(t):
    head=160.+position_at(t)*1600.
    centre,_,radius,_=pressure_field(t)
    peak=2.**(-((head-centre)/radius)**2)
    return load(t)*(TOUCH.face+TOUCH.crest*peak)

def compensation(t,cy,z,pitch,roll):
    # Viewed along the raised normal, the front of the ruler would otherwise
    # travel right into the upper trim. Keep the time readable during the lift.
    if TOUCH.compensate<.001 or load(t)<.0001:return .0
    phi=radians(pitch)
    y=245.7-cy
    def ordinate(depth):
        scale=1.+z*(y*sin(phi)-depth*cos(phi))/2400.
        return z*cos(radians(roll))*(y*cos(phi)+depth*sin(phi))/scale
    return TOUCH.compensate*(ordinate(96.*load(t))-ordinate(face_height(t)))

def grab(t):
    return visible(t,DOWN-3.,DOWN+5.,UP-2.,UP+7.)
def load(t):
    return visible(t,DOWN-1.,DOWN+24.,UP-21.,UP+13.)
def pointer(t):
    p=position_at(t)
    arrive=wind(1894.,1978.,t,.57,2.68)
    capture=wind(2067.,DOWN,t,.47,2.53)
    aim=lerp(.5,p,capture)
    x=lerp(960.,160.+1600.*aim,arrive)+94.*sin(pi*arrive)
    y=lerp(881.6,479.,arrive)-14.*sin(pi*arrive)
    y+=58.*capture+24.*sin(capture*pi)
    if t>=DOWN:
        y+=34.*sin(pi*unit(DOWN,UP,t))**2
    if t>=UP:
        # Return the cursor to the same 04.83 mark. On the second arrival
        # there is no new click. The audio and playhead meet the waiting tip.
        find=wind(UP,2236.,t,.446,2.51)
        immediate=1600.*velocity(position_at,UP,.40)/.40
        x=lerp(160.+1600.*position_at(UP),X,find)
        x+=immediate*(t-UP)*(1.-unit(UP,2236.,t))**3
        y=lerp(537.,479.,find)+35.*sin(pi*find)
    return x,y

def camera(t):
    pressure=load(t)
    if t<PUNCH or t>=RETURN:
        return flat,1.,0.,0.,(X,Y)
    settle=wind(PUNCH,2026.,t,.378,2.28)
    release=wind(UP+4.,RETURN,t,.395,2.37)
    enter=settle*(1.-release)
    base=lerp(1.405+.307*settle,1.515,release)
    z=base+TOUCH.zoom*pressure
    pitch=6.7*enter-TOUCH.pitch*pressure
    roll=-TOUCH.roll*pressure
    x=160.+1600.*position_at(t)
    # Register on the pointer through the hard cuts. Until the drag, projection
    # is stable on the underlying audio and the playhead traverses the print.
    # During the drag the camera's optical axis runs through the actual playhead.
    cx=lerp(lerp(pointer(PUNCH)[0],X,settle),pointer(RETURN)[0],release)
    mark=cx+(x-cx)*base
    y=lerp(lerp(pointer(PUNCH)[1],536.,settle),pointer(RETURN)[1],release)+TOUCH.arc*pressure
    cy=lerp(lerp(pointer(PUNCH)[1],470.,settle),pointer(RETURN)[1],release)
    y+=compensation(t,cy,z,pitch,roll)
    pl=stage(mark,y,z,pitch=pitch,roll=roll,ox=x,oy=cy,focus=2400.)
    return pl,z,pitch,roll,(mark,y)

def front_depth(t,x):
    dx=x-160.-1600.*position_at(t)
    return face_height(t)*2**(-(dx/(333.+TOUCH.radius*.4))**2)

def overhead(t,x,item=None):
    pl,z,pitch,roll,pivot=item or camera(t)
    depth=front_depth(t,x)
    if depth<.001:return pl
    return raise_on(pl,normal_vector(z,pitch,roll,pivot,2400.),depth)

def pointer_screen(t):
    x,y=pointer(t)
    return overhead(t,x)(x,y)

def lifted_ticks(c,t,pl,z,pitch,roll,pivot):
    # The ruler is pressed into the same foreground surface as the pointer.
    # Move each ten-pixel tick on the local normal with a broad falloff.
    normal=normal_vector(z,pitch,roll,pivot,2400.)
    for i in range(161):
        x=160.+10.*i
        h=18. if i%10==0 else (12. if i%5==0 else 7.)
        depth=front_depth(t,x)
        p=raise_on(pl,normal,depth)
        if -6.<p(x,304.)[0]<W+6.:
            c.rect(x,307.6-h*.5,1.84,h,'B0ABA0',plane=p)

@dataclass(frozen=True)
class Handle:
    shutter:float=.0
    thickness:float=.55
    sheen:float=.0
    ink:str='B53918'

HANDLE=Handle(.18,1.13,.68,'A62F15')

def unproject(plane,point):
    p,a,b=plane.p,plane.a,plane.b
    u,v=point
    h=a[0]-u*a[2]
    i=b[0]-u*b[2]
    j=a[1]-v*a[2]
    k=b[1]-v*b[2]
    s=u*p[2]-p[0]
    r=v*p[2]-p[1]
    det=h*k-i*j
    return (s*k-i*r)/det,(h*r-s*j)/det

def exposure_at(t,plane,window):
    # The upper and lower ends move differently as the camera tilts. Project
    # both into the drawing at the centre of exposure to recover local travel.
    def at(f):
        x=160.+position_at(f)*1600.
        layer=overhead(f,x)
        hi=unproject(plane,layer(x,289.6))
        lo=unproject(plane,layer(x,785.6))
        return .5*(hi[0]+lo[0]),hi[1],lo[1],.0
    return movement(at,t,window)

def hover_line(t):
    return clamp((pointer(t)[0]-160.)/1600.),ramp(1927.,1936.,t)*float(t<DOWN or t>=UP)

def printing_mark(c,a,t,style):
    p=position_at(t)
    x=160.+1600.*p
    force=load(t)
    top=overhead(t,x)
    travel=exposure_at(t,top,style.shutter) if style.shutter>.001 else (.0,.0,.0,.0)
    a.ui(p,y=537.6,plane=top,solo=1.,ruler=0.,pen=4.+style.thickness*force,
         drag=grab(t),pin=mix(UI_PIN,style.ink,force),hover=hover_line(t),
         handle=style.sheen*force,pin_motion=travel)

def print_player(c,a,t,style=HANDLE):
    p=position_at(t)
    px=160.+1600.*p
    stroke=grab(t)
    force=load(t)
    pl,z,pitch,roll,pivot=camera(t)
    hover=hover_line(t)
    c.world(PAPER_UI,shade=.0,grain=.002)
    if t<PUNCH or t>=RETURN:
        header(c,p*BEAT*LENGTH,pl=pl)
        transport(c,pl=pl,pause=ramp(1858.,1866.,t)*(1.-stroke),
                  press=crest(1855.,1861.,1872.,t),hover=1.-ramp(1919.,1926.,t))
    if force<.001:
        edge=1600.*velocity(position_at,t,.33)
        a.ui(p,y=537.6,plane=pl,drag=stroke,pin_motion=(edge,.0,.0,.0),hover=hover)
    else:
        lifted_ticks(c,t,pl,z,pitch,roll,pivot)
        signed(c,a,p,pl,zoom=z,pitch=pitch,roll=roll,pivot=pivot,focus=2400.,
               press=force,height=TOUCH.lift,radius=TOUCH.radius,shine=px-31.,
               polish=force,grip=stroke,flash=pressure_field(t),enamel=TOUCH.enamel,pulse=TOUCH.pulse,
               bridge=(face_height(t),TOUCH.contact))
        if style.shutter<.001:printing_mark(c,a,t,style)

def play(c,a,t,style=HANDLE):
    p=position_at(t)
    stroke=grab(t)
    force=load(t)
    pl,z,pitch,roll,pivot=camera(t)
    tx,ty=pointer(t)
    cap=overhead(t,tx,(pl,z,pitch,roll,pivot))
    hover=clamp((tx-160.)/1600.)
    follow=ramp(1927.,1936.,t)
    if force>.001:
        movement=velocity(lambda f:camera(f)[4][0],t,1.)
        taps=3 if abs(movement)<9. else 5
        c.shutter(lambda f,dt:print_player(c,a,f,style),t,.328,taps)
        if style.shutter>=.001:printing_mark(c,a,t,style)
    else:
        print_player(c,a,t)
    if follow>.001:
        tag(c,tx,289.6,hover*LENGTH*BEAT,follow,-5.*(1.-follow),plane=cap)
    shade=visible(t,PUNCH,1990.,2179.,RETURN)
    if shade>.0:
        iz=velocity(lambda f:camera(f)[1],t,.345)/z if force<=.001 else .0
        focal_x=cap(tx,289.6)[0]
        c.lens((1.,.0,focal_x,6.9*shade+2.3*force),shift=(.0,.0,iz,.0),
               spot=(focal_x,Y,107.,697.),grain=.0017)
    x,y=cap(tx,ty)
    vx=velocity(lambda f:pointer_screen(f)[0],t,.37)
    vy=velocity(lambda f:pointer_screen(f)[1],t,.37)
    if abs(vx)+abs(vy)>40. or t in (PUNCH,RETURN):vx=vy=0.
    if DOWN<=t<UP:
        cursor(c,x,y,59.*z,shape='scrub',press=.85,blur=(vx,vy))
    else:
        cursor(c,x,y,65.*z,press=crest(1855.,1861.,1872.,t),blur=(vx,vy))


def resolve(c,a,t):
    if t<2529.:volume(c,a,t)
    else:c.world(PAPER_UI,shade=0.,grain=0.)
    finish(c,t)

def show(c,a,t):
    if t<FIRST:bounds.show(c,a,t)
    elif t<=AGAIN:play(c,a,t)
    elif t<2437.:volume(c,a,t)
    else:resolve(c,a,t)

