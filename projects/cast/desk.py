"""The active draft and the source of the two text selections.
These are original fictional contents in a deliberately reduced desktop."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from ray import *


def compose(c,x,y,w,h,r=26,scale=1,details=1,subtitle="",controls=1,base=True,rules=15):
    """An existing unsent draft is the active Mail window. No delivery operation."""
    s=scale
    if base:rect(c,x,y,x+w,y+h,ink(SNOW),r)
    if details<.002:return
    dark=color(SNOW,0x353537,details)
    subdued=color(SNOW,0x878789,details)
    rule=color(SNOW,0xE2E2E4,details)
    c.save()
    c.translate(x,y)
    c.scale(s,s)
    W0=w/s
    clip(c,0,0,W0,h/s,r/s)
    for i,cl in enumerate((0xFF5F57,0xFDBB2D,0x29C940)):
        c.drawCircle(38+23*i,38,7.65,ink(color(SNOW,cl,details)))
    if controls:
        c.save()
        c.translate(138,38)
        c.drawPath(svg("M -11 0 L 10.5 -8.7 Q 12 -9 11.6 -7.3 L 3.5 12 L -.4 3.4 Z M -.4 3.4 L 10.5 -8.3"),ink(dark,controls,1.58))
        c.restore()
    label(c,"New Message",18.1,W0*.5,38,dark,UI_MEDIUM,1,.5)
    if controls:
        label(c,"Aa",18.6,W0-104,38,dark,UI_TEXT,controls,.5)
        c.save()
        c.translate(W0-51,38)
        c.drawPath(svg("M 7.6 -1.2 L 0 7.1 Q -5.2 12.6 -9.6 8.6 Q -13.1 4.8 -8 -.9 L .4 -9.7 Q 4.5 -13.2 7.5 -10.3 Q 10.3 -7.8 7.3 -4.3 L -1.4 4.5 Q -3.4 6.6 -5.1 5.2 Q -6.5 3.6 -4.4 1.4 L 3.6 -6.2"),ink(dark,controls,1.77))
        c.restore()
    if rules&1:line(c,0,76,W0,76,rule,1)
    for i,s0 in enumerate(("To","Cc","Subject")):
        y0=103+i*45
        q=label(c,s0,17.35,29,y0,subdued,UI_TEXT,1)
        if subtitle and i==2:label(c,subtitle,17.35,q.end+14,y0,dark,UI_TEXT)
        if rules&(2<<i):line(c,29,y0+22,W0-29,y0+22,rule,.99)
    c.restore()


def values(second=False):
    return ("Sunday at 3","Lake House") if second else ("Friday at 6","East Hall")


def listing_lines(second=False):
    a,b=values(second)
    return words(a,132,1052,656,TITLE,752,0),words(b,132,1052,833,TITLE,752,0)


def select_value(c,q,progress,hold=1,contact=0,drift=0,hide=False):
    x,y,r,d=q.box
    if c.quickReject(skia.Rect.MakeLTRB(x-53,y-65,r+59,d+60)):return
    w=r-x
    if progress>.001 and hold>.001:
        x0=x-8
        x1=x0+(w+18)*progress
        gap=q.size*.59
        mid=q.baseline-q.size*.345
        rect(c,x0,mid-gap,x1,mid+gap,ink(color(BLACK,0x96383C,hold)),4)
        line(c,x1,mid-gap+1,x1,mid+gap-1,0xFF9292,2.4,hold,True)
    if hide:return
    if contact>.001:
        q.draw(c,0x030304,.28*contact,dy=2.2*contact)
        leaf(c,q.moved(0,-11*contact),WHITE,depth=30*contact,
             yaw=(.015*contact,.12*contact),twist=(.05*contact,.24*contact),rise=.03*contact,
             wave=-.056*contact,phase0=drift,shade=contact,edge=2.2*contact,rake=(drift+.4,.12*contact),face_size=192)
    else:q.draw(c,WHITE)


def program(c,t,second=False,hide=False,memory_track="off"):
    """Expose the date before the venue. Clipboard order is the reverse of this page."""
    k=1 if second else release(t,664,697,3.2)
    if k<=0:return
    if second:
        a0,a1=2112,2145
        b0,b1=2193,2226
    else:
        a0,a1=696,729
        b0,b1=816,850
    x=1051
    v=1-k
    label(c,"Live dates",37.5,x,132+v*40,WHITE,DETAIL,k)
    label(c,"This weekend",28.8,1828,134+v*40,WHITE,DETAIL,k,1)
    line(c,x,181,x+777*k,181,0x4C4C4D,1.7)
    line(c,x,541,x+777*k,541,0x4C4C4D,1.75)
    from stringvoice import tone
    tone(c,1051,358,k,t,second)
    time,place=listing_lines(second)
    for j,(q,f0,f1) in enumerate(((time,a0,a1),(place,b0,b1))):
        move=release(t,f0,f1,2.15)
        on=1-smooth(t,f1+4,f1+19)
        if memory_track=="band" and not second and j==1:on=max(on,.35)
        p=phase(t,f1-2,f1+22)
        beat=math.sin(PI*p)**3
        if k<1:
            reveal(c,q,t,664+7*j,689+6*j,WHITE)
        else:
            select_value(c,q,move,on,beat,p-.4,hide)
            if not hide and memory_track!="off" and not second:
                from bookmark import bookmark
                bookmark(c,t,q,f1,memory_track)


def halfword():
    q=words("Give it half the screen.",130,960,540,TITLE,1610)
    x0=(q.part("half").box[2]+q.part("the").box[0])*.5
    return q.moved(960-x0,0)


def copy_words(i=0,second=False):
    s=(("Copy the time.","Then the place."),("Copy a new time","and a new place."))[int(second)][i]
    return words(s,111,480,552,TITLE,822)
