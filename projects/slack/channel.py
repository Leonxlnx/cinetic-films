"""Bring the two contributors out of type and into a #covers huddle."""
from studio import *
from team import avatar,NAMES,CHIPS
from reflow import frame as introduction,rolling
from opening import PULP,VIOLET,plan,channel_title
from callturn import link as join_phrase
from controls import icon,arrow,joinvalue,lamps,END,CHROME,BORDER,SELECT,DARK

CHANNEL='covers'
ROOM='Huddle in #'+CHANNEL
FIRST_CLICK=(350,354)
TOP=0.
BODY_W=354.
class View:
    def __init__(self,x,y,z):self.x=x;self.y=y;self.z=z
    def p(self,a,b):return self.x+self.z*a,self.y+self.z*b
    def draw(self,c):return save(c,self.x,self.y,self.z)

def view(t):
    if t<299:q=0.
    else:q=swing(t,299,331,.397,2.1,3.54)
    a=ease(t,332,349)
    back=ease(t,354,383)
    s=4.77-.18*q+.67*a-1.42*back
    x=mix(158,147,q)-158*a+102*back
    y=mix(1245,513,q)-39*a+8*back
    return View(x,y,s)

def member(idx,t,style=0):
    left=BODY_W-174
    return (left+idx*15.,16.8,19.5)

def headphone(t,style=0):
    return (BODY_W-82,26.) if style==0 else (BODY_W-131.,26.)

def app(c,t,style=0):
    size=BODY_W
    # Crop of top right, using the compact call layout.
    with save(c):
        # The active conversation sits against the cropped aubergine surround.
        box(c,-352,-38,size+357,610,linear((0,-38),(0,204),[0x552058,0x3D103F]),10)
        box(c,-352,0,size+357,610,0x632267,8)
        box(c,-345,0,345,610,0xF1EAF1,7)
        box(c,0,0,size,610,WHITE,6.6)
        # Right edge of the workspace-wide search surface.
        box(c,-183,-30,426,22,0xF5EFF5,5)
        icon(c,'magnify',-164,-19,12,0x9B8B9F)
        # Help symbol in the top bar.
        disc(c,size-13,-19,8.17,PULP,.9,1.34)
        ui(c,'?',size-13,-19,11,700,PULP,'center')
        box(c,-245,69,226,14,0xD5C9D7,6)
        box(c,-278,116,272,26,0x924A94,5)
    icon(c,'hash',24,26,19,UI,2.2)
    ui(c,CHANNEL,39,26,19.45,900)
    wi=interface(CHANNEL,19.45,900).w
    icon(c,'down',39+wi+12.7,26.8,12.5,UI,2.63)
    cx,cy=headphone(t,style)
    if style==0:
        box(c,BODY_W-180,12.9,75,27,BORDER,6,s=1)
        if t>=326:
            for j in (0,1):avatar(c,j,*member(j,t),r=.19,border=WHITE,st=.07)
        if t>=326:avatar(c,2,*member(2,t),r=.19,border=WHITE,st=.07)
        ui(c,'3',BODY_W-115,26,13.3,700,DARK,'center')
        box(c,BODY_W-36.5,12.9,27,27,BORDER,6,s=1)
        icon(c,'add_canvas',BODY_W-23,26.35,17,0x373338,1.59)
    else:
        box(c,BODY_W-88,12.9,48,27,BORDER,6,s=1)
        icon(c,'person',BODY_W-74.4,26.2,17,0x373338)
        ui(c,'3',BODY_W-52,26,13.3,700,DARK,'center')
        icon(c,'vertical',BODY_W-19.4,26.2,18,0x373338)
    # Headphone split control. Left half starts, right half contains options.
    p=joinvalue(t,*FIRST_CLICK)
    hover=ease(t,341,345)
    active=ease(t,356,363)
    edge=blend(BORDER,0xBEDFD2,active)
    bg=blend(blend(WHITE,0xEFEEED,hover),0xD3D0D5,p)
    bg=blend(bg,0xDCF5ED,active)
    box(c,cx-15,12.9,49,27,blend(WHITE,0xDCF5ED,active),6)
    with save(c):
        crop(c,cx-15,12.9,49,27,6)
        box(c,cx-15,12.9,30.7,27,bg)
    box(c,cx-15,12.9,49,27,edge,6,s=1)
    line(c,(cx+15.2,17.4),(cx+15.2,35.6),edge,.9)
    icon(c,'down',cx+24.8,26.25,12.1,0x49454C,2.15)
    icon(c,'headphones',cx+.15,cy+.2,18.55,blend(0x413E43,GREEN,active),1.69)
    # One line of work context in the window under the channel header.
    offset=0
    if style==1:
        icon(c,'messages',22,63,14.4,UI)
        ui(c,'Messages',34,63,13.55,700)
        icon(c,'folder',124,63,13.6,0x4C464C)
        ui(c,'Files',136,63,13,400,0x4C464C)
        icon(c,'plus',186,63,13,0x4C464C)
        line(c,(12,79),(103,79),SELECT,2.2)
        offset=27
    line(c,(0,53+offset),(size,53+offset),BORDER,.86)
    avatar(c,0,17.4,75+offset,34.8,r=.22)
    ui(c,'Mae',63,83+offset,15.6,900)
    ui(c,'11:42 AM',102,83.5+offset,11.3,400,0x666065)
    ui(c,'Both covers are ready.',63.1,104+offset,15.6,400)
    if t>354:
        with save(c):
            crop(c,0,55+offset,size,290)
            h=ease(t,357,369)
            if h>.01:
                p=144+32*(1-h)+offset
                icon(c,'headphones',35,p,18,GREEN)
                ui(c,'Huddle started',63,p,14.4,700,GREEN,a=h)

def moving_people(c,t,style=0):
    if t<261:return
    q=view(t)
    for j in (0,1):
        go=265+j*4
        if t>326:continue
        x,y,d=member(j,t)
        if style:x,y,d=(BODY_W-74.4,24,0)
        x,y=q.p(x+d*.5,y+d*.5)
        d*=q.z
        ex,ey=(392+1136*j,536)
        g=mix(1.,.945,ease(t,go,go+11))
        fall=ease(t,go-1,go+19)
        fx=mix(ex,ex+(-45 if not j else 62),fall)
        fy=mix(ey,878 if not j else 815,fall)
        dd=mix(163*g,133,fall)
        # These placement curves rendezvous at the exact member slots.
        travel=swing(t,290+j*4.8,326,.48,2.0,2.8)
        yy=mix(fy,y,travel)
        yy+=(-159 if j==0 else -276)*sin(pi*travel)
        adv=travel if not j else swing(t,293,319.2,.46,1.74,2.5)
        xx=mix(fx,x,adv)
        diam=mix(dd,d,travel)
        # End the approach side by side, in the same stacking order as the UI.
        border=WHITE if travel>.01 else None
        avatar(c,j,xx-diam/2,yy-diam/2,diam,.148+travel*.042,border=border,st=.07*travel)

    if style==0 and t>299:
        with q.draw(c):avatar(c,2,*member(2,t),r=.19,border=WHITE,st=.07)

def arrow_at(t,style=0):
    p=view(t)
    x,y=headphone(t,style)
    u=out(t,321,346,2.19)
    xx,yy=cubic((x-84.,y+181),(x-84,y+104),(x+18,y+47),(x+5.25,y+5.35),u)
    return p.p(xx,yy)
def channel(c,t,style=0):
    if t<265:
        return introduction(c,t)
    box(c,0,0,W,H,PULP)
    if t<280:
        from reflow import interaction
        interaction(c,t)
    elif t<298:
        join_phrase(c,t,2)
    else:
        channel_title(c,t-3)
    if t>299:
        with view(t).draw(c):app(c,t,style)
    if t<326:
        moving_people(c,t,style)
    if 321<t<373:
        ax,ay=arrow_at(t,style)
        puff=ease(t,362,373)
        arrow(c,ax+58*puff,ay+64*puff,view(t).z*18.2*(1-puff*.96),joinvalue(t,*FIRST_CLICK))
    if t>360:box(c,0,0,W,H,0x241322,a=.52*ease(t,360,374))

def test():
    times=(194,215,247,279,293,309,318,328,345)
    s,c=page(W*3,3*H,.22,PULP)
    for i,t in enumerate(times):
        with save(c,i%3*W,i//3*H):
            crop(c,0,0,W,H,0,False)
            channel(c,t)
    export(s,D/'cache'/'earliest.png')
    s,c=page(W,H*2,.48,PULP)
    for i in [0,1]:
        with save(c,0,H*i):
            crop(c,0,0,W,H,0,False)
            channel(c,346,i)
    export(s,D/'cache'/'channel-choice.png')
if __name__=='__main__':test()
