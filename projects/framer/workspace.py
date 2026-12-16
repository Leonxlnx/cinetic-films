"""A vector reconstruction of the relevant Framer editor regions.

All coordinates below are editor units, before the film camera. The text
style, selected bounds, font menu, publication state and pointer use one
timeline. Rift and its example address are fictional. Nothing is published.
"""
from publication import *
import zipfile
from dataclasses import dataclass
from functools import lru_cache

EW,EH=1600,900
BAR=0x111111
EDGE=0x2A2A2A
EDIT=0x171717
FIELD=0x232323
SOFT=0xA6A6A6
DIM=0x8B8B8B
PALE=0xECECEC
LEFT=258.
RIGHT=1342.
PAGE_SCALE=.755
PAGE_X=(EW-1200*PAGE_SCALE)*.5
PAGE_Y=161.
FONT_MENU=(1564.,330.)
SERIF=(1243.,376.)
PUBLISH=(1578.,34.)
UPDATE=(1475.,224.)
SITE_DOMAIN='quiet-gorge-042613.framer.app'
LINK=(1321.+width(SITE_DOMAIN,12.,'Text',-.012)-.67,92.)
@lru_cache(8)
def artwork(name,tone='White'):
    with zipfile.ZipFile(D/'framer.zip') as archive:
        raw=archive.read(f'Framer Logos/Framer {name}/Framer {name} {tone}.svg')
    p=sk.SVGDOM.MakeFromStream(sk.MemoryStream(raw))
    s=p.containerSize()
    return p,s.width(),s.height()
def mark(c,x,y,h,name='Icon',tone='White',align=.5):
    svg,w,v=artwork(name,tone)
    xf(c,x,y,h/v);c.translate(-align*w,-.5*v)
    svg.render(c)
    c.restore()
def ui(c,label,x,y,z=12.,ink=PALE,weight='Text',a=0.,ls=-.012,o=1.):
    txt(c,str(label),x,y,z,ink,weight,ls,a,o,base=.347)
def field(c,x,y,w,h=30,i=FIELD,r=8,o=1.):
    rr(c,x,y-h/2,w,h,r,i,o)
def down(c,x,y,z=3.,i=SOFT):
    path(c,[(x-z,y-z*.5),(x,y+z*.5),(x+z,y-z*.5)],1.2,i)
def cross(c,x,y,d=4,ink=SOFT,tilt=False):
    xf(c,x,y,1.,45. if tilt else 0.)
    line(c,-d,0,d,0,1.25,ink);line(c,0,-d,0,d,1.25,ink)
    c.restore()
def play(c,x,y,s=1.,fill=False):
    xf(c,x,y,s)
    p=sk.Path().moveTo(-4.5,-5.7).quadTo(-4.5,-7.2,-3.22,-6.4).lineTo(5.8,-.81).quadTo(7.,0.,5.8,.81).lineTo(-3.22,6.4).quadTo(-4.5,7.2,-4.5,5.7).close()
    c.drawPath(p,paint(W,1,0 if fill else 1.58));c.restore()
def page_icon(c,x,y,home=False,i=SOFT):
    xf(c,x,y)
    if home:
        path(c,[(-4.5,4),(-4.5,-1),(0,-5),(4.5,-1),(4.5,4),(1.6,4),(1.6,.6),(-1.6,.6),(-1.6,4)],1.1,i,closed=True)
    else:
        path(c,[(-3.5,-5),(.7,-5),(3.6,-2),(3.6,5),(-3.5,5)],1.2,i,closed=True)
        path(c,[(.7,-5),(.7,-2),(3.6,-2)],1.1,i)
    c.restore()
def search(c,x,y):
    disk(c,x-1.,y-.6,3.8,SOFT,1,1.21)
    line(c,x+2,y+2.25,x+4.4,y+4.65,1.28,SOFT)
def outline(c,x,y,w,h,d=1.,i=BLUE,handles=False):
    rr(c,x,y,w,h,0,i,1.,d)
    if handles:
        for xx in (x,x+w):
            for yy in (y,y+h):
                rr(c,xx-3,yy-3,6,6,1.5,W)
                rr(c,xx-3,yy-3,6,6,1.5,i,1,d)
def editor_pt(x,y):
    return PAGE_X+PAGE_SCALE*x,PAGE_Y+PAGE_SCALE*y
@dataclass
class State:
    time:float
    def __post_init__(self):
        t=self.time
        self.content=''.join(v for k,v in TYPE_KEYS if t>=k)
        self.typing=2.61<=t<SELECT
        self.selected=SELECT<=t<PRESENT
        self.focus=OPEN<=t<SWAP
        self.face='Text' if t<SWAP else 'Roman'
        self.font='Inter' if t<SWAP else 'Instrument Serif'
        self.publish=t>=PRESENT
        self.changed=t<APPLIED
        self.cursor=pointer_pose(t)
        x,y,w,h=type_box(self.face,self.content)
        self.bounds=(*editor_pt(x,y),w*PAGE_SCALE,h*PAGE_SCALE)
def pointer_pose(t):
    x,y=editor_pt(696,550)
    return trace([
        (3.63,x+227,y+56),(3.96,x+66,y+19),(SELECT,x,y),(4.28,x+5,y+1),
        (4.72,997,535),(5.16,1281,422),(5.83,1556,337),(OPEN,*FONT_MENU),
        (6.19,FONT_MENU[0]-4,FONT_MENU[1]+4),(6.51,1333,337),(6.79,1265,351),
        (7.07,SERIF[0]+3,SERIF[1]-2),(SWAP,*SERIF),(7.63,1178,388),
        (9.30,1034,557),(10.17,1052,547),(10.60,1196,379),(11.17,1410,109),
        (11.69,1566,42),(PRESENT,*PUBLISH),(12.23,1559,35),
        (12.48,1546,91),(13.11,1538,145),(13.521,1505,209),(13.953,1476,217),(COMMIT,*UPDATE),
        (14.69,1479,219),(15.14,1503,103),(GO,*LINK),(16.0,1504,80)],t)
def cursor(c,state):
    t=state.time
    if t<3.63 or t>=GO+.15:return
    visible=ramp(t,3.63,3.88)*(1.-ramp(t,GO+.05,GO+.15))
    x,y=state.cursor
    press=max(pulse(t,k,.049) for k in (SELECT,OPEN,SWAP,PRESENT,COMMIT,GO))
    # Position the pointer's actual tip. Avoid a ring or a graphic covering the label.
    xf(c,float(x),float(y),(.303-.049*press)*(.9+.1*visible),-9.)
    cursor_shape(c,visible)
    c.restore()
def cursor_shape(c,visible=1.):
    p=sk.Path().moveTo(0,0).lineTo(44,37).quadTo(47,40,43,41).lineTo(26,42).lineTo(35,61).lineTo(23.8,65).lineTo(15,46).lineTo(2.5,57.5).quadTo(0,59,0,56.5).close()
    c.save();c.translate(1,5.6);c.drawPath(p,paint(0x000000,.37*visible,7.,4.));c.restore()
    c.drawPath(p,paint(W,visible,6.3))
    c.drawPath(p,paint(0x101010,visible))
def toolbar(c,state):
    rr(c,0,0,EW,49,0,BAR)
    field(c,10,24,99,30,0x202020)
    mark(c,24,24,15.)
    ui(c,'Canvas',37,24,12,W,'Semibold')
    down(c,95,24)
    cross(c,132,24,7.,SOFT)
    for x,y,a in ((165,24,0),):
        for dx in (-1,1):
            for dy in (-1,1):
                path(c,[(x+dx*3.1,y+dy*6.8),(x+dx*5.2,y+dy*6.8,x+dx*6.8,y+dy*5.2,x+dx*6.8,y+dy*3.1)],1.33,SOFT)
    path(c,[(194,18),(207,18)],1.4,SOFT);line(c,200.5,18,200.5,31,1.4,SOFT)
    path(c,[(235,17),(243,30),(227,30)],1.3,SOFT,closed=True)
    ui(c,'Rift',786,24,12,W,'Strong',1)
    disk(c,793,24,.92,SOFT)
    field(c,800,24,47,18,0x202020,4.)
    for x,y in [(809,20),(809,28),(815,22)]:disk(c,x,y,1.12,SOFT,1.,.9)
    line(c,809,21,809,27,.88,SOFT);path(c,[(810,26),(814,26,815,23)],1.,SOFT)
    ui(c,'main',820,24,10.25,SOFT)
    field(c,1383,24,30,30,0xFCBC75)
    ui(c,'R',1398,24,13,SOOT,'Strong',.5)
    field(c,1423,24,30);play(c,1438,24)
    field(c,1463,24,53);ui(c,'Invite',1489.5,24,12,W,'Strong',.5)
    blue=tint(BLUE,0x2475DC,.66*pulse(state.time,PRESENT,.058))
    field(c,1526,24,64,30,blue)
    ui(c,'Publish',1558,24,12,W,'Semibold',.5)
    line(c,0,49,EW,49,1.,EDGE)
def sidebar(c):
    rr(c,0,50,LEFT,EH-50,0,BAR)
    field(c,10,74,57);ui(c,'Pages',20,74,12,W,'Strong')
    ui(c,'Layers',77,74,12,SOFT);ui(c,'Assets',136,74,12,SOFT)
    line(c,10,99,LEFT-10,99,1.,EDGE)
    field(c,10,124,LEFT-20);search(c,25,124)
    ui(c,'Search…',40,124,12,SOFT)
    line(c,10,149,LEFT-10,149,1.,EDGE)
    ui(c,'Pages',15,174,12,W,'Semibold')
    cross(c,LEFT-19,174,4.5)
    for j,key in enumerate(('Home','/water-in-stone','/index')):
        y=215+j*30
        col=W if j==1 else SOFT
        if j==1:field(c,11,y,LEFT-22)
        page_icon(c,41,y,j==0,col)
        ui(c,key,56,y,12,col,'Strong' if j==1 else 'Text')
    line(c,LEFT,50,LEFT,EH,1.,EDGE)
def align(c,x,y,kind):
    xf(c,x,y)
    for j in range(3):
        w=9 if j!=1 else 6
        l=[-5.,-w/2,4.5-w,-5.][kind]
        line(c,l,j*3.-3,l+w,j*3.-3,1.03,SOFT)
    c.restore()
def inspector(c,state):
    x=RIGHT
    rr(c,x,50,LEFT,EH-50,0,BAR)
    line(c,x,50,x,EH,1.,EDGE)
    ui(c,'Agent',x+20,74,12,SOFT)
    field(c,x+64,74,50)
    ui(c,'Style',x+89,74,12,W,'Strong',.5)
    for y in (99,149,201,640,690,740):line(c,x+10,y,1590,y,1.,EDGE)
    for j in range(8):
        xf(c,x+22+j*30.6,124,1.,90 if 3<=j<6 else 0.)
        a=j%3
        line(c,(a-1)*7,-7,(a-1)*7,7,1.,BLUE)
        rr(c,-4,-1.7,8,3.4,1.0,BLUE,1.,1.)
        if j>5:
            line(c,6,-7,6,7,1.,BLUE)
            line(c,-6,-7,-6,7,1.,BLUE)
        c.restore()
    ui(c,'Transforms',x+15,175,12,W,'Strong')
    cross(c,EW-20,175,4.5)
    ui(c,'Text',x+15,225,12,W,'Semibold')
    cross(c,EW-20,225,4.5)
    values=[('Styles','Select…'),('Content',state.content),('Font',state.font),('Weight','Regular'),('Color','E42A0B'),
            ('Size','182'),('Letter','-0.02'),('Line','0.97'),('Align',''),('Variable','Add…'),('OpenType','Add…')]
    # The Text section follows the current inspector reference. Rows stay
    # thirty units high on the compact pitch.
    for j,(key,value) in enumerate(values):
        y=259+j*35.34
        length=136
        x1=EW-151.
        active=(key=='Font' and (state.focus or (state.time>5.62 and state.time<SWAP+.09)))
        ui(c,key,x+30,y,12,PALE)
        if key in ['Content','Size']:
            disk(c,x+19,y,4.4,0x969696)
            cross(c,x+19,y,2.4,BAR)
        if key in ('Size','Letter','Line'):
            field(c,x1,y,63);field(c,x1+73,y,63)
            ui(c,value,x1+8,y,12,W)
            ui(c,'Px' if key=='Size' else 'Em',x1+81,y,12,W)
            down(c,x1+123,y)
            continue
        field(c,x1,y,length,30,0x303030 if active else FIELD)
        if key in ('Styles','Variable','OpenType'):
            field(c,x1+4,y,22,22,0x535353,5)
            if key=='Styles':ui(c,'T',x1+15,y,11,W,'Semibold',.5)
            else:disk(c,x1+15,y,3.2,W,1.,1.4)
            ui(c,value,x1+32,y,12,SOFT)
        elif key=='Color':
            field(c,x1+4,y,22,22,TEXT_INK,5)
            ui(c,value,x1+34,y,12,W)
        elif key=='Align':
            for m in range(4):align(c,x1+17+m*34,y,m)
        else:
            ui(c,value,x1+8,y,12,W)
            if key in ('Font','Weight'):down(c,x1+124,y)
    ui(c,'Scroll Section',x+15,665,12,W,'Strong')
    cross(c,EW-20,665,4.5)
    ui(c,'Accessibility',x+15,715,12,W,'Strong')
    cross(c,EW-20,715,4.5)
    ui(c,'Tag',x+30,766,12)
    field(c,EW-151,766,136)
    ui(c,'p',EW-143,766,12)
    down(c,1574,766)
def pop(c,x,y,w,h,r=18,base=BAR):
    rr(c,x,y+4,w,h,r,0x000000,.35,0,12.)
    rr(c,x,y,w,h,r,base)
    rr(c,x,y,w,h,r,0x343434,1.,.93)
def fonts(c,state):
    if not state.focus:return
    x=1070.;y=186.
    t=state.time
    u=arrival(t,OPEN,OPEN+.127)
    xf(c,x+260,y+144,.948+.052*u)
    c.translate(-260,-144)
    pop(c,0,0,260,438)
    ui(c,'Fonts',15,24,12,W,'Semibold')
    cross(c,240,24,4.6,SOFT,True)
    field(c,9,64,242);ui(c,'Search',17,64,12,SOFT)
    field(c,9,104,242);ui(c,'Custom',17,104,12,W)
    down(c,238,104)
    for j,(k,label) in enumerate([('Text','Inter'),('Roman','Instrument Serif')]):
        yy=146+j*41
        hovering=state.cursor[1]>y+166 and state.cursor[0]<x+250
        hot=hovering and j==1
        if hot or j==0:
            field(c,9,yy,242,39,BLUE if hot or (j==0 and not hovering) else 0x24303B)
        ui(c,label,20,yy,19 if k=='Roman' else 16,W,k)
    field(c,12,409,236,30,0x262626)
    ui(c,'Upload Fonts',130,409,12,W,'Strong',.5)
    c.restore()
def domain_icon(c,x,y,mode):
    if mode<2:disk(c,x,y,5.,SOFT,1.,1.2)
    if mode==0:
        c.drawOval(rect(x-2.3,y-5,4.6,10),paint(SOFT,1.,1.0))
        line(c,x-5,y,x+5,y,1.,SOFT)
    elif mode==1:
        path(c,[(x,y-3),(x,y),(x+2.2,y+.97)],1.,SOFT)
    else:
        disk(c,x,y-2.3,2.55,SOFT,1.,1.14)
        path(c,[(x-4,y+5),(x-3,y+.92,x+3,y+.92,x+4,y+5)],1.2,SOFT)
def publish(c,state):
    if not state.publish:return
    t=state.time
    x=1290.;y=58.
    u=arrival(t,PRESENT,PRESENT+.14)
    xf(c,1590,y,.933+.067*u)
    c.translate(-300,0)
    pop(c,0,0,300,188,19,0x1F1F1F)
    for j,caption in enumerate([SITE_DOMAIN,'1m ago  ·  by Ren' if t<15.082 else 'Just now  ·  by Ren','1 change' if state.changed else 'No changes']):
        yy=25+j*30.
        domain_icon(c,16,yy,j)
        ui(c,caption,31,yy,12,SOFT if j else W)
    path(c,[(282,52),(285,55),(282,58)],1.14,DIM)
    field(c,10,122,280,30,0x333333)
    ui(c,'Get Free Domain',150,122,12,W,'Strong',.5)
    field(c,10,162,280,30,tint(BLUE,0x0674D1,pulse(t,COMMIT,.052)))
    ui(c,'Update',150,162,12,W,'Strong',.5)
    if t>COMMIT+.50:
        active=ramp(t,COMMIT+.68,GO-.15)
        lw=width(SITE_DOMAIN,12,'Text',-.012)
        line(c,31,34,31+lw,34,1.,W,active*.72*(1.-ramp(t,GO,GO+.07)))
    c.restore()
def floating(c,state):
    field(c,713,868,174,34,0x1D1D1D,16)
    rr(c,713,851,174,34,16,0x373737,1,1.)
    path(c,[(727,861),(738,868),(733,870),(730,875)],1.2,W,closed=True)
    rr(c,747,863,11,10,2,SOFT,1.,1.14)
    disk(c,774,868,5.,SOFT,1.,1.21)
    line(c,790,868,800,868,1.2,SOFT);line(c,795,863,795,873,1.2,SOFT)
    ui(c,'76%',825,868,11.5,W)
    down(c,871,868,3.)
def origin(c,state,with_cursor=True):
    rr(c,0,0,EW,EH,0,EDIT)
    field(c,PAGE_X,PAGE_Y-26,PAGE_SCALE*1200,29,0x192631,6.5)
    field(c,PAGE_X+5,PAGE_Y-26,20,20,BLUE,5)
    play(c,PAGE_X+15,PAGE_Y-26,.72)
    ui(c,'Desktop',PAGE_X+35,PAGE_Y-26,12,BLUE,'Semibold')
    ui(c,'1200',PAGE_X+92,PAGE_Y-26,12,BLUE)
    cross(c,PAGE_X+1200*PAGE_SCALE-14,PAGE_Y-26,5,BLUE)
    xf(c,PAGE_X,PAGE_Y,PAGE_SCALE)
    article(c,state.face,state.content,typing=state.typing,show=not SWAP<=state.time<8.90)
    c.restore()
    if state.selected and not SWAP<=state.time<8.858:
        outline(c,*state.bounds,d=1.24,handles=True)
    sidebar(c);inspector(c,state);toolbar(c,state);floating(c,state)
    fonts(c,state);publish(c,state)
    if with_cursor:cursor(c,state)
