"""Reverse the graph and type an answer using its exact two counters."""
from squares import *
import chat
SUM=19.908
RUN='9 + 16'
EM=63.
SP=.017
SCALE=9.16
INPUT=591.
SOURCE=INPUT+.5*width(RUN,EM,'Text',-SP)
ANCHOR=(SOURCE,472.)
def target(token,before=''):
    p=in_context(RUN,2) if token=='+' else textshape(token,'Text',-SP)
    k=SCALE*EM/2048.
    x=INPUT+(width(before,EM,'Text',-SP)-SP*EM if before else 0.)
    return transform(p,960.+SCALE*(x-SOURCE),540.+.367*EM*SCALE,k)
@lru_cache(None)
def pairs():
    ret=[]
    for j,(n,pre) in enumerate([('9',''),('16','9 + ')]):
        a,b=TOP
        src=transform(number_ink(j),a+j*3*PITCH_U,b+j*3*PITCH_U)
        dst=target(n,pre)
        if not src.isInterpolatable(dst):raise ValueError(n)
        ret.append((src,dst))
    return ret
def curtain(c,t):
    # Opposite ranks separate at the exact pitch of the surface rulings.
    # Each travelling glint remains locked to its numbered strip.
    u=PITCH_U
    phase=(t-24.)*1.263
    for j,entry in enumerate(layout()):
        home,short,long=vertices(entry,u)
        mid=((short[0]+long[0])*.5,(short[1]+long[1])*.5)
        band=.53+.59*sin(phase+.82*j)
        sign=1. if j in (0,2) else -1.
        front=gradient([home,mid],GRAPHITE[j])
        still=[]
        for i in range(24):
            rank=i if j in (1,2) else (47-i)
            at=RELEASE+.177*rank/47.+(.021 if sign<0. else .0)
            d=ease(t,at,at+.447,1.641)
            if d<=.00004:
                still.append(i)
                continue
            if d>=1.:continue
            r=max(.0,i/24.-.00273)
            s=(i+1)/24.
            p=(mix(home[0],short[0],r),mix(home[1],short[1],r))
            q=(mix(home[0],long[0],r),mix(home[1],long[1],r))
            a=(mix(home[0],short[0],s),mix(home[1],short[1],s))
            b=(mix(home[0],long[0],s),mix(home[1],long[1],s))
            xf(c,0.,918.*sign*d)
            rib=polygon([p,a,b,q])
            c.drawPath(rib,front)
            glow=exp(-((s-band)*8.)**2)
            line0(c,a,b,(.019+.026*glow)*u,WHITE,.026+.16*glow+.227*glow*sin(pi*d))
            line0(c,a,b,(.006+.008*glow)*u,BLACK,.5)
            if i==23:
                line0(c,a,b,DEPTH*.5*u,PITCH,.997)
                line0(c,a,b,LIP*.5*u,WHITE,.914)
            c.restore()
        if still:
            r,s=min(still)/24.,(max(still)+1)/24.
            p=(mix(home[0],short[0],r),mix(home[1],short[1],r))
            q=(mix(home[0],long[0],r),mix(home[1],long[1],r))
            a=(mix(home[0],short[0],s),mix(home[1],short[1],s))
            b=(mix(home[0],long[0],s),mix(home[1],long[1],s))
            c.save()
            if len(still)!=24:c.clipPath(polygon([p,a,b,q]),doAntiAlias=True)
            slat(c,entry,u,j,phase,.0)
            c.restore()
def leave(c,t,design=0):
    pale=1.-ramp(t,19.165,19.454)
    u=PITCH_U
    xf(c,*TOP)
    if pale>.0:
        layer(c,pale)
        rectclip(c,0.,0.,7*u,7*u)
        square(c,0.,0.,7*u,WHITE)
        transfer(c,u,0.,0.,0.,0.,0.,1.)
        for index in [0,2,1,3]:
            q=polygon(vertices(layout()[index],u))
            translated(c,q,-.048*u,.07*u,paint(0x030304,.28,0.,.068*u))
        c.restore()
        c.restore()
    if design==1:
        for i,entry in enumerate(layout()):
            sign=1. if i in (0,2) else -1.
            at=19.203+.029*i
            d=ease(t,at,at+.473,1.749)
            xf(c,-688.5*sign*d,918.*sign*d)
            slat(c,entry,u,i,(t-24.)*1.263,sin(pi*d))
            c.restore()
    elif t<19.882:
        curtain(c,t)
    if pale>0.:
        # Keep the outline on top through the exchange of the background
        # for individual strips. It lifts as the strips leave the board.
        c.drawRect(rect(0.,0.,7*u,7*u),stroke(None,BLACK,pale,.026*u))
    c.restore()
def equation(c,t,design=0):
    c.clear(color(tint(PAPER,WHITE,ramp(t,19.302,19.859))))
    leave(c,t,design)
    for i,(a,b) in enumerate(pairs()):
        f=ease(t,19.176+.054*i,SUM-.083+.065*i,1.711)
        shape=sk.Path()
        if not a.interpolate(b,1.-f,shape):raise ValueError(i)
        translated(c,shape,-39.*sin(pi*f)*(1. if i==0 else -1.),0.,paint(tint(BLACK,chat.TYPE,f)))
    grow=ease(t,19.321,19.843,1.876)
    if grow>.001:
        plus=target('+','9 ')
        x,y,w,h=boxshape(plus)
        tx,ty=x+.5*w,y+.5*h
        frame(c,mix(895.,tx,grow),mix(475.,ty,grow),grow,(tx,ty))
        c.drawPath(plus,paint(chat.TYPE))
        c.restore()
