"""Reconstruction of the April 2025 launch UI. Layout units follow the official 1920x1080 demo."""
from glyph import *
from math import *
ink=0x202124
blue=0x4457F5
violet=0x912FE8
rule=0xDADCE0
muted=0x80868B
paper=0xFFFFFF
W=paper
mid=0x56595E
SOURCE='Subpixels','Mixing light','Viewing distance'
TITLE='RGB screens'
MAPNAME='Color on RGB screens'
TOPICS='Pixels','Mixing light','What we see'
DETAIL='Yellow','Cyan','Magenta'
D=0x1B1C1D
def page(w,h,scale,bg=W):
    p=sk.Surface(round(w*scale),round(h*scale))
    c=p.getCanvas();c.scale(scale,scale);c.clear(g.color(bg) if bg is not None else 0)
    return p,c
def result(p):
    return p.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def L(c,t,x,y,z=17,C=D,weight=410,align=0,ls=-.003):
    label(c,t,x,y,z,C,weight,ls,align,base=.341)
def icon(c,code,x,y,z=22,color=ink):
    g.xf(c,x-z*.5,y-z*.5,z/24.)
    def P(*points,s=1.9,closed=False):
        g.path(c,points,s,color,closed=closed)
    def seg(x,y,X,Y,w=1.8):
        g.line(c,x,y,X,Y,w,color)
    if code=='search':
        g.disk(c,10,10,5.75,color,1,2.1)
        seg(14.25,14.25,20,20,2.16)
    elif code=='discover':
        P((16,12),(15.6,15,12,17,9,16.5),(1,15,2,3,11,4))
        seg(14.25,14.25,20,20,2.)
        P((17,1),(18.3,4.7),(22,6),(18.3,7.3),(17,11),(15.7,7.3),(12,6),(15.7,4.7),s=0,closed=True)
    elif code=='sort':
        for y,w in [(7,18),(11.5,13),(16,8)]:seg(3,y,3+w,y)
    elif code=='more':
        for y in (5,12,19):g.disk(c,12,y,1.9,color)
    elif code=='panel':
        g.rr(c,3,4,18,16,.55,color,1,2.2);seg(15,4,15,20,2.2)
    elif code=='add':
        seg(5,12,19,12,2.);seg(12,5,12,19,2.)
    elif code=='source':
        g.rr(c,2,5,20,14,.5,color,1,1.7)
        g.rr(c,3.8,6.6,10.8,5.8,0,color)
        g.rr(c,16,6.6,4.6,10.8,.0,color);seg(4.5,15,14,15,1.6)
    elif code=='check':
        g.rr(c,3,3,18,18,.5,color,1,1.86)
        P((7.5,11.8),(11.,15.2),(17.2,8.5),s=2.1)
    elif code=='map':
        P((3.,4.7),(9.,2.8),(15.,4.7),(21.,2.8),(21.,19.5),(15.,21.3),(9.,19.5),(3.,21.3),closed=True)
        seg(9.,3.,9.,19.,1.4);seg(15.,5.,15.,21.,1.4)
    elif code=='note':
        g.rr(c,3.8,3.8,16.4,16.4,.85,color,1,1.7)
        for i,w in enumerate((9,9,5)):seg(7.5,8.+4*i,7.5+w,8.+4*i,1.6)
    elif code=='voice':
        for i,h in enumerate((3.,7.,10.,5.,2.)):seg(3.+4.4*i,12.-h,3.+4.4*i,12.+h,1.9)
        P((16,0),(17,3),(20,4),(17,5),(16,8),(15,5),(12,4),(15,3),s=0,closed=True)
    elif code=='info':
        g.disk(c,12,12,9.2,color,1,1.55)
        seg(12,11,12,16,1.75);g.disk(c,12,7.75,1.11,color)
    elif code=='study':
        P((1.8,9),(12,4),(22.2,9),(12,14),closed=True)
        P((6,12),(6,16.8),(12,20),(18,16.8),(18,12));seg(22.2,9,22.2,16)
    elif code=='faq':
        P((3,4),(21,4),(21,17),(7,17),(3,21),closed=True)
        for y in (7.5,10.5,13.5):
            g.disk(c,7,y,.9,color);seg(10,y,17,y,1.4)
    elif code=='time':
        pts=[(3,17),(9.3,10),(15,15),(21.5,7.5)]
        P(*pts)
        for x,y in pts:g.disk(c,x,y,1.69,color)
    elif code=='save':
        P((7,3),(17,3),(15,5),(15,11),(18,14),(6,14),(9,11),(9,5),closed=True,s=1.65)
        seg(12,14,12,21)
    elif code=='copy':
        g.rr(c,7.,2.8,13.8,16.4,.8,color,1,1.7)
        for y in (7,10,13,16,19,22):g.disk(c,3.8,y,.84,color)
        for x in (7,10,13,16):g.disk(c,x,22,.84,color)
    elif code=='again':
        P((12,5),(24,6,21,21,12,21),(6,21,4,17,4,13),s=1.7)
        P((15,1.5),(11,5),(15,8.8),s=1.8)
    elif code in ('up','down'):
        if code=='down':c.rotate(180,12,12)
        P((3,10),(8,10),(14,3),(15.5,4),(14,10),(21,10),(21,12),(18.4,20),(3,20),s=1.75,closed=True)
        seg(7,10.5,7,19.5,1.7)
    else: raise KeyError(code)
    c.restore()
def action(c,x,y,w,t,sym='',tone=D,fill=W,fg=D,h=36,z=15.3):
    g.rr(c,x,y-h/2,w,h,h*.5,fill)
    if fill==W:g.rr(c,x,y-h/2,w,h,h*.5,rule,1.,1.)
    span=wide(t,z,531,-.003)
    cx=x+w/2
    if sym:icon(c,sym,cx-span/2.-3,y,z*1.35,tone)
    L(c,t,cx+(12.2 if sym else 0.),y,z,fg,531,.5)
def header(c,t,w):
    L(c,t,19,32.5,19.8,D,551)
    g.line(c,0.,64.25,w,64.25,1.,rule)
def panel(c,x,y,w,h):
    g.rr(c,x,y+11,w,h,22,0x1D2234,.115,0,10)
    g.rr(c,x,y,w,h,22,W)
def sources(c):
    w=397
    header(c,'Sources',w)
    for k,i in enumerate(('search','sort','more','panel')):icon(c,i,w-146+k*38,32.5,22)
    action(c,19,121,167,'Add source','add')
    action(c,193,121,184,'Discover sources','discover')
    L(c,'Select all sources',19,188)
    icon(c,'check',366,188,20,muted)
    for i,t in enumerate(SOURCE):
        y=239+i*42
        icon(c,'source',30,y,21.5,muted)
        icon(c,'check',366,y,20,muted)
        L(c,t,56,y)
def chat(c):
    header(c,'Chat',812)
    g.disk(c,87,180,34,0xFECF2F)
    g.disk(c,75,167,11,0xFFDE63)
    L(c,TITLE,46,271,42,D,457,ls=-.009)
    L(c,'3 sources • Just now',46,324,16.4)
    for j,line in enumerate(('These notes explore how an RGB display makes color. They connect the structure',
                            'of a pixel to the way we see light.')):
        L(c,line,46,361+26*j,16.9)
    action(c,46,437,153,'Save to note','save')
    for j,i in enumerate(('again','copy','up','down')):icon(c,i,229+45*j,437,22)
    for j,(s,t,color) in enumerate([('note','Add note',0xDBC128),('voice','Audio Overview',blue),('map','Mind Map',violet)]):
        action(c,46+243*j,520,233,t,s,color)
    g.rr(c,19.,749.,774.,189.,16.8,rule,1,1.)
    L(c,'Start typing…',39,790,18,0xADB1B5)
    L(c,'3 sources',644,790,14.2,0xADB1B5)
def studio(c):
    w=397
    header(c,'Studio',w)
    icon(c,'panel',357,32.5,22.)
    L(c,'Audio Overview',19,103)
    icon(c,'info',365,102.,22.)
    g.rr(c,19,141,358,143,18,rule,1.,1.)
    g.disk(c,57,182,22.5,0xEDF0FB);icon(c,'voice',57,182,27,blue)
    L(c,'Deep dive conversation',94,171)
    L(c,'2 hosts (English only)',94,197,17.,muted)
    action(c,34,247,160,'Customize')
    action(c,203,247,160,'Generate',fill=blue,fg=W)
    g.line(c,0,312,w,312,1.,rule)
    L(c,'Notes',19,349)
    for j,i in enumerate(('search','sort','more')):icon(c,i,288+38*j,349,22.)
    action(c,19,406,358,'Add note','add')
    for i,(t,s) in enumerate([('Study guide','study'),('Briefing doc',''),('FAQ','faq'),('Timeline','time')]):
        action(c,19+184*(i%2),452+47*(i//2),174,t,s)
def saved(c):
    icon(c,'map',35,560,20.5,violet)
    L(c,MAPNAME,62,560,17.,D)
    L(c,'Click to open the Mind Map',62,585,17.,muted)
def test():
    im,c=page(1920,1080,1,0xE2F8F2)
    for draw,x,w in [(sources,138,397),(chat,553,812),(studio,1384,397)]:
        panel(c,x,30,w,990)
        g.xf(c,x,30)
        draw(c)
        if draw==studio:saved(c)
        c.restore()
    cv.imwrite(str(F/'study.png'),result(im)[:,:,:3][:,:,::-1])
if __name__=='__main__':test()

