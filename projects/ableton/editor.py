"""Selected regions of the Live 13 beta step editor.
Graphite theme. Layout in CSS-independent coordinates of the official 2x image.
All moving note velocities, row counts and repeat marks share the demo score.
"""
from typekit import *
from clockwork import *
from sync import attack
from sequencer import GX,GY,DX,DY,U0,V0
from math import *
from functools import lru_cache

BG=0x0F1011
SHEET=0x37383A
DIVIDE=0x1B1C1D
TAB=0x48494A
FIELD=0x272829
INK=0xF1F1F0
SOFT=0xC6C7C6
INVERT=0x141414
YELLOW=0xFFBB00
VELOCITY=0xC98C00
TEAL=0x15CBD7
ORANGE=0xFFAD39
ROW=(0xACCB91,0xF6AF52,0xB9D2DA,0xA6B6E9)
LOW=0x454648
HIGH=0x535456
ACTIVE=0x747678
def text_ui(c,s,x,y,z=19.5,i=INK,align=.5,k='Text',alpha=1.,ls=.003):
    txt(c,s,x,y,z,i,k,ls,align,alpha,base=.347)

def field(c,x,y,w,s=None,bg=FIELD,fg=INK,align=.5,h=24):
    rr(c,x,y,w,h,1,bg)
    rr(c,x,y,w,h,1,DIVIDE,1.,2.)
    if s:text_ui(c,s,x+(w*.5 if align==.5 else 5),y+h*.5,19,fg,align)

def triangle(c,x,y,ink=INK):
    path(c,[(x-7,y-4.5),(x+7,y-4.5),(x,y+5.5)],0,ink,1.,True)

def mini(c,x,y,active=False,ink=INK,paper=SHEET):
    xf(c,x,y,.81)
    rr(c,0,0,18,24,0,ink,1.,1.9)
    path(c,[(5,5),(15,12),(5,19)],0,ink,1.,True)
    rr(c,18,-1,19,26,0,ink)
    if active:
        for i in range(3):
            for j in range(3):rr(c,22+i*4,6+j*5,2,2,0,paper)
    else:
        for j in range(3):rr(c,20+[.5,4,1][j],5+j*6,[9,8,11][j],2,0,paper)
    c.restore()
def speaker(c,x,y,solo=False):
    field(c,x,y,24,'S' if solo else None,FIELD if solo else YELLOW,INK if solo else INVERT)
    if not solo:path(c,[(x+6,y+8),(x+10,y+8),(x+15,y+4),(x+15,y+20),(x+10,y+16),(x+6,y+16)],1.9,INVERT,1,True)

def chooser(c,b):
    # The right button registers at the mallet's opening location.
    d=smooth(b,3.55,4.55,1.9)
    z=mix(3.43,4.02,arrival(b,3.61,5.63,2.03))
    x=mix(232,264,d);y=145.
    # The selected clip grows into the first open editor.
    pop=smooth(b,CREATE+.063,6.17,2.02)
    rr(c,0,0,1920,1080,0,tint(SHEET,FIELD,pop))
    frame(c,960,540,z,(x,y))
    text_ui(c,'Create Clip',264,69,20.)
    for j,key in enumerate(['Notes','Step Sequencer']):
        left=59+226*j
        hover=soft(b,5.08,5.43)*j
        down=float(display_beat(b)>=CREATE)*j
        bg=tint(tint(SHEET,TAB,hover),YELLOW,down)
        ink=tint(INK,INVERT,down)
        rr(c,left,123,180,88,3,bg)
        rr(c,left,123,180,88,3,tint(0x777879,YELLOW,down),1,2)
        mini(c,left+75,141,j==1,ink,bg)
        text_ui(c,key,left+90,186,19.5,ink)
    q=smooth(b,4.23,5.54,1.76)
    x=mix(465,410,q)-11*sin(q*pi);y=mix(246,139,q)-13*sin(q*pi)
    pointer(c,x,y,.294*(1.-.14*pulse(b,CREATE,.082)),-7.,INVERT,soft(b,4.21,4.8)*(1.-pop))
    c.restore()

STEP_X=617.8
def step_fill(count):
    # The source meter begins at one step. The 7 and 12 examples occupy
    # six and eleven fifteenths of the field, respectively.
    return 54.*(count-1)/15.

def rack(c,b):
    # The left control region begins at x=362, y=54.
    rr(c,362,54,524,378,0,SHEET)
    rr(c,574,54,2,376,0,DIVIDE)
    rr(c,886,54,2,423,0,DIVIDE)
    field(c,503,85,24)
    c.drawArc(rect(507,90,16,16),180,180,False,paint(SOFT,1,2.4))
    rr(c,507,97,4,7,1,SOFT);rr(c,519,97,4,7,1,SOFT)
    rr(c,535,85,24,24,5,YELLOW);rr(c,535,85,24,24,5,DIVIDE,1.,2.)
    for y,x in [(93,545),(101,549)]:
        rr(c,540,y-1,14,2,0,INVERT);rr(c,x-1,y-3,2,6,0,INVERT)
    for x,s in [(615,'Steps'),(688,'Rate'),(763,'Dir'),(837,'Swing')]:text_ui(c,s,x,97)
    rr(c,362,124,2540,2,0,DIVIDE)
    for i,name in enumerate(NAMES):
        y=GY+DY*i
        rr(c,362,y+1,212,74,0,ROW[i])
        rr(c,362,y+75,524,2,0,DIVIDE)
        parts=name.split(' ')
        for j,s in enumerate(parts):
            text_ui(c,s,423,y+38+22*(j-(len(parts)-1)*.5),19.6,INVERT)
        speaker(c,503,y+26)
        speaker(c,535,y+26,True)
        count=span(display_beat(b),i)
        field(c,589,y+26,56)
        rr(c,590,y+27,step_fill(count),22,0,TEAL)
        # Split the label color at the value edge to preserve numerals in a dark theme.
        text_ui(c,str(count),STEP_X,y+38,20.2,k='Semibold')
        c.save();c.clipRect(rect(590,y+27,step_fill(count),22))
        text_ui(c,str(count),STEP_X,y+38,20.2,INVERT,k='Semibold');c.restore()
        field(c,657,y+26,68,'1/16')
        field(c,737,y+26,56)
        line(c,743,y+38,761,y+38,2.,INK)
        path(c,[(756,y+34),(761,y+38),(756,y+42)],2,INK)
        triangle(c,782,y+38)
        field(c,805,y+26,68,'0 %')
    rr(c,362,430,524,2,0,DIVIDE)
    rr(c,362,432,524,34,0,SHEET)
def tabs(c,b):
    rr(c,888,433,2034,33,0,SHEET)
    for j,(s,x) in enumerate(zip(TABS,(887,1033,1179,1325,1474,1621))):
        selected=(display_beat(b)<REPEAT_TAB and j==0) or (display_beat(b)>=REPEAT_TAB and j==3)
        ink=INK if selected else SOFT
        if selected:rr(c,x+1,433,144,33,0,0x606163)
        elif j==3:
            hover=soft(b,43.07,43.37)
            rr(c,x+1,433,144,33,0,TAB,hover)
        rr(c,x+145,433,2,33,0,DIVIDE)
        text_ui(c,s,x+49,449,19.1,ink,0)
        if j==0:
            for k in range(4):rr(c,x+17+k*4,453-k*4,2,5+k*4,0,ink)
        if j==1:
            for k in [0,5]:disk(c,x+27+k,449,6,ink,1.,2)
        if j==2:
            disk(c,x+30,449,6,ink,1.,2)
            c.drawArc(rect(x+20,440,18,18),272,176,False,paint(ink,1.,2))
        if j==3:
            disk(c,x+23,449,6,ink,1.,2)
            for k in [0,5]:c.drawArc(rect(x+20+k,443,12,12),307,106,False,paint(ink,1.,2))
        if j==4:
            disk(c,x+31,448,6,ink,1.,2)
            line(c,x+21,448,x+24,448,1.6,ink);line(c,x+38,448,x+41,448,1.6,ink)
        if j==5:
            for k in range(4):disk(c,x+25+k%2*10,444+k//2*10,3.4,ink,1.,0 if k==1 else 2.)
def phases(c,b):
    rr(c,888,54,2034,70,0,SHEET)
    rr(c,888,54,2034,8,0,DIVIDE)
    progress=((b-LAUNCH)%16.)/16. if b>=LAUNCH else 0.
    rr(c,888,54,2034*progress,6,0,ORANGE)
    for j in [0,4,8,12]:
        x=GX+j*DX
        if j:rr(c,x,102,2,22,0,DIVIDE)
        text_ui(c,str(1+j),x+6,110,17.,align=0)
def surface_color(v,active,j,hot):
    # The physical keys inherit the exact screen color on the match frame.
    if v:return tint(0xFFD98B if active else YELLOW,0xFFF4D4,hot)
    ink=ACTIVE if active else (LOW if j//4%2==0 else HIGH)
    return tint(ink,0xAAA9A8,hot)
def cell(c,b,i,j,x,y,w=DX-4,h=70.,factor=1.,flat=0.,hot=0.):
    if c.quickReject(rect(x-1,y-1,w+2,h+2)):return
    now=display_beat(b)
    active=playhead(now,i)==j
    v=velocity(now,i,j)
    ink=surface_color(v,active,j,hot)
    if v:
        head=(1.-v/127.)*(h-2.)
        dark=0xD69D40 if active else VELOCITY
        rr(c,x,y,w,h,4,dark,factor)
        rr(c,x,y+head,w,h-head,4,ink,factor)
        rr(c,x,y+head,w,min(8.,h-5.-head),0,ink,factor)
        if flat:rr(c,x,y,w,h,4,ink,flat)
        n=repeat(now,i,j)
        if now>=REPEAT[0] and i==2 and j==12 and flat<.98:
            for k in range(8):
                inner=(w-16)/8.
                rr(c,x+8+k*inner,y+h-20,inner-2.,12,0,0x201400 if k<n else 0xC59819,1.-flat)
    else:
        rr(c,x,y,w,h,4,ink,factor)

def tiles(c,b,rows=(0,1,2,3),flat=.0):
    for i in rows:
        for j in range(span(display_beat(b),i)):
            cell(c,b,i,j,GX+DX*j+2,GY+DY*i+3,flat=flat)
def live(c,b):
    rr(c,362,54,2560,412,0,DIVIDE)
    rack(c,b)
    phases(c,b)
    tiles(c,b)
    tabs(c,b)

def interaction(b):
    pos=[(5.72,903,236),(6.47,934,296)]
    for t,i,j,v in ACTIVATE[:10]:
        x=U0+j*DX;y=V0+i*DY
        pos.extend([(t-.094,x+5,y-2),(t+.086,x,y)])
    # Keep the tip on the value being dragged. Motion is compressed during a numeric scrub.
    pos.extend([(16.41,635,237),(TRIM[0],635,237),(TRIM[1],635,248),
                (18.72,635,248),(19.47,813,321),(35.97,1270,291)])
    for t,i,j,v in ACTIVATE[10:]:
        x=U0+j*DX;y=V0+i*DY
        pos.extend([(t-.115,x+4,y-2),(t+.071,x,y)])
    x=U0+4*DX
    # Use the same velocity-to-height scale as cell(), so the tip touches
    # the fill edge throughout the drag, including the first snare roll.
    def level(v):return GY+2*DY+3+(1.-v/127.)*68.+.44
    pos.extend([(40.02,x,level(111)),(VEL[0],x,level(111)),(VEL[1],x,level(46)),(42.12,x,level(46)),
                (43.46,1453,450),(43.74,1453,450),(45.01,U0+12*DX,320),(REPEAT[0],U0+12*DX,320),
                (REPEAT[1],U0+12*DX,299),(46.79,U0+12*DX,299),(47.57,2701,654)])
    a,x,y=pos[0]
    for d,xx,yy in pos[1:]:
        if b<=d:
            if a==VEL[0]:return x,level(velocity(b,2,4))
            t=smooth(b,a,d,1.73 if a not in (TRIM[0],VEL[0],REPEAT[0]) else 1.36)
            return mix(x,xx,t)+sin(t*pi)*(yy-y)*.051,mix(y,yy,t)-sin(t*pi)*min(66,abs(xx-x)*.093)
        a,x,y=d,xx,yy
    return x,y

def finger(c,b,tip,scale=1.):
    down=max(pulse(b,t,.101) for t in flicks())
    press=max(soft(b,a-.08,a+.02)*(1.-soft(b,d,d+.17)) for a,d in [TRIM,VEL,REPEAT])
    alpha=(1.-soft(b,18.22,18.64))*soft(b,5.91,6.19) if b<24. else soft(b,35.98,36.31)*(1.-soft(b,46.62,46.85))
    pointer(c,*tip,scale*(1.-.15*down-.09*press),-9.,INVERT,alpha)

