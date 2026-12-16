"""Perplexity's web controls, measured in nominal CSS pixels.
Search source checker from the July 27 release. Computer composer + active
modes from the autumn 2026 web release. Hanken Grotesk substitutes for PPLX.
"""
from paper import *

DARK='#181715'
ACTIVE='#13747a'
CONTROL='#f7f7f5'
EDGE='#deddd9'
INK='#25231e'
MUTE='#716f6b'
GHOST='#97948e'
QUESTION='Why do the colors move?'
FOLLOW='Let me change the bubble’s thickness.'
WIDTH=520
ATT=78
PHOTO=(17,15,ATT,ATT)
HOME=(0,0,WIDTH,192)
R=16
# Curves respect a 16px icon box; handles/gesture are separate paths.
def icon(c,kind,x,y,col=INK,a=1,z=1):
    if a<=0:return
    with local(c,x,y,z):
        def l(x1,y1,x2,y2,stroke=1.16):line(c,x1,y1,x2,y2,col,stroke,a)
        def d(cx,cy,r,s=0):disc(c,cx,cy,r,col,a,s)
        def box(x1,y1,w,h,r=1.4,s=1.12):rect(c,x1,y1,w,h,col,r,a,s)
        def p(data,s=1.12):drawpath(c,data,col,a,s)
        if kind=='plus':
            l(-6,0,6,0);l(0,-6,0,6)
        elif kind=='check':
            p("M-5 0 L-1 4 L5.3 -3.4",1.3)
        elif kind=='close':
            l(-4,-4,4,4);l(4,-4,-4,4)
        elif kind=='up':
            p("M0 5V-5M-4.1 -.9 L0 -5 L4.1 -.9",1.27)
        elif kind=='down':
            p("M-3.75 -1.7L0 2.1L3.75 -1.7")
        elif kind=='right':
            p("M-1.6 -3.7L2 0L-1.6 3.7")
        elif kind=='search':
            d(-1.4,-1.4,4.35,1.12);l(1.7,1.65,5.63,5.58)
        elif kind=='computer':
            box(-5.1,-5.1,10.2,7.55,1.3,1.09)
            l(-1.1,-1.99,-1.1,-.8,1.03);l(1.1,-1.99,1.1,-.8,1.03)
            l(-6.19,5.1,6.19,5.1,1.14)
        elif kind=='microphone':
            box(-2.2,-6.59,4.4,7.96,2.2)
            p('M-4.58 -1.1 C-4.58 5.18 4.58 5.18 4.58 -1.1 M0 3.68V6.46 M-2.37 6.46 H2.37')
        elif kind=='voice':
            for dx,h in [(-6.9,.98),(-3.52,4.26),(0,6.32),(3.52,3.8),(6.9,.85)]:l(dx,-h,dx,h,1.6)
        elif kind=='globe' or kind=='web':
            if kind=='web':c.translate(-1.2,-1.2);c.scale(.79,.79)
            d(0,0,6.4,1.07);l(-6.4,0,6.4,0,1.05)
            p('M0 -6.4C-4 -3.7 -4 3.7 0 6.4C4 3.7 4 -3.7 0 -6.4Z',1.03)
            if kind=='web':
                disc(c,5.2,5.9,4.1,PAPER,a)
                d(5.2,5.9,2.88,1.2);l(7.5,8,10.1,10.6,1.3)
        elif kind=='sources':
            box(-6,-5.36,8.55,9.9,1.42)
            p('M-2.9 -2.35H-.5M-2.9 .1 H-.65M5 -3H6V6.1Q6 6.6 5.5 6.6H-2')
        elif kind=='image':
            box(-6.42,-6.45,12.84,12.91,2.34)
            d(2.42,-2.61,.78)
            p("M-6.2 1.53L-3.52 -.87Q-2.38 -2.06 -1.1 -.75L1.56 2Q2.62 3.1 3.6 2L5.88 .16")
        elif kind=='shield':
            p('M0 -6.36C1.68 -4.92 4.24 -4.78 5.71 -4.53 V-.96C5.71 2.49 3.26 4.83 0 6.35C-3.26 4.83 -5.71 2.49 -5.71 -.96V-4.53C-4.24 -4.78 -1.68 -4.92 0 -6.36Z')
            p('M-2.38 -.37 L-.42 1.49 L2.91 -1.83',1.18)
        elif kind=='expand':
            p("M-5.62 -.57V5.62H.57M5.62 .57V-5.62H-.57M5.04 -5.04L-5.04 5.04")
        elif kind=='fit':
            p("M-5.5 -1.9V-4A1.5 1.5 0 0 1 -4 -5.5H-1.9 M1.9 -5.5 H4 A1.5 1.5 0 0 1 5.5 -4 V-1.9 M5.5 1.9V4 A1.5 1.5 0 0 1 4 5.5H1.9 M-1.9 5.5 H-4 A1.5 1.5 0 0 1 -5.5 4V1.9")
        elif kind=='panel':
            box(-5.86,-5,11.72,10,1.28);l(1.4,-5,1.4,5)
        elif kind=='share':
            p('M-6.2 5.4Q-4.2 -1.1 1 -2.48V-5.92L6.2 -.69L1 4.46V1.44Q-2.7 1.59 -6.2 5.4Z')
        elif kind=='more':
            for dx in [-4.6,0,4.6]:d(dx,0,1.07)
        elif kind=='high':
            for j in range(3):
                for i in range(3):disc(c,(i-1)*4.5,(j-1)*4.5,1.38,col,a*(1. if i==1 or j==1 else .27))
        elif kind=='pin':
            p('M-1 -5L5 1M-4.9 .1L.05 5.1M-3.31 1.52L.06 -3.93 M-1.55 3.3L3.95 -.03M-2.51 2.55L-6.1 6.12')
        elif kind=='download':
            p("M0 -6V2.6M-3.35 -.5L0 3L3.35 -.5 M-5.88 3.86V4.76Q-5.88 5.98 -4.5 5.98H4.5Q5.88 5.98 5.88 4.76V3.86")
        elif kind=='play':
            p("M-4 -5.5Q-4 -6.7 -2.82 -6.07L6.05 -.67Q7.09 0 6.05 .67L-2.82 6.07Q-4 6.7 -4 5.5Z",0)
        elif kind=='pause':
            for j in [-2.7,2.7]:box(j-1.4,-5.25,2.8,10.5,1,0)
        elif kind=='restart':
            p("M-5.7 -.28A5.7 5.7 0 1 1 -3.3 4.64 M-5.7 -5.05 V-.06H-.68")
        elif kind=='stop':box(-4,-4,8,8,1.86,0)
        elif kind=='code':
            p('M-3 -3.8L-6.75 0L-3 3.8 M3 -3.8L6.75 0L3 3.8M1 -6L-1 6')
        elif kind=='edit':
            p("M-5.97 5.97L-5.32 2.15L2.79 -5.96 Q3.8 -6.95 4.7 -5.96L5.96 -4.7Q6.95 -3.8 5.96 -2.79L-2.15 5.32Z M1.29 -4.44L4.44 -1.29")
        elif kind=='copy':
            box(-5.98,-2.77,8.77,8.77,1.67)
            p('M-2.8 -5.6H4.5Q5.8 -5.6 5.8 -4V2.76')
        elif kind=='brain':
            p('M-.1 -4Q-2.4 -7.86 -4.15 -4.65Q-6.81 -4.38 -5.9 -1.25Q-8.28 1.41 -5.45 3.3Q-4.28 7.24 -.1 4.89Q3.1 7.2 5 4Q8.17 2.8 5.89 -.69Q6.9 -4.27 4.15 -4.65Q2.4 -7.9 -.1 -4Z M-.1 -4V4.6 M4.2 -4.32L3.08 -2.34 M5.4 3.1L3.74 2.1 M-3.57 -2.47L-5.4 -1 M-3.11 1.82L-5.4 3.18')
        else: raise KeyError(kind)

PTR="M.6 .1C-.12 -.56 -.58 .1 -.55 1.12L-.49 18.41C-.46 19.87 .09 20.25 1.22 19.17L5.3 15.18 L8.42 22.26Q8.76 23.03 9.5 22.72L12.1 21.59Q12.75 21.33 12.38 20.54L9.13 13.6L15.08 13.48Q16.8 13.4 15.8 12.35Z"
HAND="M-1.67 1.21Q-1.67 -.92 0 -.92Q1.84 -.92 1.84 1.24V7.04Q2.13 5.74 3.53 5.74Q5.32 5.74 5.32 7.69V8.55Q5.51 7.12 7 7.12Q8.83 7.12 8.83 9.18V10.03Q9.27 8.87 10.58 8.91Q12.25 8.91 12.25 10.91V14.53Q12.25 16.91 11.16 19.41L10.26 21.59H.23L-.38 20.48L-6.24 13.09Q-7.63 11.25 -6.18 10.44Q-5.4 9.95 -4.55 10.53L-1.67 12.7Z"
IBEAM="M-2.8 -7.8Q0 -7.8 0 -5.95Q0 -7.8 2.8 -7.8 M0 -5.95V5.95 M-2.8 7.8Q0 7.8 0 5.95Q0 7.8 2.8 7.8 M-1.8 0H1.8"
def pointer(c,x,y,kind="hand",size=1.14,down=0,a=1,angle=0):
    if a<=0:return
    with local(c,x,y,size*(1-.1*down),angle):
        path=vector(HAND if kind=='hand' else IBEAM if kind=='ibeam' else PTR)
        with local(c,0,1.0):
            c.drawPath(path,paint('#16110b',.21*a,2.1,1.58))
        if kind=='hand':
            # The white border on a macOS hand is thin and slightly warm.
            c.drawPath(path,paint('#100f0e',a,1.74))
            c.drawPath(path,paint('#fff',a))
            for u,lo in [(1.84,7.04),(5.32,8.44),(8.83,10.03)]:
                line(c,u,lo,u,11.34,INK,.65,a)
        elif kind=='ibeam':
            c.drawPath(path,paint(WHITE,a,2.13))
            c.drawPath(path,paint(INK,a,.97))
        else:
            c.drawPath(path,paint(WHITE,a,1.95))
            c.drawPath(path,paint('#11100e',a))
def selector(c,x,y,v=0,hover=0,press=0):
    # 219 x 32. Search's chevron gives way to Computer's as the choice moves.
    with local(c,x,y):
        rect(c,0,-16,218,32,CONTROL,16)
        rect(c,105,-16,113,32,'#eae9e6',16,hover*.83*(1-v))
        sx=mix(0,90,v)
        w=mix(107,128,v)
        rect(c,sx+.48,-15.58,w-.94,31.16,WHITE,15.6)
        rect(c,sx+.48,-15.58,w-.94,31.16,EDGE,15.6,1,.92)
        col=tint(INK,MUTE,v)
        icon(c,'search',17,0,col,z=.97)
        txt(c,"Search",31,0,14.4,col,490)
        icon(c,'down',87,0,INK,a=1-smooth(v,0,.4))
        with local(c,162-15*v,0,1-.031*press):
            icon(c,'computer',-37.6,0,INK,z=1.02)
            txt(c,"Computer",-24.4,0,14.4,INK,490)
            icon(c,'down',51,0,INK,a=smooth(v,.53,1.))
def toolbar(c,w=WIDTH,v=0,hover=0,press=0,send=1,hot=0,hit=0,working=0):
    icon(c,'plus',28,0,MUTE)
    selector(c,52,0,v,hover,press)
    # The outgoing value clears the baseline before the effort name
    # enters it. A moving control must not overlay two option names.
    with crop(c,w-162,-10.65,60.,21.3):
        if v<1:txt(c,'Best',w-106,-22.3*v,14.2,MUTE,461,'r',smooth(v,.445,.11))
        if v>0:
            icon(c,'high',w-143,22.3*(1.-v),MUTE,smooth(v,.53,.90))
            txt(c,'High',w-106,22.3*(1.-v),14.2,MUTE,461,'r',smooth(v,.53,.90))
    icon(c,'down',w-94,0,MUTE)
    icon(c,'microphone',w-68,0,MUTE)
    with local(c,w-28,0,1+hot*.035-hit*.119):
        disc(c,0,0,16,tint(INK,'#424039',hot),1)
        if send<=0:icon(c,'voice',0,0,WHITE)
        else:
            with local(c,0,-1.2*hit):
                if working<1:icon(c,'up',0,0,WHITE,1-working)
                if working>0:icon(c,'stop',0,0,WHITE,working)
def composer(c,text,w=WIDTH,h=192,attach=True,drawphoto=True,photo=None,active=1,
             caret=1,v=0,hover=0,press=0,send=1,hot=0,hit=0,working=0,placeholder='Ask anything...'):
    # Current web composer. Glow and a one-pixel focus rule while editing.
    rect(c,-.5,2,w+1,h,'#36878a',17,.118*active,b=16)
    rect(c,0,2,w,h,'#52483b',16,.055,b=4)
    rect(c,0,0,w,h,WHITE,R)
    rect(c,0,0,w,h,tint('#e4e3df','#94b5b6',active),R,1,.83)
    if attach and drawphoto:thumbnail(c,*PHOTO,photo)
    ty=114 if attach else 28.7
    if text:
        tw=txt(c,text,20,ty,16.3,INK,433)
    else:
        tw=0.
        txt(c,placeholder,20,ty,16.3,GHOST,429)
    if caret>0:rect(c,20+tw+.7,ty-9.15,.88,18.3,INK,.32,caret)
    with local(c,0,h-28.6):toolbar(c,w,v,hover,press,send,hot,hit,working)
def thumbnail(c,x,y,w,h,photo=None,remove=0):
    if photo is not None:
        place(c,photo,x,y,w,h,8)
    if remove:
        disc(c,x+w-8,y+8,6.3,WHITE,.89*remove)
        icon(c,'close',x+w-8,y+8,INK,remove,.52)
def inline(c,x,y,text='exploratorium',num=1,a=1,hover=0):
    wt=485;size=11.2
    w=width(text,size,wt)
    add=(' +'+str(num)) if num else ''
    w2=width(add,size,wt)
    rect(c,x,y-9,w+w2+28,18,tint('#f1efed','#dfeceb',hover),5,a)
    icon(c,'shield',x+9.75,y,'#387450',a,.74)
    txt(c,text,x+18,y,size,'#59564f',wt,a=a)
    txt(c,add,x+18+w,y,size,GHOST,wt,a=a)
    return w+w2+28
def tabs(c,sel=0,wide=604):
    for i,(name,ic,x,w) in enumerate([('Answer','symbol',0,87),('Sources','globe',90,91),('Images','image',185,81)]):
        a=max(0.,1-abs(i-sel))
        rect(c,x,-16,w,32,TILE,12,a)
        col=tint(MUTE,INK,a)
        if ic=='symbol':mark(c,x+18,0,13,ic,col)
        else:icon(c,ic,x+18,0,col)
        txt(c,name,x+31,0,14.5,col,481)
    for i,ic in enumerate(['more','panel']):icon(c,ic,wide-146+35*i,0,MUTE)
    rect(c,wide-84,-16,84,32,INK,8)
    icon(c,'share',wide-66,0,WHITE,z=.94)
    txt(c,'Share',wide-53,0,14.25,WHITE,480)
def caption(c,s,x,y,w,h=38):
    rect(c,x,y-h/2,w,h,TILE,14)
    txt(c,s,x+13,y,16,INK,433)
def activity(c,x,y,s,phase=1):
    icon(c,'web',x+8,y,MUTE,z=1.05)
    z=txt(c,s,x+24,y,14,MUTE,437)
    with local(c,x+36+z,y,ang=90*phase):
        icon(c,'right',0,0,MUTE)
def actions(c,x,y):
    for i,ic in enumerate(['share','copy','edit','more']):icon(c,ic,x+i*35,y,MUTE,z=.99)
def support_card(c,i,y,n,active=1,w=550,a=1):
    domain,title,line1,line2,token,ind=n
    rect(c,0,y,w,124,TILE,9,a)
    icon(c,'globe',22,y+24,MUTE,a,.76)
    x=txt(c,domain,37,y+24,12.6,MUTE,488,a=a)
    icon(c,'shield',46+x,y+24,'#337644',a,.73)
    txt(c,title,16,y+50,16.3,INK,486,a=a)
    rect(c,16,y+67,1.56,40,'#91afb0',.7,a)
    for j,t in enumerate((line1,line2)):
        ty=y+76.5+j*20.8
        parts=t.split('|')
        x=26
        for k,part in enumerate(parts):
            tw=width(part,14.75,430)
            if k%2:rect(c,x-.4,ty-8.55,(tw+.8)*active,17.2,'#d7e6e5',1.1,a)
            x+=txt(c,part,x,ty,14.75,tint(INK,LINK,active if k%2 else 0),430,a=a)

CLAIM='The film gets thinner at the top.'
SOURCE1=('web.physics.ucsb','84.24 — Soap film interference',
         'As gravity pulls down on the film and fluid drains from it,',
         'it tapers, becoming thicker at the bottom and |thinner at the top.|',0,1)
SOURCE2=('exploratorium','Soap Film on a Can',
         '…gravity pulls the water down, causing |the top of the film|',
         '|to become thinner| and the bottom to become thicker.',0,1)
def sources(c,w=550,offset=0,active=1):
    rect(c,-32,-28,w+64,580,PAPER)
    line(c,-32,-30,-32,1200,HAIR,.83)
    icon(c,'close',-9,0,MUTE);icon(c,'fit',20,0,MUTE,z=.96)
    mark(c,55,0,18)
    txt(c,'2 sources found',74,0,15,INK,493)
    line(c,-32,28,w+32,28,HAIR,.89)
    txt(c,CLAIM,0,69,14.76,LINK,548)
    txt(c,'Sources that support this claim:',0,114,14.68,MUTE,429)
    support_card(c,0,138+offset,SOURCE1,active,w)
    support_card(c,1,278+offset,SOURCE2,active,w)
def check_menu(c,x,y,hover=1,hit=0,a=1):
    w=232
    with local(c,x,y,1-.018*hit):
        rect(c,-w/2,-14,w,32,'#0f1213',8,a*.155,b=5)
        rect(c,-w/2,-16,w,32,'#f1f0ed',8,a)
        rect(c,-w/2,-16,w,32,'#d5d3cf',8,a,.85)
        rect(c,9,-14,105,28,tint('#e1e0dc','#d0ceca',hit),7,a*hover)
        line(c,7,-9,7,9,'#cfceca',.8,a)
        txt(c,'Add to follow-up',-55,0,13.55,INK,462,'c',a)
        txt(c,'Check sources',61,0,13.55,INK,482,'c',a)
def result(c,x=0,y=0,w=600,h=373,photo=None):
    rect(c,x,y,w,h,WHITE,10)
    if photo:place(c,photo,x,y+34,w,h-34,8)
    icon(c,'image',x+16,y+17,MUTE,z=.84)
    txt(c,'Soap bubble',x+30,y+17,13,INK,480)
    for i,k in enumerate(['pin','expand','download']):icon(c,k,x+w-79+31*i,y+17,MUTE,z=.85)
    rect(c,x,y,w,h,HAIR,10,1,.77)
