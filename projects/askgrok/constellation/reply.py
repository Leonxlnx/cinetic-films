"""Compact Slack reply field. Its terminal insertion point is the next shot's origin."""
from .space import *

REPLY_X=300.
REPLY_BASE=565.
REPLY_SIZE=70.
BOX=(236.,426.,1448.,228.)
ARROW=(1561.,540.)
CARET_Y=(502.5,579.5)
UNSELECTED=0x9BA1A7
SEND=0x1DA681
INACTIVE=0x747A81
OUTLINE=0x676D76
LEFTOVER=0xB0B5BC
CHECK=(241.3,707.,64.,64.)
CHANNEL='#launch'
EMPTY='Reply…'
FINAL_CAMERA=A([-330.,2180.,5500.])
REPLY_PLANE=Plane.fixed(FINAL_CAMERA+A([-960.,-540.,F]))

@lru_cache(maxsize=1)
def arrow_path():
    # The compact thread view draws a clipped triangular arrow with a narrow notch.
    p=sk.Path()
    p.moveTo(-11.25,-9.38)
    p.cubicTo(-11.25,-11.7,-9.48,-12.67,-7.59,-11.65)
    p.lineTo(10.47,-2.14)
    p.cubicTo(12.32,-1.15,12.32,1.15,10.47,2.14)
    p.lineTo(-7.59,11.65)
    p.cubicTo(-9.48,12.67,-11.25,11.7,-11.25,9.38)
    p.lineTo(-11.25,3.15)
    p.quadTo(-11.25,2.,-9.47,1.95)
    p.lineTo(1.71,.7)
    p.quadTo(3.1,0.,1.71,-.7)
    p.lineTo(-9.47,-1.95)
    p.quadTo(-11.25,-2.,-11.25,-3.15)
    p.close()
    return p

def text_position(text):
    if not text:return REPLY_X
    run=left(text,REPLY_X,REPLY_BASE,REPLY_SIZE)
    return run.left+run.advance+5.25

def interface(g,text='',caret=1.,button=None,press=0.,copy=True,focus=1.,show_target=True):
    """Paint the live control, leave the rest of the caller's image intact."""
    if button is None:button=1. if text else 0.
    g.area(*BOX,blend(0x454B53,OUTLINE,focus),rad=21.3,stroke=3.62)
    if copy:
        g.label(text or EMPTY,REPLY_X,REPLY_BASE,REPLY_SIZE,'message',BODY if text else UNSELECTED)
    cursor=text_position(text)
    if caret>0.:
        g.rule(cursor,CARET_Y[0],cursor,CARET_Y[1],0xF4F7FA,4.2,caret,square=True)
    with g.group(*ARROW,2.654*(1.-.065*press)):
        g.path(arrow_path(),blend(INACTIVE,SEND,button))
    if show_target:
        g.area(*CHECK,0xA1A7AE,rad=15.25,stroke=5.3)
        info=g.label('Also send to',333.,756.,49.,'message',LEFTOVER)
        g.label(CHANNEL,info.ink[2]+13.,756.,49.,'sender',0xD6DBE0)
    return cursor

def drive(t):
    blink=1.-smooth(t,1050.,1054.)+smooth(t,1061.,1065.)
    return smooth(t,1032.,1043.)*blink

def flat(pg,text='',**kw):
    pg.clear(BACK)
    return interface(pg,text,**kw)
