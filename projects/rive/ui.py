"""Measured Rive editor redraws, in the coordinates of the public two-pixel UI captures.

Only a working area is shown. Project names, keys, shapes, controls, levels
and timings are original. No screenshot pixels enter the picture.
"""
from motion import *
TAB='#1E1E1E'
PANE='#272727'
BORDER='#101010'
EDGE='#474747'
NODE='#282828'
DIM='#898989'
SOFT='#ABABAB'
LIT='#EFEFEF'
SELECT='#2576B2'
LIGHTBLUE='#30A5FF'
GREEN='#2DCEB5'
SHEETW=1160
MAG=W/SHEETW
@memo(1)
def mono_font():
    tt=TTFont(A/'Mono.ttf')
    return tt,tt.getGlyphSet(location={'wght':435}),tt['head'].unitsPerEm
@memo(60)
def mono_glyph(ch):
    tt,gs,upem=mono_font()
    name=tt.getBestCmap()[ord(ch)]
    pen=Pen(gs)
    gs[name].draw(pen)
    return mapxy(pen.p,sx=1/upem,sy=-1/upem),gs[name].width/upem
@memo(180)
def monos(s):
    p=sk.Path();x=0
    for ch in s:
        glyph,w=mono_glyph(ch);p.addPath(glyph,x,0)
        x+=w
    return p
def fixed(c,s,em,x,y,v,align='c'):
    p=monos(s)
    l,t,r,b=bounds(p)
    fill(c,mapxy(p,x-{'l':l,'c':(l+r)/2,'r':r}[align]*em,y-(t+b)*.5*em,em),v)
def txlabel(c,word,x,y,v=SOFT,a=1,em=24,align='c',wt=488):
    return label(c,word,em,x,y,v,align,a,wt,-.018)
def rule(c,x0,y0,x1,y1,v=DIM,weight=2,a=1):line(c,x0,y0,x1,y1,v,weight,a,False)
def chev(c,x,y,v=SOFT,sz=5,ang=0,weight=2):
    with tx(c,x,y,1,angle=ang):
        fill(c,poly([(-sz,-.5*sz),(0,.5*sz),(sz,-.5*sz)],False),v,1,weight,cap=False)
def arrow(c,x,y,v=DIM,size=1,ang=0):
    with tx(c,x,y,size,angle=ang):
        rule(c,-13,0,12,0,v)
        chev(c,9,0,v,6.6,-90)
def plus(c,x,y,size=9,v=DIM,ang=0):
    with tx(c,x,y,1,angle=ang):
        rule(c,-size,0,size,0,v);rule(c,0,-size,0,size,v)
def more(c,x,y,v=DIM,k=1):
    for i in [-1,0,1]:dot(c,x+i*8.6*k,y,1.9*k,v,1,1.75*k)
def search(c,x,y,v=DIM):
    dot(c,x-2,y-2,8,v,1,2)
    rule(c,x+3,y+3,x+11,y+11,v,2)
def control_symbol(c,x,y,v=DIM):
    for dx,dy in [(0,-8),(-8,8),(8,8)]:
        box(c,x+dx-5.8,y+dy-4,11.6,8,v,1,0,2)
    rule(c,x-8,y+4,x-2,y-4,v)
    rule(c,x+8,y+4,x+2,y-4,v)
def layers(c,x,y,v=DIM):
    fill(c,poly([(x-11,y-6),(x,y-11),(x+11,y-6),(x,y-1)]),v,1,2)
    for off in (0,5):fill(c,poly([(x-11,y+off),(x,y+5+off),(x+11,y+off)],False),v,1,2)
def pin(c,x,y,v=DIM):
    fill(c,poly([(x-4,y-10),(x+5,y-10),(x+4,y-6),(x+8,y),(x-8,y),(x-4,y-6)]),v,1,2)
    rule(c,x,y,x,y+11,v)
def expand(c,x,y,v=DIM):
    for n in range(4):
        with tx(c,x,y,1,angle=n*90):
            fill(c,poly([(-4,-10),(-10,-10),(-10,-4)],False),v,1,2,cap=False)
    for n in range(2):
        with tx(c,x,y,1,angle=n*180):rule(c,-10,10,-3,3,v)
def slide(c,x,y,v=DIM):
    for n in [-1,1]:
        rule(c,x-8,y+4*n,x+8,y+4*n,v)
        chev(c,x+8*n,y+4*n-2*n,v,4,-90*n)
def play(c,x,y,v=DIM,on=False):
    if on:
        for i in [-1,1]:box(c,x+i*5-2.6,y-9.2,5.2,18.4,v,1,0,1.8)
    else:fill(c,poly([(x-6,y-10),(x-6,y+10),(x+9,y)]),v,1,1.85,cap=False)
def guide(c,x,y,v=DIM):
    rule(c,x-11,y,x+10,y,v)
    for i in (-7,0,7):
        a,b=((3,8) if i==0 else (-8,9))
        rule(c,x+i,y+a,x+i,y+b,v)
    fill(c,poly([(x-5,y-10),(x+5,y-10),(x,y-4)]),v,1,1.8)
def ease_icon(c,x,y,v=DIM):
    with tx(c,x,y):
        p=sk.Path();p.moveTo(-11,8);p.cubicTo(5,8,-5,-8,11,-8)
        fill(c,p,v,1,2)
        for i in [-1,1]:
            dot(c,5*i,8*i,1.8,v,1,1.8);rule(c,-6*i,8*i,3*i,8*i,v,1.5)
def loop(c,x,y,v=DIM):
    for d in [0,180]:
        with tx(c,x,y,1,angle=d):
            p=sk.Path();p.moveTo(-8,6);p.cubicTo(-17,-9,-4,-7,3,-7)
            fill(c,p,v,1,1.9);chev(c,1,-7,v,4.7,-90)
def listen(c,x,y,v=DIM):
    p=svg('M0 10 C-14 10 -14 -11 0 -11 C9 -11 13 -3 9 2 M-3 6 C-10 2 -7 -6 -1 -6 C3 -6 5 -3 5 -1 M-2 -2 L-2 11 L2 7 L8 7 Z')
    fill(c,mapxy(p,x,y),v,1,1.75)
def pencil(c,x,y,v=DIM):
    p=svg('M 2 -9 H-9 V10 H9 V1 M -4 5 L-3 1 L7 -9 Q11 -8 10 -5 L0 5 Z')
    fill(c,mapxy(p,x,y),v,1,2)
def tabstrip(c,current,playing=False,zoom=100):
    """Geometry keyed to the current editor docs' transition-properties panel."""
    box(c,0,0,SHEETW,64,BORDER)
    box(c,0,4,SHEETW,56,TAB)
    play(c,29,32,LIT if playing else DIM,playing)
    x=62
    for title,w in [('State Machine 1',288),('Idle',140),('Hover',164),('Press',162)]:
        on=title==current;v=LIT if on else DIM
        box(c,x,4,w,56,PANE if on else TAB)
        box(c,x-4,3,4,58,BORDER)
        if title.startswith('State'):control_symbol(c,x+30,32,v)
        else:arrow(c,x+29,32,v)
        txlabel(c,title,x+54,32,v,align='l')
        plus(c,x+w-26,32,12,v=DIM,ang=45)
        x+=w+4
    box(c,x-4,3,4,58,BORDER)
    txlabel(c,f'{int(round(zoom))}%',x+17,32,DIM,align='l')
    chev(c,x+88,32,DIM,4)
    txlabel(c,'>_',x+124,32,DIM,em=21)
    box(c,x+133,11,40,42,'#424242',1 if current.startswith('State') else 0,3)
    layers(c,x+153,32,LIT if current.startswith('State') else DIM)
    pencil(c,x+194,32,DIM)
    listen(c,x+235,32,DIM)
    plus(c,x+275,32,10)
    expand(c,x+315,32,DIM)
def keyshape(c,x,y,v,major=False,sz=9):
    p=poly([(x-sz,y-sz),(x+sz,y-sz),(x+sz,y),(x,y+sz),(x-sz,y)]) if major else poly([(x-sz,y),(x,y-sz),(x+sz,y),(x,y+sz)])
    fill(c,p,v)
def scrub(f):
    return 24*s(f,558,624)
def place_key(time):
    return 523+time*24
def timeline(c,current,readout):
    tabstrip(c,'Hover')
    x0=502
    with tx(c,0,64):
        box(c,0,0,SHEETW,392,TAB)
        box(c,x0,0,SHEETW-x0,394,UI)
        box(c,x0-4,0,4,391,BORDER)
        box(c,5,4,162,50,'#171717',1,5)
        fixed(c,f'00:00:{int(round(readout)):02}',25,74,30,SOFT)
        chev(c,153,30,DIM,4)
        box(c,171,4,158,50,'#171717',1,5)
        box(c,174,8,49,42,'#454545',1,3)
        arrow(c,198,30,LIT);loop(c,248,30,DIM);arrow(c,300,30,DIM)
        chev(c,290,30,DIM,6.5,90)
        more(c,353,29);search(c,390,29);guide(c,433,29);ease_icon(c,475,29)
        for i,ch in enumerate(('All Keys','Left fold','Right fold')):
            y=92+i*61
            if i:
                chev(c,56,y,DIM,4,-90)
                with tx(c,29,y,1):
                    fill(c,svg('M-10 10 C5 10 -6 -10 10 -10'),DIM,1,2.4)
                    dot(c,-10,10,2.25,DIM,1,1.55)
                    dot(c,10,-10,2.25,DIM,1,1.55)
            txlabel(c,ch,70 if i else 18,y,DIM,align='l')
            keyshape(c,x0-36,y,LIGHTBLUE,False,9)
            rule(c,x0,y-30,SHEETW,y-30,BORDER,2)
        box(c,x0,3,SHEETW-x0,16,'#282828')
        box(c,x0+2,3,14,16,SELECT)
        for i in range(27):
            x=place_key(i)
            if i%5==0:
                rule(c,x,26,x,59,'#3A3A3A')
                fixed(c,'00:00s' if not i else f'{i}f',20,x+9,38,DIM,'l')
            else:rule(c,x,50,x,58,'#303030')
        for row,frames in enumerate(((0,8,10,15,18,24),(0,8,15,24),(0,10,18,24))):
            for i in frames:
                keyshape(c,place_key(i),92+row*61,'#8C8C8C' if abs(i-current)>.75 else LIGHTBLUE,True,9)
        x=place_key(current)
        rule(c,x,33,x,360,SELECT,2)
        fill(c,poly([(x-10,23),(x+10,23),(x,40)]),SELECT)

def condition(c,y):
    with tx(c,0,y):
        box(c,0,0,SHEETW,200,BORDER)
        box(c,0,4,213,56,PANE)
        box(c,217,4,SHEETW-217,56,TAB)
        box(c,369,3,4,60,BORDER)
        with tx(c,28,32):
            for x1,y1,x2,y2 in [(-10,0,6,-8),(-10,0,6,8)]:
                rule(c,x1,y1,x2,y2,DIM)
            for x1,y1 in [(-10,0),(6,8),(6,-8)]:dot(c,x1,y1,3.8,TAB);dot(c,x1,y1,3.8,DIM,1,2)
        txlabel(c,'Conditions 1',53,32,LIT,align='l')
        listen(c,242,32,DIM);txlabel(c,'Actions',262,32,DIM,align='l')
        more(c,1007,32)
        expand(c,1048,32);pin(c,1088,32);plus(c,1132,32,11)
        box(c,0,64,SHEETW,108,UI)
        txlabel(c,'if',22,106,DIM)
        box(c,47,75,275,63,TAB,1,9)
        box(c,47,75,275,63,'#363636',1,9,4)
        box(c,105,78,4,57,'#393939')
        txlabel(c,'./',77,106,DIM,em=25)
        txlabel(c,'pressed',120,106,WHITE,align='l')
        chev(c,300,106,DIM,5)
        box(c,331,77,51,59,TAB,1,7)
        box(c,331,77,51,59,'#323232',1,7,4)
        slide(c,357,106)
        box(c,392,75,110,63,BORDER,1,8)
        box(c,392,75,110,63,'#343434',1,8,4)
        box(c,398,81,48,51,'#424242',1,3)
        txlabel(c,'=',422,106,LIT);txlabel(c,'≠',473,106,DIM)
        for x,w,s1 in [(513,159,'Value'),(682,116,'true')]:
            box(c,x,75,w,63,TAB,1,7)
            box(c,x,75,w,63,'#353535',1,7,4)
            txlabel(c,s1,x+13,106,LIT,align='l')
            chev(c,x+w-23,106,DIM,5)
        rule(c,820,106,842,106,DIM)

def data_bind(c,f,number,preview=None):
    """Right-click on the host control’s X field, bind to the VM's bass level."""
    active=hold(f,1214,1228,1367,1381)
    yellow=hold(f,1230,1234,1330,1334)
    done=s(f,1330,1335)
    box(c,0,0,638,340,INK)
    if preview:
        with win(c,0,31,379,310):preview(c,f,number)
    box(c,379,0,259,340,COAL)
    box(c,0,0,639,30,TAB)
    for lab,x,y in [('92.8%',315,15),('Position',388,158),('Scale',388,187),('Rotation',388,217),('Style',388,247)]:
        txlabel(c,lab,x,y,DIM,1,12,'l' if x==388 else 'c')
    chev(c,338,15,DIM,2.2,0,1)
    for i in range(6):
        x=395+38*i
        rule(c,x-7,8,x-7,22,DIM,1)
        for j in range(2):box(c,x-5,10+6*j,7+4*(j%2),3,DIM,1,.6)
    for j,word in enumerate(('Layout selection','Convert to Layout','Convert to N-Slice')):
        box(c,386,37+j*32,243,29,'#3A3A3A',1,3)
        txlabel(c,word,390,51+j*32,DIM,1,12,'l')
        with tx(c,616,52+j*32,.5):expand(c,0,0)
    rule(c,379,139,638,139,BORDER,2)
    for i,(tag,value) in enumerate((('X',str(number)),('Y','250'),('X','100%'),('Y','100%'))):
        x=456+80*(i%2);y=157+(i//2)*30
        if not i:
            box(c,x,y-14,76,28,TAB,active,2)
            v=color(color(EDGE,'#F6CB68',yellow),GREEN,done)
            box(c,x,y-14,76,28,v,active,2,1.2)
            fg=color(color(LIT,'#FFD96B',yellow),GREEN,done)
        txlabel(c,tag,x+8,y,DIM,1,12)
        txlabel(c,value,x+22,y,fg if i==0 else LIT,1,12,'l')
    txlabel(c,'0°',478,217,LIT,1,12,'l')
    txlabel(c,'Group',462,247,LIT,1,12,'l');chev(c,610,247,DIM,2,0,1)
    rule(c,379,263,638,263,BORDER,2)
    txlabel(c,'Computed Transform',386,278,DIM,1,12,'l')
    rule(c,379,293,638,293,BORDER,2)
    txlabel(c,'Blend',386,310,DIM,1,12,'l')
    if f>=1231 and f<1370:
        q=hold(f,1231,1239,1358,1370)
        pop(c,f,q)
def pop(c,f,r):
    u=hold(f,1274,1280,1330,1335)
    selected=s(f,1327,1332)
    with tx(c,445,157,.965+.035*r):
        c.translate(-445,-157)
        box(c,176,145,265,90,'#000000',r*.56,5,blur=11)
        box(c,181,142,259,92,UI,r,3)
        box(c,181,142,259,92,EDGE,r,3,1)
        fill(c,poly([(439,151),(445,157),(439,163)]),UI,r)
        fill(c,poly([(440,151),(445,157),(440,163)],False),EDGE,r,.85)
        txlabel(c,'Data Bind',189,157,LIT,r,12,'l',560)
        for j,wrd in enumerate(('Property','Convert')):
            txlabel(c,wrd,189,186+j*30,SOFT,r,12,'l')
            box(c,255,172+j*30,155,28,'#101010',r,2)
            chev(c,402,186+j*30,DIM,2,0,.9)
            rule(c,421,186+j*30,430,186+j*30,DIM,1,r)
        txlabel(c,'Add a converter',260,216,'#555555',r,12,'l')
        txlabel(c,'View Model Property',260,186,'#696969',r*(1-max(u,selected)),11.75,'l')
        txlabel(c,'bass',260,186,WHITE,r*selected,12,'l')
        box(c,255,172,155,28,LIGHTBLUE,u,2,1)
        box(c,416,147,19,20,'#434343',r,1)
        txlabel(c,'./',426,157,WHITE,r,11)
        with tx(c,357,157,.47):arrow(c,0,0,DIM,1,180)
        with tx(c,381,157,.44):arrow(c,0,0,DIM);chev(c,-10,0,DIM,5,90)
        with tx(c,403,157,.47):arrow(c,0,0,DIM)
        if u>0:
            with win(c,246,202,178,104*u):
                box(c,249,204,165,89,'#101010',1,4)
                box(c,249,204,165,89,EDGE,1,4,.9)
                txlabel(c,'Audio',258,219,'#969696',1,10,'l')
                rule(c,293,219,407,219,EDGE,1)
                box(c,250,231,163,29,PANE,s(f,1295,1304))
                txlabel(c,'bass',258,245,LIT,1,12,'l')
                txlabel(c,'highs',258,274,DIM,1,12,'l')
def bind_pointer(c,f):
    if f<1205:return
    x=knots(f,(1205,607),(1232,492),(1240,492),(1273,380),(1285,377),(1308,318),(1334,307),(1361,302))
    y=knots(f,(1205,299),(1232,159),(1240,159),(1273,187),(1285,187),(1308,242),(1334,246),(1361,274))
    cursor(c,x,y,.443,hold(f,1205,1217,1345,1365),tri(f,1227,1232,1236)+tri(f,1268,1274,1279)+tri(f,1323,1329,1335))
