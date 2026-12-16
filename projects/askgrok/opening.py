"""The Grok Bot conversation moves through an inline mention.

Time is a floating frame at 60 fps. All metrics are in 1920 × 1080 layout units.
The four lines seen peripherally at first are the four actual thread entries.
"""
from conversation import *
from movement import *

ICE=0x7cc6f8
HIGHLIGHT=0x12374a
MEDIUM=0x96969c
OUTLINE_DARK=0x626368
CHAT=0xececed

def grey(level):
    x=round(bound(level)*255)
    return (x<<16)|(x<<8)|x

def moving_words(pg,t,run,rgb,where,exposure=.295,maximum=28.):
    return travel(pg,t,where,lambda g:g.text(run,rgb),run.ink,exposure,maximum=maximum)

def pickup(u,begin,duration=15.,dx=37.,dy=3.,wait=0.):
    # Quickly traverse the first 80% of the distance and spend more time on the last 20%.
    q=1.-finish(u,begin+wait,begin+wait+duration,3.8)
    return Motion(q*dx,q*dy,opacity=smooth(u,begin+wait,begin+wait+duration*.48))

@lru_cache(maxsize=32)
def fixed(copy,size=84.,x=960.,y=540.,face='reader'):
    return words(copy,size,x,y,face)

INTRO_CUT=84.
GREET=fixed(MEET,90.,960.,540.)
INTRO=fixed(TEAM,84.,960.,537.)
PROMISE=INTRO.select('your AI teammate')
LEAD_SPACE=960.-PROMISE.anchor()[0]

def title_loc(u,i):
    a=1.-finish(u,-2.,20.,3.94)
    if not i:x,level=-6.*a,1.
    else:
        delay=7. if i==2 else 0.
        x=58.*a+delay*(1.-finish(u,1.,19.,2.8))
        level=.58+.42*smooth(u,-3.+delay,9.+delay)
    departure=curve(u,(58.,0.),(74.,-6.,-.8),(83.,-16.,-1.6),(93.,-43.))
    return Motion(x+departure,0.,1.,level)

# Cut on a downstroke. Preserve the first visible left edge to subpixel precision.
ARRIVAL=title_loc(INTRO_CUT-1.,0).box(GREET.ink)[0]-INTRO.ink[0]-LEAD_SPACE

def intro_loc(u,i):
    if i<2:
        x=curve(u,(82.,ARRIVAL+10.,-5.),(84.,ARRIVAL,-4.5),
                (89.,4.,-1.4),(100.,0.))
        a=Motion(x,0.,1.,.68+.32*smooth(u,83.,93.) if i else 1.)
    else:
        start,travel=((90.,44.),(129.,38.),(138.,41.))[i-2]
        a=pickup(u,start,16.,travel,1.)
    dx=LEAD_SPACE*(1.-soft(u,117.,150.))
    dy=-76.*smooth(u,197.,230.)
    return Motion(a.x+dx,a.y+dy,1.,a.opacity*(1.-smooth(u,200.,218.)))

def opening_copy(pg,t):
    if t>=218.:return
    if t<INTRO_CUT:
        for i,chunk in enumerate(('Meet','Grok','Bot,')):
            moving_words(pg,t,GREET.select(chunk),WHITE,lambda u:title_loc(u,i),.33)
    else:
        for i,chunk in enumerate(('your','AI','teammate','in','Slack.')):
            moving_words(pg,t,INTRO.select(chunk),WHITE,lambda u:intro_loc(u,i),.31)

@lru_cache(maxsize=24)
def compact_parts(item):
    stamp=left(item.time,0.,0.,24.)
    actor=left(item.user.name,140.,0.,30.,'sender')
    run=left(item.body,actor.ink[2]+15.,0.,30.)
    return stamp,actor,run

def compact_draw(plate,item,rgb=WHITE,time=0x939399,actor=None):
    a,b,c=compact_parts(item)
    plate.text(a,time)
    plate.text(b,rgb if actor is None else actor)
    plate.text(c,rgb)

def compact_live(pg,t,item,at,exposure=.29,*,invert=False,focus=1.,sample=None):
    a,b,c=compact_parts(item)
    bounds=(-2.,-30.,c.ink[2]+2.,10.)
    if sample is None:sample=c.anchor()
    if invert:
        paint=(0x1d1c1d,0x676769,None)
    else:
        paint=(grey(.54+.46*focus),grey(.41+.13*focus),
               blend(0x656568,0xd4d4d7,focus))
    travel(pg,t,at,lambda g:compact_draw(g,item,*paint),bounds,exposure,sample=sample)

# A single moving conversation. The axis is the baseline of the line in focus.
# The opening separates the parent from the three replies, before they take turns.
ENTRY=(241.,277.,327.,379.)
PAD=(0.,208.,336.,464.)
TOP=(37.,89.,124.,151.)

def field_base(t):
    # Avoid four identical starts and stops. Glide by the contact position.
    return curve(t,(220.,604.),(241.,568.,-.81),(252.,561.,-1.23),
                 (266.,403.68,-10.65),(277.,360.,-.72),(298.,352.,-.37),
                 (314.,312.64,-7.04),(327.,232.,-.74),(349.,223.,-.31),
                 (365.,178.24,-7.808),(379.,104.,-.72),(405.,96.))

def thread_x(t):
    return curve(t,(221.,345.),(242.,328.,-1.6),(277.,256.,-.6),
                 (290.,254.),(327.,280.,1.4),(379.,340.,.3),(405.,350.))

def rail(t,i):
    q=smooth(t,198.,243.)
    factor=2.56
    y=field_base(t)+PAD[i]
    if t>=243.:return Motion(thread_x(t),y,factor)
    start=TOP[i]
    lead=smooth(t,start,start+35.)
    east=1. if i in (0,3) else -1.
    front_x=(270.,185.,196.,230.)[i]
    front_y=(163.,866.,1024.,1184.)[i]
    earlier=(1.-lead)
    x=front_x+east*893.*earlier+east*(t-196.)*.46
    outer=front_y+(t-187.)*(-.87 if i==0 else .87)+earlier*(118. if i else -126.)
    alpha=(.56,.55,.49,.42)[i]*smooth(t,start,start+31.)
    return Motion(interp(x,thread_x(t),q),interp(outer,y,q),interp(2.42,factor,q),
                  interp(alpha,1.,q))

def focus_value(t,i):
    # Reach full contrast before each actual contact at the reading position.
    begin=(211.,251.,304.,355.)[i]
    stop=(253.,306.,358.,405.)[i]
    pickup=1. if i==0 else smooth(t,begin,begin+19.)
    return pickup*(1.-smooth(t,stop,stop+20.) if i<3 else 1.)

def header_pos(u):
    line=rail(u,0)
    alpha=smooth(u,222.,241.)*(1.-smooth(u,252.,273.))
    # Attach the rule to the moving parent, never to its future destination.
    return Motion(line.x-9.,line.y-355.+26.*(1.-alpha),2.12,alpha)

def rail_header(pg,t):
    if not 222.<t<273.:return
    def draw(plate):
        plate.label('Thread',0.,18.,31.9,'sender',CHAT)
        plate.label('#launch',0.,56.,21.75,'message',MEDIUM)
        width=620.
        for s in (-1,1):
            plate.rule(width-21,23+s*11.7,width+3,23-s*11.7,MEDIUM,3.54)
        plate.rule(0.,87.,width,87.,0x39393c,1.9,square=True)
    travel(pg,t,header_pos,draw,(-3.,-17.,630.,90.),.34)

def rule_pos(u):
    k=soft(u,207.,245.)
    y=interp(680.,field_base(u)+.41*PAD[1],k)
    x=interp(215.,thread_x(u),k)
    return Motion(x,y,interp(2.4,2.13,k),
        smooth(u,150.,175.)*(1.-smooth(u,346.,379.)))

def response_rule(pg,t):
    if t<=149. or t>=380.:return
    def draw(b):
        label=b.label('3 replies',0.,8.1,20.,'message',MEDIUM)
        lo=label.ink[2]+18.
        end=interp(lo,618.,finish(t,161.,206.,2.85))
        if end>lo:b.rule(lo,1.,end,1.,0x535357,1.38)
    travel(pg,t,rule_pos,draw,(-2.,-14.,628.,19.),.32)

def early_thread(pg,t):
    if t<36.:return
    for i,item in enumerate(HISTORY):
        if t<TOP[i]:continue
        focus=focus_value(t,i)
        def travel_line(u):
            pos=rail(u,i)
            level=.42+.58*focus
            return replace(pos,opacity=pos.opacity*interp(1.,level,smooth(u,214.,246.)))
        compact_live(pg,t,item,travel_line,.34,focus=interp(.71,focus,smooth(t,206.,246.)))
    rail_header(pg,t)
    response_rule(pg,t)

@lru_cache(maxsize=4)
def centre_offset(face='reader'):
    center=words('@',1000.,0.,0.,face).opening(aspect=4.8,resolution=550).center
    return center[0]*.001,center[1]*.001

def big_at(size,x=960.,y=540.,face='reader'):
    u,v=centre_offset(face)
    return words('@',size,x-u*size,y-v*size,face)

def apart(u,i):
    home=rail(405.,i)
    px=(186.,666.,-47.,464.)[i]
    py=(109.,254.,852.,1027.)[i]
    factor=(2.66,2.38,2.71,2.65)[i]
    side=(-1.,-1.,1.,1.)[i]
    displacement=(u-461.)
    tx=px+side*15.*displacement
    ty=py+side*4.3*displacement
    q=smooth(u,405.,454.)
    amount=interp((.42,.42,.42,1.)[i],(.33,.39,.61,.41)[i],q)
    amount*=1.-smooth(u,477.,531.)
    return Motion(interp(home.x,tx,q),interp(home.y,ty,q),
                  interp(home.k,factor,q),amount)
