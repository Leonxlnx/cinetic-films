"""Figma Design chrome, selection and prototype controls, recreated as vector crops."""
from common import *
from dataclasses import dataclass
from poster import *

@dataclass(frozen=True)
class Cam:
    x:float
    y:float
    z:float
    def at(self,x,y):return 960+(x-self.x)*self.z,540+(y-self.y)*self.z
    def to(self,c):
        xf(c,960,540,self.z);c.translate(-self.x,-self.y)
    def mix(self,b,t):
        # The same reference point maps to a smooth track in screen space.
        return Cam(mix(self.x,b.x,t),mix(self.y,b.y,t),zoom(self.z,b.z,t))

def curve_path(t,keys):
    if t<keys[0][0]:return keys[0][1:3]
    for a,b in zip(keys,keys[1:]):
        if t>=b[0]:continue
        p=ramp(t,a[0],b[0])
        arc=b[3] if len(b)>3 else 0
        return mix(a[1],b[1],p),mix(a[2],b[2],p)+sin(pi*p)*arc
    return keys[-1][1:3]

def cursor(c,x,y,sz,b,clicks=(),held=None,angle=-12.,opacity=1.):
    if x<-300 or x>2100 or y<-300 or y>1200:return
    q=max([0.]+[pulse(b,a,.095 if b<a else .19) for a in clicks])
    if held:
        a,d=held
        q=max(q,.73*ramp(b,a-.08,a+.02)*(1-ramp(b,d,d+.17)))
    pointer(c,x,y,sz*(1-.18*q),angle,TEXT,opacity)

def select(c,x,y,r,u,b,label=False,prototype=False,enter=1.):
    if enter<.002:return
    w=u*1.35
    for X,Y,a,d in [(x-r,y-r,2*r,0),(x-r,y-r,0,2*r),(x+r,y+r,-2*r,0),(x+r,y+r,0,-2*r)]:
        line(c,X,Y,X+a*enter,Y+d*enter,w,SEL,enter)
    k=enter*(.82+.18*enter)
    for X in (x-r,x+r):
        for Y in (y-r,y+r):
            z=u*3.6*k
            rr(c,X-z,Y-z,z*2,z*2,.4*u,W,enter)
            rr(c,X-z,Y-z,z*2,z*2,.4*u,SEL,enter,1.15*u)
    if label:
        xf(c,x,y+r+u*14,u*k)
        rr(c,-31,-8,62,16,3,SEL,enter)
        txt(c,'704 × 704',0,-.2,10.6,W,'Semibold',-.015,o=enter)
        c.restore()

def canvas(g,cam,b,boards=True,selected=True,prototype=False,link=False):
    c=g.c
    front=c if g.rack>.012 else g.fg
    c.clear(color(0xF5F5F5))
    u=3.64*cam.z
    for j,(x,y) in enumerate(((0.,0.),OFFSET)):
        if j==1 and not boards:continue
        X,Y=cam.at(x,y)
        d=1920*cam.z
        h=1080*cam.z
        if X>1950 or Y>1240 or X+d<-40 or Y+h<-40:continue
        rr(c,X,Y+2*u,d,h,0,0x151515,.09,blur=2.8*u)
        poster(g,j,X,Y,cam.z)
        label=('Serve','Ace')[j]
        txt(c,label,X,Y-10*u,11.5*u,SEL if selected and (j==0 or link) else SUB,'Text',-.015,0.)
        if link:
            rr(front,X,Y,d,h,0,SEL,1.,1.4*u)
        if link and j==0:
            xf(g.fg,X-5*u,Y+16*u,u)
            rr(g.fg,-70,-12,70,24,4,SEL)
            txt(g.fg,'Flow 1',-62,0,11,W,'Semibold',-.02,0)
            path(g.fg,[(-19,-5),(-11,0),(-19,5)],1.25,W,closed=True)
            g.fg.restore()
    if selected:
        x,y=cam.at(*ORB[:2])
        select(front,x,y,ORB[2]*cam.z,u,b,not prototype,prototype,arrival(b,4.,4.31))

def plus(c,x,y,u=1.,i=TEXT,w=1.05):
    line(c,x-u*5,y,x+u*5,y,w*u,i)
    line(c,x,y-u*5,x,y+u*5,w*u,i)
def close(c,x,y,u=1.):
    line(c,x-u*4.4,y-u*4.4,x+u*4.4,y+u*4.4,u,TEXT)
    line(c,x+u*4.4,y-u*4.4,x-u*4.4,y+u*4.4,u,TEXT)
def chevron(c,x,y,u=1.,i=TEXT):
    path(c,[(x-u*2.7,y-u*1.25),(x,y+u*1.25),(x+u*2.7,y-u*1.25)],u,i)
def play(c,x,y,u=1.,i=TEXT,w=1.15):
    p=sk.Path().moveTo(-5.3,-6.3).quadTo(-5.3,-8.6,-3.3,-7.3).lineTo(6.65,-1.2).quadTo(8.6,0,6.65,1.2).lineTo(-3.3,7.3).quadTo(-5.3,8.6,-5.3,6.3).close()
    xf(c,x,y,u)
    c.drawPath(p,paint(i,1.,w));c.restore()
def field(c,x,y,w,s,background=W,stroke=RULE,menu=True,align=0.,face='Text',text_color=TEXT):
    rr(c,x,y-12,w,24,5,background)
    if stroke:rr(c,x,y-12,w,24,5,stroke,1.,.94)
    if s:txt(c,s,x+8+(w-16)*align,y-.05,11.28,text_color,face,-.006,align)
    if menu:chevron(c,x+w-12,y,.87)
def panel(c,x,y,u,b,proto,down=False,connected=False):
    xf(c,x,y,u)
    rr(c,-1,0,244,1250,0,0x0C131B,.055,blur=9)
    rr(c,0,0,240,1250,0,W)
    rr(c,0,0,.78,1250,i=RULE)
    rr(c,12,12,48,24,12,PAPER)
    disk(c,24,24,12,0xFFD49D)
    txt(c,'A',24,24,12,0x68350D,'Strong',-.02)
    chevron(c,48,24)
    if down:rr(c,126,8,32,32,5,PAPER)
    play(c,142,24,1.0)
    chevron(c,166,24)
    rr(c,178,8,55,32,6,SEL)
    txt(c,'Share',205.5,23.8,11.5,W,'Semibold',-.005)
    k=arrival(b,11.16,11.48)
    if connected:k=1.
    rr(c,9+56*k,48,52+19*k,24,5,PAPER)
    txt(c,'Design',35,60,11.4,SUB if proto else TEXT,'Text' if proto else 'Semibold',-.007)
    txt(c,'Prototype',101,60,11.4,TEXT if proto else SUB,'Semibold' if proto else 'Text',-.007)
    txt(c,'25%',201,60,11.4,TEXT,'Text',-.01)
    chevron(c,221,60,.88)
    line(c,0,80,240,80,.8,RULE)
    if proto:
        field(c,16,109,216,'Prototype with Agent',menu=False,align=.5)
        for text,y0 in [('Flow starting point',158),('Interactions',198)]:
            line(c,0,y0-20,240,y0-20,.8,RULE)
            txt(c,text,16,y0,11.4,TEXT if connected else SUB,'Semibold',-.008,0.)
            plus(c,221,y0,1.05,SUB)
        if connected:
            txt(c,'Click',16,229,11.3,TEXT,'Text',-.006,0.)
            path(c,[(55,229),(64,229)],.95,SUB)
            path(c,[(60,225),(64,229),(60,233)],.95,SUB)
            txt(c,'Ace',77,229,11.3,TEXT,'Text',-.006,0.)
            line(c,216,229,226,229,.92,SUB)
            c.translate(0,30)
        line(c,0,218,240,218,.8,RULE)
        txt(c,'Preferences',16,238,11.4,TEXT,'Semibold',-.008,0)
        for k,(a,d) in enumerate((('Scroll overflow','No scrolling'),('Motion autoplay','On'))):
            yy=274+k*32
            txt(c,a,16,yy,11.3,SUB,'Text',-.01,0)
            field(c,111,yy,113,d)
        line(c,0,336,240,336,.8,RULE)
        field(c,16,366,216,'Show prototype settings',menu=False,align=.5)
    else:
        rr(c,17,95,11,11,1,0x454545,1,.95)
        txt(c,'Rectangle',38,100,11.4,TEXT,'Semibold',-.007,0.)
        for y0,s in [(140,'Position'),(278,'Layout'),(363,'Appearance'),(444,'Fill')]:
            line(c,0,y0-20,240,y0-20,.8,RULE)
            txt(c,s,16,y0,11.4,TEXT,'Semibold',-.007,0)
        for k in range(6):
            xx=16+34*k+(6 if k>=3 else 0)
            rr(c,xx,159,32,24,3,PAPER)
            xf(c,xx+16,171,1.,90 if k>=3 else 0.)
            xx=(k%3-1)*6
            line(c,xx,-6,xx,6,1.,SUB)
            for yy,w in [(-2,8),(2,5)]:
                rr(c,(-1+k%3)*(6-w*.5)-w*.5,yy-1.1,w,2.2,i=TEXT)
            c.restore()
        for x0,y0,s in [(16,202,'X    1124'),(124,202,'Y    125'),(16,234,'∠    0°'),(16,311,'W    704'),(124,311,'H    704'),(16,395,'◐   100%')]:
            field(c,x0,y0,100,s,PAPER,0,False)
        field(c,16,480,206,'       Image                 100%',PAPER,0,False)
        rr(c,17,469,22,22,4,LEMON)
    c.restore()

def connection(c,cam,b,end_x,end_y,connected):
    r=ORB[2]
    x,y=cam.at(ORB[0]+r,ORB[1]);u=3.64*cam.z
    if b<15.:
        f=spring(b,13.07,13.58)
        if f<=0:return
        u*=f*(1+.095*ramp(b,14.4,14.8))
        disk(c,x,y,9*u,SEL)
        disk(c,x,y,9*u,W,1.,1.15*u)
        plus(c,x,y,.81*u,W,1.7)
        return
    tx,ty=cam.at(end_x,end_y)
    dx=max(5.,(tx-x)*.47)
    ink=SEL
    path(c,[(x,y),(x+dx,y,tx-dx,ty,tx,ty)],2.3*u,ink)
    disk(c,x,y,5.6*u,W)
    disk(c,x,y,5.6*u,ink,1.,2.*u)
    k=ramp(b,15.1,15.44)
    path(c,[(tx-8*u*k,ty-7*u*k),(tx,ty),(tx-8*u*k,ty+7*u*k)],2.2*u,ink)

def example(c,phase):
    rr(c,16,286,208,92,5,PAPER)
    x=120+36*phase
    y=332+12*phase
    w=50.;h=56.
    rr(c,x-w/2,y-h/2,w,h,2.,W)
    rr(c,x-w/2,y-h/2,w,8+phase*9,2,SEL)
    rr(c,x-w/2,y-h/2,w,h,2.,TEXT,1.,.87)
def modal(c,b,center):
    """Interaction detail panel in UI3 editor pixels."""
    smart=center>=30.
    title='Smart animate' if smart else 'Instant'
    over=27.<=center<30.
    ext=(119 if smart else 0.)
    h=238+ext
    rr(c,0,7,252,h,8,0x020A19,.17,blur=12)
    rr(c,0,.5,252,h,8,0x020A19,.08,blur=2)
    rr(c,0,0,252,h,8,W)
    rr(c,0,0,252,h,8,0x142232,.08,.56)
    txt(c,'Interaction',14,20,11.8,TEXT,'Semibold',-.008,0)
    plus(c,208,20);close(c,234,20)
    line(c,0,40,252,40,.8,RULE)
    for i,(name,s) in enumerate([('Trigger','On click'),('Action','Navigate to'),('Destination','Ace')]):
        y=63+32*i
        txt(c,name,14,y,11.2,SUB,'Text',-.008,0)
        field(c,91,y,147,s)
    line(c,0,151,252,151,.8,RULE)
    txt(c,'Animation',14,174,11.2,SUB,'Text',-.008,0)
    field(c,91,174,147,title,stroke=SEL if 26.8<center<27. or 30<center<30.51 else RULE)
    if smart:
        txt(c,'Curve',14,206,11.2,SUB,'Text',-.008,0)
        field(c,91,206,147,'Ease out')
        txt(c,'Duration',14,238,11.2,SUB,'Text',-.008,0)
        edit=32.64<=center<34.24
        field(c,91,238,147,'',W if edit else PAPER,SEL if edit else 0,False)
        c.drawArc(rect(98,231,14,14),-85,356,False,paint(SUB,1.,1.0))
        c.drawArc(rect(101,234,8,8),-85,107,False,paint(SUB,1.,1.0))
        line(c,105,238,100,233,1.,SUB)
        value='300ms'
        if 32.64<=center<33.14:rr(c,117,231,37,14,0,0xB6D7FF)
        if center>=33.14:value='9'
        if center>=33.43:value='90'
        if center>=33.64:value='900'
        if center>=34.24:value='900ms'
        txt(c,value,118,238,11.3,TEXT,'Text',-.006,0.)
        if 33.14<=center<34.24:
            x=118+width(value,11.3,'Text',-.006)
            line(c,x,231,x,245,.94)
        xf(c,0,10,.89)
        c.translate(15,-9)
        example(c,out(b,30,30.64)*(1-ramp(b,31.2,31.5)))
        c.restore()
    else:
        txt(c,'State management',14,211,11.2,SUB,'Semibold',-.01,0)
        plus(c,226,211,1.,SUB)
    if over:
        k=arrival(b,26.98,27.28)
        x0=85
        y0=158
        xf(c,x0,y0,.984+.016*k)
        hh=212.
        rr(c,0,4,160,hh,8,0x021323,.24,blur=10)
        rr(c,0,0,160,hh,8,0x202020)
        for j,s in enumerate(('Instant','Dissolve','Smart animate','Move in','Move out','Push','Slide in','Slide out')):
            yy=18+24*j+(6 if j>2 else 0)
            on=0 if b<27.71 else 1 if b<28.30 else 2
            if on==j:rr(c,5,yy-12,150,24,4,SEL)
            if j==0:path(c,[(11,yy),(14,yy+3),(19,yy-3)],1.15,W)
            txt(c,s,25,yy-.3,11.5,W,'Text',-.003,0)
        line(c,6,81,154,81,.55,0x5C5C5C)
        c.restore()
