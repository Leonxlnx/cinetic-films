"""Editorial example of a huddle-notes canvas."""
from studio import *
from channel import View,CHANNEL
from team import avatar,NAMES
from opening import PULP,VIOLET
from threadview import thread,thread_view,ENTRY,LABEL,START,MUTE,canvas_icon
from controls import icon,lamps,BORDER,DARK
from registration_type import Counterspace

DW=562.
DH=454.
TITLE=98.4
EDGE=69.7
SHARE=0xEEEEEE
CHART=0x3B0E40
GOLDEN=0xF6B82C
LIGHT=0xFFDE58
PASS=0x56C619
TAG=0xE6F3FC
CHECK=0x6E686E
BLUE_LINK=0x1264A3
AT=173.
SUMMARY=232.6
RESULT=292.1
SAY='The team chose the blue cover.'
TASK='Send the blue cover to print by noon.'
CLICK=START[1]

def handshake(c,x,y,size):
    # A two-color handshake, a star and a check reproduce the section markers.
    with save(c,x,y,size/20,origin=(10.,10.)):
        mark(c,[(1.2,8.61),(3.68,2.52),(8.2,4.13),(11.84,4.36),(16.15,10.06),
                (17.02,12.58,15.44,14.01,13.89,13.46),(12.71,15.64,11.02,15.74),
                (10.29,17.41,8.8,17.6),(5.15,15.74),(4.3,12.03)],GOLDEN)
        mark(c,[(16.78,4.3),(19.13,9.32),(16.27,11.76),(11.18,7.88),
                (10.72,7.83,10.11,8.68),(8.08,10.67,6.48,9.37,7.44,7.67),
                (9.31,5.51),(11.26,4.35)],LIGHT)
        for k in range(3):
            x0=4.81+k*1.95
            y0=12.8+k*1.15
            line(c,(x0,y0),(x0-.98,y0+1.26),LIGHT,1.63)
        for k in range(3):
            x0=12.15-1.83*k
            y0=11.77+k*1.49
            line(c,(x0,y0),(x0+1.89,y0+1.56),0xCF8115,.73)

def star(c,x,y,r):
    points=[]
    for i in range(10):
        a=-pi/2+i*pi/5.
        d=r*(.405 if i%2 else 1.)
        points.append((x+d*cos(a),y+d*sin(a)))
    mark(c,points,linear((x,y-r),(x,y+r),[0xFFE557,0xF9BD00,0xFFAD00]))
    mark(c,[points[0],points[5],points[2]],0xFFF080,a=.36)

def checked(c,x,y,r):
    box(c,x-r,y-r,2*r,2*r,linear((x-r,y+r),(x+r,y-r),[0x22AD11,0x67D20A]),r*.22)
    mark(c,[(x-r*.61,y+.04*r),(x-r*.18,y+.56*r),(x+r*.67,y-r*.61)],WHITE,r*.23)

def entry_tag(c,x,y,text):
    g=interface(text,14.5,400)
    box(c,x-1.,y-7.9,g.w+3.78,16.,TAG,2.85)
    g.draw(c,x+.32,y,BLUE_LINK,'left')
    return x+.32+g.w+4.4

def route(c,x,y,s):
    with save(c,x,y,s/20.,44.):
        box(c,-3.36,-10.,6.72,10.77,MUTE,3.3,s=1.55)
        box(c,-3.36,.1,6.72,9.9,MUTE,3.3,s=1.55)
        line(c,(0.,-3.52),(0.,3.52),MUTE,1.52)

def window(c,w,h,p=1.,radius=9.):
    # Keep both ends of the window attached to the widening page. The full
    # toolbar is only shown once the opening has enough space for its ink.
    x=3.43*p
    top=26.35*p
    edge=65.*p
    box(c,0.,0.,w,h,CHART,radius)
    q=ease(p,.15,.65)
    if q>.003:lamps(c,14.23,12.95*p,15.31,4.48*q)
    fill=blend(0xF5F5F5,WHITE,ease(p,.0,.19))
    box(c,x,top,w-2.*x,h-top-3.38*p,fill,mix(radius,6.6,p))
    fade=ease(p,.58,.87)
    if fade>.002:
        with save(c,w-DW,(p-1.)*45.9):
            if fade<.998:
                c.saveLayerAlpha(sk.Rect.MakeXYWH(404.,28.,160.,33.),round(255*fade))
            for k in [0,1,2]:
                avatar(c,k,423.+13.75*k,37.66,16.3,.499,border=WHITE,st=.075)
            box(c,474.,35.2,43.97,21.5,0xBCBABB,4.3,s=.7)
            ui(c,'Share',495.985,45.95,10.55,700,DARK,'center')
            icon(c,'vertical',539.6,45.8,15.6,UI)
            if fade<.998:c.restore()
    line(c,(x,edge),(w-x,edge),BORDER,.62,ease(p,.24,.68))

def page_body(c):
    # Title drawn separately while matching the attachment heading.
    ui(c,'#'+CHANNEL,EDGE,131.4,15.5,700)
    handshake(c,EDGE+7.82,AT,17.5)
    ui(c,'Attendees',EDGE+20.44,AT+.25,16.36,900)
    left=entry_tag(c,EDGE,AT+26.2,'@'+NAMES[0])
    token=ui(c,'and',left+1.5,AT+26.2,14.5,400)
    entry_tag(c,left+token.w+8.64,AT+26.2,'@'+NAMES[1])
    star(c,EDGE+7.26,SUMMARY,8.22)
    ui(c,'Summary',EDGE+20.44,SUMMARY,16.36,900)
    ui(c,SAY,EDGE,SUMMARY+26.28,14.94,400)
    checked(c,EDGE+7.35,RESULT,7.24)
    ui(c,'Action Item',EDGE+20.44,RESULT,16.36,900)
    box(c,EDGE+1.03,RESULT+20.13,11.84,11.84,CHECK,2.55,s=.89)
    ui(c,TASK,EDGE+20.44,RESULT+26.28,14.94,400)
    # The example has no additional attachments or transcript.

def view(t):
    begin=2.69
    focus=swing(t,1991.,2023.,.43,2.17,2.68)
    reveal=ease(t,2024.,2082.)
    z=mix(begin,5.37,focus)+.125*reveal
    x=mix(CX-DW*.5*begin,-143.,focus)-22.*reveal
    y=mix(41.,-789.,focus)-24.*reveal
    return View(x,y,z)

@lru_cache(maxsize=1)
def title_ink():
    # Lato Bold and Black differ in contour topology. At the display size
    # their normalized centers differ by at most half a native pixel.
    return Counterspace(interface(LABEL,19.92,700),interface(LABEL,19.92,900),128)

def heading(c,t,p):
    z0=thread_view(CLICK)
    z1=view(t)
    a=z0.p(ENTRY[0]+78.,ENTRY[1]+25.88)
    b=z1.p(EDGE+24.,TITLE)
    scale=mix(13.36*z0.z,19.92*z1.z,p)
    x,y=vblend(a,b,p)
    c.save()
    c.translate(x,y)
    c.scale(scale/19.92,scale/19.92)
    icon(c,'headphones',mix(-10.*19.92/13.36,-14.4,p),mix(-.28*19.92/13.36,-.23,p),
         mix(13.7*19.92/13.36,21.6,p),blend(MUTE,UI,p),mix(1.64*19.92/13.36,2.02,p))
    ink=title_ink()
    gain=ease(p,.16,.82)
    w=mix(ink.src.w,ink.dst.w,gain)
    h=mix(ink.src.h,ink.dst.h,gain)
    dpi=abs(c.getTotalMatrix().getScaleX())
    ink.draw(c,w*.5,0.,w,h,UI,gain,dpi)
    c.restore()

def frame(c,t):
    if t<=CLICK:
        thread(c,t)
        return
    q=thread_view(CLICK)
    active=view(t)
    p=swing(t,CLICK,1974.,.344,1.94,2.63)
    if p<.998:
        x,y,w,h=ENTRY
        center=(*q.p(x,y),w*q.z,h*q.z)
        left=(*active.p(0.,0.),DW*active.z,DH*active.z)
        rx,ry,rw,rh=vblend(center,left,p)
        # Keep the original attachment behind its opening edge, so the
        # sentence above it exits intact and the active title never jumps.
        if p<.56:
            # The viewport pans upward with the opening attachment. Expose
            # fresh paper beneath its lower edge as it leaves the old view.
            box(c,0.,0.,W,H,PULP)
            with save(c,0.,ry-center[1]):
                thread(c,t)
            box(c,0.,0.,W,H,PULP,a=ease(p,.08,.56))
        else:
            box(c,0.,0.,W,H,PULP)
        a=q.p(ENTRY[0]+78.,ENTRY[1]+25.88)
        b=active.p(EDGE+24.,TITLE)
        tx,ty=vblend(a,b,p)
        z=mix(13.36*q.z/19.92,active.z,p)
        radius=mix(8.5*q.z,9.*active.z,p)
        with save(c,rx,ry,z):
            box(c,0.,3.,rw/z,rh/z,0x221829,radius/z,.17*ease(p,.31,.89),blur=9.4)
            window(c,rw/z,rh/z,p,radius/z)
        with save(c):
            crop(c,rx,ry,rw,rh,radius)
            keep=1.-ease(p,.02,.22)
            if keep>.002:
                with save(c,tx,ty,q.z):
                    canvas_icon(c,-63.,-10.88,36.,keep)
                    ui(c,'Last viewed today',-16.,20.43,13.03,400,MUTE,a=keep)
                    line(c,(-78.,39.12),(w-78.,39.12),BORDER,.62,keep)
            fade=ease(p,.12,.45)
            if fade>.002:
                # The document follows the moving attachment title throughout.
                # Offsets retain the label's natural baseline and line spacing.
                with save(c,tx,ty,z,origin=(EDGE+24.,TITLE)):
                    if fade<.998:c.saveLayerAlpha(None,round(255*fade))
                    page_body(c)
                    if fade<.998:c.restore()
            heading(c,t,p)
        return
    box(c,0,0,W,H,PULP)
    with active.draw(c):
        box(c,0.,3.,DW,DH,0x221829,9.,.17,blur=9.4)
        window(c,DW,DH)
        page_body(c)
    heading(c,t,1.)

def test():
    times=(1949,1957,1962,1968,1980,2006,2022,2065)
    s,c=page(W*2,4*H,.289,PULP)
    for i,t in enumerate(times):
        with save(c,W*(i%2),H*(i//2)):
            crop(c,0,0,W,H,0,False)
            frame(c,t)
    export(s,D/'cache'/'notes-A.png')
if __name__=='__main__':test()
