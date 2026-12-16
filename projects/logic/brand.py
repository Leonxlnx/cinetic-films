"""Piplet's custom lettering, sample shapes and baseline layout."""
from draw import *
PAPER=0xf9f4e9
IVORY=0xfffdf4
INK=0x171727
DARK=0x121322
RED=0xfd4b35
DEEP=0xc4291e
BLUE=0x3650f4
NAVY=0x2023ae
BLUSH=0xffb7ae
LILAC=0xc3b7fd
COOL=0xd5e1fc
@memo(128)
def dome_path(w,h,r=None):
    if r is None:r=min(w*.038,h*.08)
    q=sk.Path()
    a=w*.5
    k=.55228475
    q.moveTo(-a+r,0)
    q.quadTo(-a,0,-a,-r)
    q.cubicTo(-a,-r-(h-r)*k,-k*a,-h,0,-h)
    q.cubicTo(k*a,-h,a,-r-(h-r)*k,a,-r)
    q.quadTo(a,0,a-r,0)
    return q.close()
def dome(c,x,y,w,h,col=RED,a=1.,r=None,angle=0,s=None):
    if a<.002 or w<=0 or h<=0:return
    loc(c,x,y,1.,angle)
    c.drawPath(dome_path(w,h,r),pen(col,a,shader=s));c.restore()
def lens(c,x,y,r,i=B,deg=0):
    loc(c,x,y,r,deg)
    path(c,[(-1,0),(-.58,-.79,.58,-.79,1,0),(.58,.79,-.58,.79,-1,0)],0,i)
    c.restore()
def spark(c,x,y,r,col,n=4,spin=0,tight=.22):
    if r<=0:return
    loc(c,x,y,r,spin)
    q=sk.Path().moveTo(1,0)
    for k in range(n):
        a=k*tau/n;b=(k+1)*tau/n
        q.cubicTo(tight*cos(a),tight*sin(a),tight*cos(b),tight*sin(b),cos(b),sin(b))
    q.close()
    c.drawPath(q,pen(col));c.restore()
def stamp(c,x,y,z=1,col=RED,bg=PAPER,style=0):
    loc(c,x,y,z)
    if style==0:
        dome(c,0,9,92,49,col,r=3.3)
        dome(c,0,11,34,21,bg,r=0)
        disc(c,0,26,12.5,col)
    if style==1:
        dome(c,-14,16,73,55,col,r=5.5)
        dome(c,18,19,78,50,bg,r=0)
        dome(c,22,16,62,38,col,r=5.5)
        disc(c,-4,30,10.5,col)
    if style==2:
        rr(c,-34,-34,29,79,6,col)
        disc(c,2,-4,37,col)
        dome(c,2,-1,42,21,bg,r=2)
        disc(c,2,13,8,bg)
    if style==3:
        dome(c,-10,14,80,54,col,r=3.2)
        dome(c,-10,15,37,29,bg,r=0)
        disc(c,-10,28,12,col)
        disc(c,38,-28,11,col)
    if style==4:
        dome(c,0,0,86,43,col,r=3)
        dome(c,-22,5,42,22,col,r=2,angle=180)
        dome(c,22,5,42,22,col,r=2,angle=180)
        disc(c,0,36,9,col)
    if style==5:
        dome(c,0,5,93,49,col,r=4)
        dome(c,-21,6,9,24,bg,r=2)
        dome(c,21,6,9,37,bg,r=2)
        disc(c,0,27,13.4,col)
    c.restore()
def custom_letter(c,l,i=INK,hold_dot=False,w=8.4):
    # Drawn centerlines. x-height is 50. p and e reuse the same tangent circle.
    if l=='p':
        line(c,4.2,3.8,4.2,67.8,w,i)
        path(c,[(4.4,25),(4.4,12.2,12.7,3.7,24.9,3.7),(37.9,3.7,46.6,12.6,46.6,25),(46.6,37.5,37.9,46.3,24.9,46.3),(12.7,46.3,4.4,38.2,4.4,25)],w,i)
    if l=='i':
        line(c,5.5,4,5.5,46,w,i)
        if not hold_dot:disc(c,5.5,-11.8,5.65*(w/8.4),i)
    if l=='l':
        line(c,4.5,-13.1,4.5,46,w,i)
    if l=='e':
        path(c,[(42,40),(38.7,44.1,32.8,46.5,26.2,46.5),(13.1,46.5,4.4,37.8,4.4,25),(4.4,12.7,12.6,3.6,25.4,3.6),(37.9,3.6,45.6,13.4,45.6,24),(5.5,24)],w-0.4,i)
    if l=='t':
        path(c,[(12,-8.2),(12,34.2),(12,43.2,16.9,46,23.1,46),(26.2,46,28.5,45.6,30,44.8)],w,i)
        line(c,2.2,4.4,29.,4.4,w-.9,i)
GLYPHS=[('p',0),('i',59.4),('p',80),('l',140),('e',158),('t',213)]
def word(c,x,y,z=1.,i=INK,dot=True,weight=8.4):
    loc(c,x,y,z)
    for l,a in GLYPHS:
        loc(c,a,0)
        custom_letter(c,l,i,not dot,weight)
        c.restore()
    c.restore()
def signature(c,x=960,y=540,z=1.,style=0,bg=PAPER,ic=RED,tc=INK):
    loc(c,x+1.32*z,y+2.025*z,z)
    stamp(c,-137,0,1.04,ic,bg,style)
    word(c,-65,-29.3,1.,tc)
    c.restore()
@memo(1200)
def dimensions(s,weight=490,track=-.035,num=False):
    q,m,w=shape(s,weight,track,num)
    b=q.computeTightBounds()
    return b.left()/m,b.top()/m,b.right()/m,b.bottom()/m
def widths(s,z=68,weight=490,track=-.035,num=False):
    a,b,p,q=dimensions(s,weight,track,num)
    return (p-a)*z,(q-b)*z
def copy(c,s,x=960,y=540,z=68,i=INK,weight=490,a=1.,track=-.035,align=.5,base=None,num=False):
    if not s or a<=0:return
    q,m,w=shape(s,weight,track,num)
    left,top,right,bottom=dimensions(s,weight,track,num)
    loc(c,x-z*(left+(right-left)*align),y-z*(top+bottom)/2 if base is None else base,z/m)
    c.drawPath(q,pen(i,a));c.restore()
def chips(c,s,x,y,z=26,i=INK,w=490,a=1.,align=.5,num=False):
    copy(c,s,x,y,z,i,w,a,-.017,align=align,num=num)
def board(c):
    c.clear(ink(PAPER))
    # Three optical weights against opposing grounds.
    rr(c,960,0,960,1080,0,INK)
    for j in range(6):
        x=480+(j%2)*960
        y=168+(j//2)*270
        bg,txt,icon=(PAPER,INK,RED) if j%2==0 else (INK,IVORY,BLUSH)
        signature(c,x,y,1.42,j,bg,icon,txt)
    for x,col in [(480,INK),(1440,IVORY)]:
        copy(c,'From a bike bell to a beat.',x,904,66,col)
        chips(c,'Bike bell',x-214,995,36,col)
        tone(c,'F4',x-84,995,36,col)
        tone(c,'Bb4',x+2,995,36,col)
        tone(c,'D5',x+91,995,36,col)
        chips(c,'95 bpm',x+210,995,36,col)
def pitch_width(txt,sz,wgt=490):
    if 'b' not in txt:return widths(txt,sz,wgt,-.026)[0]
    name,num=txt.split('b')
    return widths(name,sz,wgt,-.026)[0]+.40*sz+(widths(num,sz,wgt,-.026)[0] if num else 0)
def tone(c,txt,x,y,sz=44,col=INK,wgt=490,a=1.,align=.5):
    if 'b' not in txt:return copy(c,txt,x,y,sz,col,wgt,a,-.026,align)
    name,num=txt.split('b')
    start=x-pitch_width(txt,sz,wgt)*align
    copy(c,name,start,y,sz,col,wgt,a,-.026,0)
    start+=widths(name,sz,wgt,-.026)[0]+.04*sz
    loc(c,start,y+sz*.34,sz/100.)
    line(c,4,-78,4,-5,6.2,col,a)
    path(c,[(5,-34),(11,-43,26,-43,27,-32),(28,-20,16,-11,5,-4)],6.4,col,a)
    c.restore()
    if num:copy(c,num,start+.36*sz,y,sz,col,wgt,a,-.026,0)
if __name__=='__main__':show(board,'marks.png')

