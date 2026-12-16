"""The active AI notes indicator hands the cover deadline to the live call."""
from studio import *
from voice import say,ORANGE,AZURE,MULBERRY,inkspur
from opening import PULP,VIOLET
from room import window,STATUS_LEFT,STATUS_TOP,STATUS_HEIGHT
from room import paint as huddle
from inkturn import project as fresh
from duet import duet,plate_position,edition,press,FELT,CW,CH

CUT=600
BRIGHT=0xFFFAF1
A=0xFF915F
B=0x89CDFE
DEADLINE=say('The cover goes to print at noon.',118.,word=.046)
FIRST=DEADLINE.pick('The cover')
T=DEADLINE.pick('T')
FOOT=[T.path.getPoint(j) for j in range(T.path.countPoints())]
TL,TR=sorted(set(x for x,y in FOOT if abs(y-T.b)<.005))
TCENTER=(TL+TR)*.5
TWIDTH=TR-TL
BADGE=window(CUT).p(STATUS_LEFT+16.6,STATUS_TOP+STATUS_HEIGHT*.5)
START=(CX-BADGE[0])/(FIRST.cx-TCENTER)
Q=say('Which one?',156)
QUESTION=Q.parts('Which','one?')

def indicator(c,t):
    # The first T is at exactly the x of the active indicator.
    x,y=BADGE
    amount=ease(t,CUT+1.,606.)
    grow=out(t,CUT,606.,2.34)
    initial=6.12*.456*window(CUT).z
    rr=mix(initial,.5*START*TWIDTH,grow)
    ht=mix(initial,.5*T.h*START,grow)
    if t<605.5:
        box(c,x-rr,y-ht,rr*2,ht*2,stops(amount,[0xF3114C,0xF84552,0xFFE2AF,BRIGHT]),rr*(1-amount))
        return
    with save(c,x,y,START):
        v=ease(t,605.5,610.)
        lo=mix(TL-.05,T.l-1.,v)
        hi=mix(TR+.05,T.r+1.,v)
        crop(c,lo-TCENTER,-T.h*.5-1,hi-lo,T.h+2)
        T.draw(c,-TCENTER,-T.cy,BRIGHT,'origin','baseline')

def width(t):
    m0=FIRST.r-FIRST.l
    end=DEADLINE.w
    a=DEADLINE.pick('print').r-FIRST.r
    b=end-a-m0
    p=swing(t,617.6,639.,.42,2.,2.34)
    q=swing(t,629.3,650.2,.43,1.94,2.4)
    w=m0+a*p+b*q
    actual=mix(m0*START,end,p*.563+q*.437)
    z=actual/w
    l=-w*.5-FIRST.l
    y=mix(BADGE[1],162.,swing(t,620.3,648.,.423,1.97,2.59))
    return z,l,y,p,q

def incoming(c,t):
    if t<611:indicator(c,t)
    if t<606.5:return
    z,x,y,a,b=width(t)
    base=mix(-T.cy,-DEADLINE.cy,ease(t,620.,639.))
    with save(c,CX,y,z):
        if t>=611:
            T.draw(c,x,base,BRIGHT,'origin','baseline')
        for part,s,e in [('he',606.8,610.),('cover',610.,617.)]:
            f=out(t,s,e,1.43)
            fresh(c,DEADLINE.pick(part),x,base,f,BRIGHT,A)
        # Each addition takes up a measured space in the moving caption.
        lengths=(('goes to print',a,A),('at noon.',b,B))
        for idx,(word,v,stain) in enumerate(lengths):
            if v<=.001:continue
            g=DEADLINE.pick(word)
            edge=-2*x-FIRST.l
            progress=sat((edge-g.l)/g.w)
            tint=BRIGHT if idx==0 else blend(BRIGHT,0xFFDB8D,ease(t,658.,677.))
            fresh(c,g,x,base,progress,tint,stain)

def deadline(c,t):
    if t<774.:
        incoming(c,t)
        return
    if t>=796.:return
    pieces=DEADLINE.parts('The cover','goes to print','at noon.')
    for j,item in enumerate(pieces):
        s=774.+3.*j
        z=ease(t,s,s+12.6)
        face=0xFFDB8D if j==2 else BRIGHT
        if z>=1:continue
        pos=CX-DEADLINE.cx+item.cx
        with save(c):
            top=162.-DEADLINE.h*.5-2.
            crop(c,pos-item.w*.5-2.,top,item.w+4.,DEADLINE.h+4.,0,False)
            printline(c,item,pos,162.-DEADLINE.cy-z*137.,face,base='baseline',blur=z*1.7)
def question_old(c,t):
    if t<=789.:return
    a,b=QUESTION
    keep=1-ease(t,873.,889.)
    if keep<=.001:return
    v=swing(t,791.,808.,.46,2.,3.)
    # The question is wider than either cover and lives between them.
    for i,run in enumerate(QUESTION):
        first=790.+i*8.15
        f=out(t,first,first+13.8,2.15)
        if f<=0:continue
        side=1 if not i else -1
        color=blend(A if not i else B,BRIGHT,ease(t,first+1.,first+17.))
        x=CX+run.cx-Q.cx
        f=min(keep,f)
        yy=CY-Q.cy+run.cy
        with save(c,x,yy,f**.485,0,zy=.91+.09*f):
            offset=side*(1-f)*run.w*.78
            crop(c,run.w*-.5-2.,run.h*-.5-2.,run.w+4.,run.h+4.,0,False)
            run.draw(c,-offset,0.,color)
def question(c,t,position=None,style=1):
    if t<786. or t>894.:return
    if not style:return question_old(c,t)
    if position is None:
        from duet import plate_position as position
    for i,run in enumerate(QUESTION):
        x,y,z=position(t,i)
        sign=1. if i==0 else -1.
        edge=x+sign*300.*z
        enter=swing(t,786.+5.64*i,803.+6.75*i,.397,1.98,2.52)
        leave=swing(t,874.+1.72*i,891.+1.1*i,.534,2.67,1.95)
        live=enter*(1.-leave)
        if live<.003:continue
        color=A if i==0 else B
        anchor=CX+run.cx-Q.cx
        x=mix(edge-sign*(.5*run.w+9.),anchor,live)
        baseline=CY-Q.cy
        with save(c):
            left=0. if i else edge
            width=edge if i else W-edge
            crop(c,left,0.,width,H,0.,False)
            # Each half comes out from under the corresponding cover.
            # The ink briefly holds the color of that cover at the edge.
            if live<.999:
                coverage=ease(live,1.,.52)
                cold=blend(BRIGHT,color,.66*coverage)
                warm=blend(BRIGHT,color,.22*coverage)
                shade=linear((edge-x+run.cx,0.),(edge-x+run.cx+sign*137.,0.),
                             [blend(cold,FELT,.42*coverage),cold,warm,BRIGHT],[0.,.12,.51,1.])
                with save(c,x-run.cx,baseline):
                    mark(c,run.path,shade)
            else:run.draw(c,x,baseline,BRIGHT,'center','baseline')

def choices(c,t,take=None):
    if t<CUT:
        huddle(c,t)
        return
    box(c,0,0,W,H,FELT)
    deadline(c,t)
    if t>629.:
        duet(c,t,take)
    if t>786.:question(c,t)
def test():
    moments=(591.,601.,610.,617.,626.,633.,646.,687.,711.,724.,742.,768.,789.,802.,829.)
    s,c=page(W*3,5*H,.244,FELT)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            choices(c,t)
    export(s,D/'cache'/'choices-A.png')
if __name__=='__main__':test()
