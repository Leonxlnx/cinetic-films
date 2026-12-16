"""Two contact studies on the three registration points of the invitation.
The case uses exactly the same glyph outlines as the finished line.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from counter import contact,site,turn,path_at,develop,bend,parts,when,arc_insert,destination,out_text,marker
from ink import *
from message import REDINK,INSERT
from spool import open_run
from counter import pressure_plate


def die_press(c,q,at_time,x,start,end):
    """Expose the underside of the stock from a real registered point.
    The footprint of pressure advances ahead of the visible ink on each side.
    """
    t=at_time
    if t<start or t>end:return
    rise=release(t,start,start+6.85,2.1)
    advance=spine(t,start,end-6,.41,1.8,3.8)
    power=rise*(1-smooth(t,start+7.61,end-.55))
    if power<=.003:return
    x0,t0,x1,t1=q.box
    w=max(x-x0,x1-x)
    under=42+w*advance
    skew=.19*q.h*math.sin(PI*advance)
    cy=q.center[1]
    c.save()
    c.clipPath(path([(x-under-skew,cy-210),(x+under-skew,cy-210),
                     (x+under+skew,cy+210),(x-under+skew,cy+210)]),skia.ClipOp.kIntersect,True)
    h=power**1.18
    q.draw(c,0x684C3D,.132*power,dx=-1.52*h,dy=-3.7*h,blur=.68)
    q.draw(c,0xFFFFFF,.92*power,dx=2.83*h,dy=2.97*h)
    # Pin a slightly cool face between the two warm edges.
    top=color(0xFAFAFA,0xE2DDDB,h)
    bottom=color(0xFAFAFA,0xEFEEED,h)
    q.draw(c,paint=linear((0,t0),(0,t1),[(0,top),(.53,bottom),(.94,top),(1,bottom)]))
    c.restore()


def cast(c,src,dst,i,p):
    if p<.03 or p>.98:return
    face,offset,h=path_at(src,dst,i,p)
    c.save()
    c.translate(5.62*h,9.43*h)
    c.drawPath(face,ink(0x341810,.16*h,0,4.27*h))
    c.restore()


def movements(t,second,option):
    k=(t-when(second))*21/(31 if second else 21)
    for i,(src,dst,left,right) in enumerate(contact(second)):
        first=(.0,1.04,1.7)[i]
        last=(14.1,14.8,15.2)[i]
        p=spine(k,first,last,.52,2.1,2.81)
        lift=math.sin(PI*p)
        if option in ("leaflet","spool"):
            r=spine(k,3.98+.66*i,(20.16,20.64,21.)[i],.402,2.14,2.84)
        elif option=="rush":
            r=spine(k,4.61+.72*i,(19.84,20.61,21.)[i],.44,2.18,2.95)
        else:
            r=spine(k,4.76+.5*i,(20.2,20.7,21.)[i],.36,2.25,2.95)
        x=dst.center[0]
        goal=max(abs(left.box[0]-x),abs(right.box[2]-x))
        amount=lift*(.07 if i==0 else .87)
        yield i,src,dst,left,right,p,r,color(INK,REDINK,amount),(goal+26)*r,k


def press_response(c,t,second,option):
    epoch=when(second)
    end=2388 if second else 1943
    if t<epoch+1:return arc_insert(c,t,second)
    if t>=end:return destination(c,t,second)
    positions=tuple(movements(t,second,option))
    first,venue,*_=parts(second)
    _,b=out_text(second)
    if option=="spool":pressure_plate(c,t,second,end,"soft")
    elif option=="imprint":
        for unit,q in zip(positions,(first,venue,b)):
            i,src,dst,left,right,p,r,tone,distance,k=unit
            die_press(c,q,k,dst.center[0],.92+i*.63,18.3+i*.72)
    for i,src,dst,left,right,p,r,tone,distance,k in positions:
        cast(c,src,dst,i,p)
        shift=turn(c,src,dst,i,p)
        if r<.0001:continue
        for sign,row in ((-1,left),(1,right)):
            fn={"imprint":develop,"rush":bend,"spool":open_run,"leaflet":open_run}[option]
            fn(c,row,dst.center[0],shift,sign,distance,tone,r)
    marker(c,b,smooth(t,end-5,end))
