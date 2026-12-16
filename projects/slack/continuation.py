"""The chosen word acquires the dimensions of a note in the thread.

The first crease lifts the two clauses apart, printed face to printed face.
The three narrow paper edges appear under 'notes' before becoming the new
sheet. Their different contact times give the turn a linked rhythm.
"""
from studio import *
from voice import say,AZURE,ORANGE
from opening import PULP,VIOLET
from proofword import phase,stamp,LOCK,TONE
from callend import STAYS,LATE
from duet import FELT
from transfer import push
from inkturn import project
from threadview import thread,thread_view
from notespage import frame as document

ACTION=say('Slack AI posts the notes',141.,word=.078)
MOVE=ACTION.parts('Slack AI','posts','the','notes')
REPORT=optical_pairs(say('and next steps in the thread.',127.,word=.043),(('xt',.044),))
REST=REPORT.parts('and','next steps','in the','thread.')
ICE=0x9DE1FF
WRAP1=0x5C92EF
WRAP2=0x56CEF9
COVER=0xFFF9F2
MIXED=0x161C5B
SEA=0x1D7CC0

def action_width(t):
    a,b,d,e=MOVE
    # Let the verb enter while the crease is still running. This buys the
    # whole sentence another eighth of a second before it becomes paper.
    advance=(a.w+(b.r-a.r)*swing(t,1631.,1645.,.419,1.8,2.4)+
                (d.r-b.r)*swing(t,1634.,1648.,.43,1.96,2.7)+
                (e.r-d.r)*swing(t,1635.,1651.,.47,1.82,2.61))
    span=mix(LATE[1].w*LOCK,ACTION.w,swing(t,1630.,1653.,.41,1.82,2.47))
    return -a.l-advance*.5,span/advance

def action_pose(t):
    x,z=action_width(t)
    off=swing(t,1727.,1764.,.447,2.27,2.36)
    y=CY-36.*ease(t,1690.,1715.)-104.*off
    return CX+x*z,y-ACTION.cy*z,z

def action(c,t):
    if t<1621.:return
    x,y,z=action_pose(t)
    with save(c,x,y,z):
        for j,g in enumerate(MOVE):
            if j==0:
                g.draw(c,0.,0.,PULP,'origin','baseline')
                continue
            start=(0.,1635.,1638.5,1642.)[j]
            q=out(t,start,start+11.8,2.32)
            if q<=.001:continue
            if j==3:
                color=blend(PULP,ICE,ease(t,1664.,1694.))
            else:color=PULP
            if q>.998:
                g.draw(c,0.,0.,color,'origin','baseline')
            else:
                with save(c):
                    crop(c,g.l-2.,g.t-3.,g.w+4.,g.h+6.)
                    with save(c,g.cx,g.cy,.943+.057*q,0,zy=.96+.04*q):
                        g.draw(c,0.,-(g.h+7.)*(1.-q),color)

def first_edge(t):
    p=swing(t,1615.,1645.,.465,2.,2.05)
    y=mix(H+292.,-333.,p)
    r=sin(pi*p)
    q=1.-ease(t,1627.,1641.)
    def ridge(x):
        d=(x-CX)/CX
        a=106.*d+74.*sin(4.01*d-3.57*p)+13.*sin(8.*d-2.*p)
        return y+r*a
    return [(x,ridge(x)) for x in range(-48,W+65,14)],p

def switch(c,t):
    if t<1615.:return stamp(c,t)
    if t>=1645.:
        box(c,0,0,W,H,FELT)
        action(c,t)
        return
    row,p=first_edge(t)
    f=sin(pi*p)
    box(c,0,0,W,H,PULP)
    # A thin surface between two clauses with a folded return on the front.
    old=path([(-82.,-24.),(W+72.,-24.)]+row[::-1],True)
    with save(c):
        c.clipPath(old,doAntiAlias=True)
        with save(c,CX,CY-53.*p,1.-.031*p,origin=(CX,CY)):
            phase(c,1614.)
    edges=[]
    for k,color in enumerate((0x8DE0FE,0x066ACF,FELT)):
        delta=(.4,28.,68.)[k]*f
        points=[(x,y+delta*(1.+.39*sin(.004*x-t*.14+k*.15))) for x,y in row]
        shape=path(points+[(W+80,H+386),(-82.,H+386)],True)
        mark(c,shape,color)
        edges.append(points)
    with save(c):
        c.clipPath(shape,doAntiAlias=True)
        action(c,t)
    if f>.063:
        mark(c,edges[0],0xEFFDFB,2.*f)
        mark(c,edges[1],0x9BE8FD,1.3*f)

def step_pos(t):
    v=swing(t,1774.,1807.,.443,2.31,2.61)
    q=swing(t,1784.,1809.,.408,1.78,2.77)
    z=mix(1.17,1.,v)
    a,b,d,e=REST
    w=b.r-a.l+(d.r-b.r)*v+(e.r-d.r)*q
    rise=swing(t,1833.,1873.,.43,2.32,2.81)
    y=mix(CY,98.,rise)
    x=CX-z*(w*.5+a.l)
    return x,y-z*REPORT.cy,z

def steps(c,t):
    if t<1760. or t>=1918.:return
    if t>=1898.:
        # The complete sentence files beneath the thread's top edge in one
        # motion, giving way to the pointer while it approaches the canvas.
        q=thread_view(t)
        k=swing(t,1898.,1915.,.42,1.52,2.52)
        p=swing(t,1904.,1918.,.45,1.9,2.1)
        with save(c):
            crop(c,0.,0.,W,max(0.,q.y-24.*q.z+1.),0.,False)
            printline(c,REPORT,CX,98.+134.*p+7.*k,VIOLET,z=1.-.336*k)
        return
    x,y,z=step_pos(t)
    with save(c,x,y,z):
        for j,g in enumerate(REST):
            p=1. if j<2 else out(t,1777.+(j-2)*9.25,1793.+(j-2)*11.5,2.31)
            if p<=.001:continue
            col=VIOLET
            if j==1:
                col=blend(TONE,VIOLET,ease(t,1813.,1833.))
            if j==3:
                col=blend(VIOLET,TONE,ease(t,1816.,1841.))
                col=blend(col,VIOLET,ease(t,1874.,1897.))
            project(c,g,0.,0.,p,col,TONE,52.3,.045)

def edge_pos(t,k,mode=0):
    a,b,d,e=MOVE
    x,y,z=action_pose(t)
    l=x+e.l*z;r=x+e.r*z
    head=(1705.,1712.,1721.)[k]
    arrival=(1768.,1774.,1785.)[k]
    enter=swing(t,head,head+19.,.37,1.92,2.36)
    grow=swing(t,head+9.,head+39.,.42,2.02,2.36)
    fly=swing(t,1734.+4.7*k,arrival,.524,2.13,2.77)
    left=mix(l,-144.,grow)
    right=mix(mix(l,r,enter),W+144.,grow)
    top=y+e.b*z+28.+k*24.
    # Ink lines become parallel paper edges a fraction of a beat apart.
    drop=mix(top,841.+101.*k,grow)
    base=mix(drop,-423.-65.*(2-k),fly)
    broad=sin(pi*fly)
    roll=sin(pi*grow)
    power=77.*broad+59.*roll+.36
    height=(8.7+4.*k)*enter
    height+=grow*(190.+20.*k)+208.*fly
    def fn(fr):
        d=(fr-CX)/CX
        if mode==1:
            bias=sin(2.92*d-1.11*fly)+.51*d
        else:
            bias=(1.74*d-.42)*broad-.66*cos(3.41*d+3.46*grow+fly)+.12*sin(5.3*d+2.71*k)
        curve=power*bias
        return base+curve
    return left,right,fn,height,grow,fly

def sheaf(c,t,mode=0):
    if t<=1705.:return
    if t>=1785.:
        box(c,0,0,W,H,PULP)
        steps(c,t)
        return
    for k in range(3):
        lo,hi,fn,h,grow,fly=edge_pos(t,k,mode)
        if hi<=lo or h<.002:continue
        n=ceil((hi-lo)/13.)
        edge=[(x,fn(x)) for x in [mix(lo,hi,j/n) for j in range(n+1)]]
        down=[(x,y+h) for x,y in edge[::-1]]
        scale=ease(grow,0.,.75)
        # Once the horizon is crossed the sheet continues off the frame.
        if grow>.82:down=[(x,max(H+64.,y)) for x,y in down]
        p=path(edge+down,True)
        col=(WRAP1,WRAP2,PULP)[k]
        top=blend(0xDBF6FF if k<2 else WHITE,col,.3)
        trail=(0x1261BC,0x18A1DE,0xFFF0CB)[k]
        grad=linear((lo,0.),(hi,0.),[col,blend(col,top,.61),col,trail],[0.,.37,.68,1.])
        mark(c,p,grad if grow<.99 or k!=2 else col)
        if grow<.38:
            rr=min((hi-lo)*.5,h*.5)
            if rr>0:
                for x,y in (edge[0],edge[-1]):disc(c,x,y+rr,rr,col)
        else:
            mark(c,edge,WHITE,1.7,.76*(1.-fly))
        if k==2 and t>=1760.:
            with save(c):
                c.clipPath(p,doAntiAlias=True)
                steps(c,t)

def continuation(c,t,mode=0):
    if t<1615.:return stamp(c,t)
    if t<1785.:
        switch(c,t)
        sheaf(c,t,mode)
    elif t<1955.:
        box(c,0,0,W,H,PULP)
        steps(c,t)
        if t>=1844.:thread(c,t)
    else:document(c,t)
def test():
    moments=(1598.,1626.,1629.,1638.,1651.,1663.,1710.,1726.,1739.,1750.,1766.,1774.,1796.,1845.,1889.)
    s,c=page(W*3,5*H,.236,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            continuation(c,t)
    export(s,D/'cache'/'follow-A.png')
if __name__=='__main__':test()
