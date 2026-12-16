"""Keep the timings literally in place while the first word changes.
Only the prefix before 'ay' differs. The shared ending is never cross-faded.
"""
from voice import *
from signature import stroke

def locked(c,x,y,progress,col=INK):
    # A two-state link icon taken from the emblem itself.
    with local(c,x,y,.31):
        a,b=emblem()
        with local(c,-50,-50):
            mod(c,a,9*(1-progress),-16*(1-progress),angle=9*(1-progress),col=col)
            mod(c,b,-9*(1-progress),16*(1-progress),angle=9*(1-progress),col=col)

def pin(c,x,y,progress,visibility=1):
    if visibility<=.001:return
    p=shape('Keep timing',40,485,-.024)
    paint(c,tx(p.full,x-315-p.b.left(),y+12),SNOW,visibility)
    rect(c,x-77,y-25,x+13,y+25,blend(EDGE,LILAC,progress),25,visibility)
    v=lerp(x-52,x-12,progress)
    dot(c,v,y,19,blend(SNOW,INK,progress),visibility)
    with local(c,v,y,.79):
        line(c,curve((-9,-1),(-3,6),(10,-7)),LILAC,4,progress*visibility)

def witness(c,t):
    y=910
    press=u(t,1595,1617)
    advance=u(t,1526,1542)
    CY=754
    first=bar('Play','again',175)
    second=bar('Say','again',175)
    p0=first.pieces[0]
    p1=second.pieces[0]
    b=first.line
    d=second.line
    shift=u(t,1631,1649)
    oldx,oldy=b.origin(960,CY)
    newx,newy=d.origin(960,CY)
    # Derive the new origin from their *shared* 'ay' position.
    after=b.slice(2)
    aft=d.slice(1)
    left=after.computeTightBounds().left()
    right=aft.computeTightBounds().left()
    end=newx+right-left
    dx=lerp(oldx,end,shift)
    dy=lerp(oldy,newy,shift)
    cut=b.slice(0,2);cut2=d.slice(0,1)
    l,t0,r,z=box(cut)
    lx=dx+l-8
    rx=dx+r+7
    a=plateau(t,1549,1565,1629,1644)
    if a>.002:
        w=(rx-lx)*u(t,1549,1565)
        rect(c,lx,CY-97,lx+w,CY+92,'6343a2',7,a)
    if t<1645:
        with local(c,dx,dy):
            silk_gate(c,cut,1-u(t,1628,1641),SNOW,YOLK,1,69,False)
    with local(c,dx,dy):paint(c,after,SNOW)
    if t>1632:
        with local(c,dx+left-right,dy):
            silk_gate(c,cut2,u(t,1638,1652),blend(YOLK,SNOW,u(t,1653,1676)),YOLK,1,63,True)
    ibeam=plateau(t,1540,1549,1629,1634)
    if ibeam>.001:
        v=lerp(lx,rx,u(t,1549,1565))
        segment(c,v,CY-97,v,CY+92,LILAC,3.8,ibeam)
    start=first.pieces
    finish=second.pieces
    # Duration markers visually remain attached to each of the four
    # stress slots. The common beat anchors don't move when edited.
    for j in range(4):
        old=start[j]
        ix0=old.x+oldx+2
        ix1=old.end+oldx-2
        col=(YOLK,LILAC,YOLK,LILAC)[j]
        link=u(t,1594+j*4,1607+j*4)
        weight=beat(t,1611+j*4,6,13)
        width=(ix1-ix0)*advance
        z=y+2*weight
        if width>.1:
            segment(c,ix0,z,ix0+width,z,blend(EDGE,col,link),6+4*weight)
            dot(c,ix0,z,6+3*weight,blend(EDGE,col,link))
        if j==3:
            atx=ix0+width
            segment(c,atx,y-8,atx,y+8,blend(EDGE,col,link),5,advance)

def command(c,t):
    old=phrase('Change the line.',132,468,-.035)
    new=phrase('Keep the timing.',132,468,-.035)
    # Hold the common 'the' at full sharpness while the two surrounding
    # words turn over in opposite directions, behind exact type windows.
    oldpos=old.am[1].cx-old.cx
    newpos=new.am[1].cx-new.cx
    trigger=1591
    exchange=u(t,1594,1622)
    y=318
    if t<=1580:
        launch(c,old,t,[1518,1525,1532],960,y,INK,kind=(0,1,2))
        return
    split=960+lerp(oldpos,newpos,exchange)
    cy=y-lerp(old.cy,new.cy,exchange)
    disappearing=u(t,1685,1710)
    with local(c,split,cy-308*disappearing):
        for i,k in [(0,1599),(2,1606)]:
            sign=-1 if i==0 else 1
            q=u(t,k-7,k+14)
            if q<1:
                with local(c,-old.am[1].cx,0):
                    with crop(c,-60,-111,2080,49):
                        mod(c,old.am[i].path,0,sign*164*q,col=INK)
            if q>0:
                with local(c,-new.am[1].cx,0):
                    with crop(c,-60,-111,2080,49):
                        mod(c,new.am[i].path,0,-sign*164*(1-q),col=blend(PURPLE,INK,u(t,1621,1644)))
        paint(c,tx(old.am[1].path,-old.am[1].cx,0),INK)

def writing(c,t):
    wash(c,LIGHTBG)
    top=lerp(-8,488,u(t,1493,1517))
    fall=lerp(0,-510,u(t,1685,1716))
    with local(c,0,fall):header(c,2,tracker=lerp(1,2,u(t,1501,1531)))
    command(c,t)
    with local(c,0,fall):
        rect(c,-30,top,1990,1900,INK)
        intro=u(t,1500,1521)
        finish=1-u(t,1686,1704)
        a=intro*finish
        with local(c,0,136*(1-a)):
            if a>.001:
                say(c,'Line 1',148,575,36,SNOW,509,-.02,a,'left')
                segment(c,298,559,298,591,EDGE,1.8,a)
                say(c,'4 syllables',341,575,36,MIST,455,-.016,a,'left')
                pin(c,1765,575,u(t,1595,1617),a)
    if t<1526:
        # Keep the original reading order while the dark preview
        # finds its editing position.
        q=u(t,1493,1526)
        with local(c,960,lerp(540,754,q),lerp(1,175/201,q)):
            c.translate(-960,-540)
            live(c,t,48,extent=368)
    else:
        with local(c,0,-206*u(t,1685,1716)):
            witness(c,t)

def after_hold(c,t):
    if t<1493:solo(c,t)
    else:writing(c,t)
if __name__=='__main__':still(lambda c:after_hold(c,int(sys.argv[1])),f'write-{sys.argv[1]}.png')
