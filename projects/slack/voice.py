"""Voice impressions. Two editors, two ink colors, contours from the actual type."""
from studio import *
from pressure import rake

ORANGE=(0xFFAD83,0xF75258,0xFF8C6E,0xFFCD84)
AZURE=(0x95DDF8,0x658FEF,0x62C2FE,0xC5F6F9)
FROST=0xfffcfa
MULBERRY=0x311134
HOME='plusjakartasans'
WEIGHT=525
TRACK=-.033
SPACE=.005
def say(text,size=138,weight=WEIGHT,tracking=TRACK,face=HOME,word=SPACE):
    return shape(text,size,weight,face,tracking,36,word)

def voiceheight(q,t,right=False):
    # q measures distance from the mouth, in units of one stroke.
    # The answer is syncopated and pitched higher.
    if not right:
        root=sin(1.48*q+.24*t)
        env=.75*bump((q-5+2*cos(t*.18))/4.3)+.36*bump((q-14+.9*cos(t*.31))/3.1)
        env+=.17*bump((q-20)/2.6)
        air=.11+.78*bump((t-8)/5.7)+.62*bump((t-25)/6)
    else:
        root=sin(.85*q-.18*t)
        env=.93*bump((q-4.1-1.6*sin(t*.17))/4.7)+.52*bump((q-14+1.6*sin(t*.21))/4.8)
        env+=.16*bump((q-18)/5.6)
        air=.23+.59*bump((t-5)/4.2)+.9*bump((t-18)/6.7)+.79*bump((t-31)/8)
    return (.55+.46*root**2)*(.72+.28*cos(q*.26+t*.32)**2)*env*air

def inkspur(c,x,middle,rad,w,ink,tint=1,fine=0,under=MULBERRY):
    if rad<.21 or w<.17:return
    top=middle-rad;h=2*rad
    # In the macro, two return strokes describe the rolled ink edge.
    r=min(w*.5,rad)
    box(c,x-w*.5,top,w,h,ink,r)
    if h>w*2.35 and w>6 and fine>.015:
        lid=min(h*.31,w*(.9+fine*1.94))
        a=fine*.68
        line(c,(x-w*.2,top+w*.56),(x-w*.2,top+lid),FROST,w*.119,a)
        if fine>.34:
            n=min(8,int((h*.47-w*.55)/(w*.25)))
            for i in range(n):
                y=top+h-w*.54-i*w*.25
                z=1-i/(n+.01)
                r=w*(.041+.055*z)
                disc(c,x+.19*w,y,r,under,a*.63*z)
                disc(c,x-.16*w,y-w*.042,r*.81,under,a*.87*z)

def foil(c,x,middle,rad,w,ink,sign,bias=1,bg=MULBERRY):
    '''A thin rolled impression viewed in oblique light.'''
    if rad<.2 or w<.2:return
    h=2*rad;top=middle-rad;end=middle+rad
    if h<w*1.7:return inkspur(c,x,middle,rad,w,ink,fine=0,under=bg)
    slant=sign*w*.196*bias
    r=w*.442
    outline=path([(x-w*.5,top+r),(x-w*.5,top,x,top),(x+w*.49,top,x+w*.49,top+r),
        (x+w*.49,top+.58*rad,x+w*.49+slant,end-.68*rad,x+w*.49+slant,end-r),
        (x+w*.49+slant,end,x+slant,end),(x-w*.5+slant,end,x-w*.5+slant,end-r),
        (x-w*.5+slant,end-.68*rad,x-w*.5,top+.58*rad,x-w*.5,top+r)],True)
    gleam=blend(ink,FROST,.6*bias)
    shadow=blend(ink,bg,.34*bias)
    p=linear((x-w*.5,top),(x+w*.5,top-slant*w/h),[shadow,ink,gleam,ink,ink,shadow],[0,.16,.28,.45,.83,1])
    mark(c,outline,p)
    if bias>.3 and h>w*3.2:
        n=min(7,int(rad/(w*.42)))
        for i in range(n):
            t=1-i/(n+.02)
            disc(c,x+.13*w+slant,end-w*(.44+i*.29),w*(.03+.086*t),bg,bias*t*.59)
            disc(c,x-.18*w+slant,end-w*(.52+i*.29),w*(.04+.041*t),bg,bias*t*.58)

def column(c,mode,x,cy,r,w,ink,dir,fine,bg):
    if mode==1:foil(c,x,cy,r,w,ink,dir,fine,bg)
    elif mode==0:inkspur(c,x,cy,r,w,ink,fine=fine,under=bg)
    else:box(c,x-w*.5,cy-r,w,2*r,ink,min(w*.49,r))

def pressure_front(t,x,local_y,local_h,local_w,mode):
    # The insertion point sends pressure in both directions. Each ridge
    # follows the same disturbance with a delay proportional to distance.
    # A secondary attack travels off the opposite side of the ink.
    if mode==0 or t>=14.5:return local_y,local_h,local_w
    coord=abs(x)/883.
    start=.13+6.78*coord**1.07
    age=t-start
    if age<=0.:return 0.,0.,0.
    phi=x*.021-t*.59
    envelope=ease(coord,1.,.844)
    tip=ease(age,0.,1.16)
    if mode==1:
        energy=213.*bump((age-1.6)/1.37)+105.*bump((age-4.9)/2.21)
        energy+=110.*bump((age-8.45)/1.27)+35.
        weight=.68+.21*cos(phi)**2+.13*sin(.078*x+.39*t)
        rise=15.*sin(.017*x+.38*t)
    else:
        energy=246.*bump((age-1.53)/.93)+136.*bump((age-3.75)/1.02)
        energy+=162.*bump((age-7.5)/1.63)+44.
        weight=.61+.23*cos(phi)**2+.17*sin(.055*x+.38*t)
        rise=17.*sin(.0214*x+.28*t)
    e=tip*envelope
    recover=ease(t,6.91,14.4)
    blend_y=mix(e*rise,local_y,recover)
    blend_h=mix(weight*e*energy,local_h,recover)
    blend_w=mix((5.5+5.33*sqrt(e))*ease(e,0.,.28),local_w,recover)
    return blend_y,blend_h,blend_w

def speaking_ink(c,word,t,flight,pressure,*,pitch=16,mode=1,bg=MULBERRY,fg=PAPER,parts=None,palette=(ORANGE,AZURE),motion=1,charge=0):
    '''Outline exchange at the baseline. Initially a double-sided sound.
    At completion every ridge converges to the exact ink of the line.
    All geometry is in optical coordinates relative to the center of the run.'''
    if flight>=1:
        word.draw(c,0,0,fg)
        return
    tracks=rake(word,pitch)
    half=word.w*.5;reach=half+pitch*1.15
    bend=2.1*pitch
    active=4.5*pitch
    front=mix(-reach-active,reach+active,flight)
    snap=front-active
    xlo=-half-2
    if snap>xlo:
        with save(c):
            crop(c,xlo,-440,snap-xlo,880,0,False)
            word.draw(c,0,0,fg)
    for j,(x,parts) in enumerate(tracks):
        left=x-pitch*.5;right=x+pitch*.5
        if right<=snap:continue
        p=ease(x,front+active*.35,front-active*.76)
        if p>=.9998:
            if right>max(left,snap):
                with save(c):
                    crop(c,max(left,snap),-440,right-max(left,snap),880,0,False)
                    word.draw(c,0,0,fg)
            continue
        rel=x/reach
        side=1 if x>=0 else 0
        q=abs(x)/pitch
        vibrato=.43+.11*cos(.69*j+t*.3)+.21*bump((q-10+3*cos(t*.37))/5)
        interp=cos(t*.16-j*.37)
        rad=(30+pressure*192*vibrato)*(1+.12*interp)
        center=sin(j*.32+t*.32)*7.4*pressure
        w=pitch*(.71+.28*p)
        if charge:center,rad,w=pressure_front(t,x,center,rad,w,charge)
        kside=.43+.31*cos(j*.37+t*.29)+.15*interp
        tone=stops(kside,palette[side])
        spice=blend(tone,fg,p**2*.91)
        if not parts or p<.001:
            rr=rad*(1-p)
            column(c,mode,x,center,rr,w,spice,interp,1-p,bg)
        else:
            den=sum(y-v for v,y in parts)
            cum=0.
            for a,b in parts:
                lo=mix(center-rad+cum*2*rad/den,a,p)
                cum+=b-a
                hi=mix(center-rad+cum*2*rad/den,b,p)
                column(c,mode,x,(lo+hi)*.5,(hi-lo)*.50,w,spice,interp,1-p,bg)

def flank(c,sign,x,y,time,amt,level=1,span=563,pitch=17,mode=1,bg=MULBERRY,palette=None,charge=0,extract=None):
    if level<.002 or (amt<.001 and not charge):return
    side=sign>0
    if palette is None:palette=AZURE if side else ORANGE
    n=max(1,int(span/pitch))
    for j in range(1,n+1):
        p=(j-1)/n
        tap=ease(p,amt+.01,amt-.19)
        col=stops(.43+.31*sin(.47*j+.19*time)+.15*cos(.57*j+.277*time),palette)
        env=voiceheight(p*23,time,side)
        h=(8+223*env)*tap*level*ease(p,1,.80)
        k=(.61+.28*cos(time*.09+p*6)**2)
        center=y+(sin(j*.71+time*.15)*9+cos(p*5+time*.32)*7)*amt*level
        xx=x+sign*(j*pitch+8)
        w=pitch*(.72+.013*k)*mix(.63,1,min(1,h/23))
        if charge:center,h,w=pressure_front(time,xx,center,h,w,charge)
        shape=(xx,center,h,w,col,sin(j*.48+time*.21)*sign,k,bg)
        if j==1 and extract is not None:
            extract.append(shape)
        else:
            column(c,mode,*shape)

def aperture(c,t,mode=1,charge=1):
    txt=say('Talk',300)
    # A pulse travels out from the insertion point before the word is whole.
    flight=swing(t,2.4,17.1,.47,1.52,1.61)
    power=1.-ease(t,13,22)
    front=out(t,.85,10.5,1.82)
    direct=txt.w*.5+5
    strength=ease(t,-.5,5)
    field=7+936*front
    if charge:
        speaking_ink(c,txt,t,flight,power,pitch=15,mode=mode,charge=charge,fg=0xFFFAF1)
    elif t>.7:
        with save(c):
            v=120+390*ease(t,.7,2.4)
            crop(c,-field,-v,field*2,2*v,0,False)
            speaking_ink(c,txt,t,flight,power,pitch=15,mode=mode)
    flank(c,-1,-direct,0,t,ease(t,1.2,12.6),strength,span=879-direct,pitch=15,mode=mode,charge=charge)
    flank(c, 1, direct,0,t,ease(t,2.9,11.3),strength,span=879-direct,pitch=15,mode=mode,charge=charge)
    caret=1.-ease(t,1,6)
    if caret>0:
        box(c,-8,-112,16,224,FROST,5,caret)

def specimen():
    s,c=page(W*2,H*2,.356,MULBERRY)
    for col in [0,1]:
        for row,t in enumerate((10.,18.)):
            with save(c,CX+W*col,CY+H*row):
                aperture(c,t,mode=col)
    export(s,D/'cache'/'speaker.png')
if __name__=='__main__':specimen()
