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

def opening_copy(pg,t):
    if t<87:
        title=fixed(MEET,90.,960.,540.)
        for partname,first in [('Meet',-6.),('Grok',6.),('Bot,',16.)]:
            if t<first:continue
            def font_pose(u):
                flash=pickup(u,first,19.,44.,(5. if first>0. else 0.))
                depart=smooth(u,65.,88.)
                return Motion(flash.x-76.*depart,flash.y-.8*depart,
                              opacity=flash.opacity*(1.-smooth(u,69.,81.)))
            moving_words(pg,t,title.select(partname),WHITE,font_pose)
    if 73<t<240:
        statement=fixed(TEAM,84.,960.,537.)
        lead=statement.select('your AI teammate')
        block=(lead.ink[0]+lead.ink[2])*.5
        for partname,first,distance in [
                ('your',76.,49.),('AI',86.,41.),('teammate',97.,51.),
                ('in',132.,31.),('Slack.',140.,44.)]:
            if t<=first:continue
            def pose(u):
                s=pickup(u,first,16.,distance,1.)
                q=(1.-soft(u,117.,150.))*(960.-block)
                lift=smooth(u,197.,230.)
                return Motion(q+s.x,s.y-76.*lift,opacity=s.opacity*(1.-smooth(u,200.,218.)))
            moving_words(pg,t,statement.select(partname),WHITE,pose)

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
ENTRY=(242.,291.,347.,396.)
PAD=(0.,234.,379.,524.)
TOP=(37.,89.,124.,151.)

def field_base(t):
    return curve(t,(218.,568.),(260.,568.),(277.,335.),(307.,334.),
                    (327.,188.),(360.,188.),(379.,43.),(410.,43.))

def thread_x(t):
    return curve(t,(221.,316.),(254.,302.),(279.,179.),(306.,179.),
                    (328.,233.),(360.,233.),(382.,296.),(404.,296.))

def rail(t,i):
    q=smooth(t,198.,243.)
    factor=2.76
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
    alpha=(.63,.65,.56,.47)[i]*smooth(t,start,start+31.)
    return Motion(interp(x,thread_x(t),q),interp(outer,y,q),interp(2.42,factor,q),
                  interp(alpha,1.,q))

def focus_value(t,i):
    # Time each change of emphasis to the relevant message becoming newly central.
    return (1. if i==0 else smooth(t,ENTRY[i]-38.,ENTRY[i]-11.))*(
        1. if i==3 else 1.-smooth(t,ENTRY[i+1]-35.,ENTRY[i+1]-16.))

def rail_header(pg,t):
    if t>280:return
    q=smooth(t,225.,249.)*(1.-smooth(t,256.,278.))
    if q<=0.:return
    def at(u):
        alpha=smooth(u,225.,244.)*(1.-smooth(u,252.,273.))
        return Motion(thread_x(u)-9.,field_base(u)-355.+92.*(1.-alpha),2.12,alpha)
    def draw(plate):
        a=plate.label('Thread',0.,18.,31.9,'sender',CHAT)
        plate.label('#launch',0.,56.,20.,'message',MEDIUM)
        width=620.
        for s in (-1,1):
            plate.rule(width-21,23+s*11.7,width+3,23-s*11.7,MEDIUM,3.54)
        plate.rule(0.,87.,width,87.,0x39393c,1.9,square=True)
    travel(pg,t,at,draw,(-3.,-17.,630.,90.),.34)

def response_rule(pg,t):
    if t<=149. or t>=380.:return
    def pose(u):
        k=soft(u,207.,245.)
        y=interp(680.,field_base(u)+105.,k)
        x=interp(215.,thread_x(u),k)
        return Motion(x,y,interp(2.4,2.13,k),
            smooth(u,150.,175.)*(1.-smooth(u,346.,379.)))
    def draw(b):
        label=b.label('3 replies',0.,8.1,20.,'message',MEDIUM)
        lo=label.ink[2]+18.
        end=interp(lo,618.,finish(t,161.,206.,2.85))
        if end>lo:b.rule(lo,1.,end,1.,0x535357,1.38)
    travel(pg,t,pose,draw,(-2.,-14.,628.,19.),.32)

def early_thread(pg,t):
    if t<36.:return
    for i,item in enumerate(HISTORY):
        if t<TOP[i]:continue
        focus=focus_value(t,i)
        def travel_line(u):
            pos=rail(u,i)
            level=.50+.50*focus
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
    amount=interp((.52,.51,.51,1.)[i],(.33,.39,.61,.41)[i],q)
    amount*=1.-smooth(u,477.,531.)
    return Motion(interp(home.x,tx,q),interp(home.y,ty,q),
                  interp(home.k,factor,q),amount)
