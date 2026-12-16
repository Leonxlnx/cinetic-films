"""A clocked cut in quarter notes. The chosen exposure is centred on the video frame."""
from resolve import *
from rhythms import exposed,crossing,chooser,exposed_gate,crossing_gate,interaction
from repetitions import ghost,snare_gate,rush_gate,stamp_mask
from typekit import *

TAKES=[0.,4.,5.9,10.99,12.66,18.64,24.,28.,30.,32.,36.,40.06,46.86,52.,54.64,56.,60.,64.,
       68.,72.,76.,78.,80.,83.,85.75,88.,89.,92.,FINISH_THREE,100.]
def shift(a,b,q):return tuple(mix(x,y,q) for x,y in zip(a,b))
def blend(c1,c2,q):
    return Camera(shift(c1.pos,c2.pos,q),shift(c1.aim,c2.aim,q),mix(c1.roll,c2.roll,q),
                  mix(c1.fov,c2.fov,q),mix(c1.iris,c2.iris,q),mix(c1.focus,c2.focus,q))

def intro(b):
    h=(b-INTRO)*T
    slow=max(0.,h)*.256
    rise=.333*(1.-u(b,-.124,INTRO)**1.62)+.341*arrival(slow,.00615,.21,2.03)
    s=Sounding(min(h,0.)+slow,1.,rise,0.,.07*b,.0,1.41)
    c1=Camera((.27,-1.34,.344),(0,0,.113),-5,46,.043)
    c2=Camera((.143,-1.74,.551),(-.012,0,.141),-2,46,.039)
    linger=soft(b,2.2,4.07)
    c3=Camera((.18,-2.571-.081*linger,1.41+.059*linger),(-.651,.11,.225),-8.+.62*linger,56,.017)
    cam=blend(blend(c1,c2,arrival(b,-.19,2.56,1.96)),c3,smooth(b,1.24,3.24,1.86))
    ex=Exposure(gain=1.135,vignet=.39,flash=(.19*pulse(b,.53,.27),.083*pulse(b,.53,.27),.012))
    return cam,ex,s,kit(s,True,26000)
def threed(b):return b<4. or 24.<=b<36. or 52.<=b<68. or 72.<=b<FINISH_THREE

def draw(studio,b,weight,jitter,post_mask=False):
    c=studio.c
    def expose(take):studio.sub(*take(b),weight,jitter)
    if b<4.:
        expose(intro)
        intro_title(c,b,OPENING_ID)
    elif b<5.9:chooser(c,b)
    elif b<18.64:exposed(c,b,1 if b<10.99 else 2 if b<12.66 else 3)
    elif b<24.:crossing(c,b)
    elif b<36.:expose(studio_keys)
    elif b<52.:ghost(c,b,post_mask)
    elif b<56.:expose(repeater)
    elif b<68.:expose(rings)
    elif b<72.:count(c,b)
    elif b<76.:expose(rings)
    elif b<FINISH_THREE:expose(result)
    if b>=92.:closing(c,b)

def shot_limits(b):
    for l,r in zip(TAKES,TAKES[1:]):
        if b<r:return l,r
    return TAKES[-2],100.
# Sample density follows screen travel during a frame of exposure. This protects
# high-contrast type on a whip, while a resting editor can use fewer exposures.
SHUTTER=.49
def ui_motion(b):
    if 5.9<=b<18.64:camera=exposed_gate
    elif 18.64<=b<24.:camera=crossing_gate
    elif 36.<=b<40.06:camera=snare_gate
    elif 40.06<=b<46.86:camera=rush_gate
    else:return 0.
    dt=.5*SHUTTER/(T*FPS)
    left,right=shot_limits(b)
    l=max(left,b-dt);r=min(right-1.e-7,b+dt)
    first=camera(l)[0];last=camera(r)[0]
    # Translation + radial expansion at the four extremes of the gate.
    delta=abs(last.z/first.z-1.)
    x=abs(first.x-last.x)*last.z+960.*delta
    y=abs(first.y-last.y)*last.z+540.*delta
    film=hypot(x,y)
    pen=dist(first.map(interaction(l)),last.map(interaction(r)))
    return max(film,pen)
# Scene-specific shutter angle at 60 fps, in fractions of a frame.
# Shorter, denser exposures preserve separate grains in the macro shots.
def optical(b):
    if b<4.:
        p=1.-soft(b,.63,1.93)
        return 4+round(4*p),mix(.355,.227,p)
    if 24.<=b<36.:
        if b<28.:return 6,.296
        if b<30.:return 7,.224
        if b<32.:return 8,.242
        return 5,.297
    if 52.<=b<56.:
        if b<54.64:return 5,.317
        return 8,.249
    if b<76.:return 5,.306
    if b<78.:return 6,.182
    if b<80.:return 8,.148
    if b<83.:return 6,.19
    if b<85.75:return 5,.258
    if b<88.:return 6,.196
    if b<89.:return 5,.272
    if b<92.:
        p=1.-soft(b,90.68,91.46)
        return 4+round(5*p),mix(.315,.142,p)
    return 4,.362

def shutter(b,width=1920):
    if b>=94.:return 1
    if threed(b):return optical(b)[0]
    if 47.11<=b<48.63:return max(7,round(width/1920.*17))
    if 68.<=b<72.:return 4
    minimum=6 if 7.3<=b<15.78 or 36.<=b<39.72 else 4
    return min(40,max(minimum,ceil(ui_motion(b)*width/(1920.*2.18))))
def photo(studio,sec,samples=0):
    b=sec/T
    lo,hi=shot_limits(b)
    n=samples if samples>0 else shutter(b,studio.w)
    angle=optical(b)[1] if threed(b) else SHUTTER
    if samples<0:
        n=min(abs(samples),max(2,round(n*studio.w/1920.))) if threed(b) else min(abs(samples)*2,max(2,n//2))
    studio.start()
    composite=not threed(b) or b<4. or b>=92.
    post_mask=47.16<=b<47.89
    if composite and n>1:accum=np.zeros_like(studio.ui_data,dtype='f')
    for j in range(n):
        temp=min(hi-1.e-6,max(lo,b+((j+.5)/n-.5)*angle/(FPS*T)))
        offset=((j+.5)/n-.5,((j+1)*.618)%1.-.5) if n>1 else (0.,0.)
        studio.c.clear(0);studio.c.save()
        draw(studio,temp,1./n,offset,post_mask)
        studio.c.restore()
        if composite and n>1:cv.accumulate(studio.ui_data,accum)
    if composite and n>1:cv.convertScaleAbs(accum,studio.ui_data,alpha=1./n)
    if post_mask:stamp_mask(studio.c,studio.ui_data)
    if threed(b):return studio.finish(sec*60.)
    return cv.cvtColor(studio.ui_data,cv.COLOR_BGRA2RGB).tobytes()

