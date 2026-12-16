"""The colleague who was absent can read the action.

The bottom line stays in its original place while the canvas gives way to
the editorial passage. The checkbox remains open. This is a decision, not an
automatically completed task.
"""
from studio import *
from voice import say,AZURE,ORANGE,foil
from continuation import continuation
from nextsteps import replace
from notespage import frame as document
from notespage import view as page_view,EDGE,RESULT,TASK,CHECK
from opening import PULP,VIOLET
from duet import FELT
from team import avatar,CHIPS,NAMES
from proofword import TONE
from membrane import RGB,BYTE,cv2,clamp

FIRST=say('So the teammate',153.)
NEXT=say('who missed the call',149.)
ENDING=say('knows exactly what to print.',129.,word=.046)
TASK_LINE=interface(TASK,14.94)
ARRIVE=2087.
TASK_VIEW=page_view(ARRIVE)
ATTEND=FIRST.parts('So the','teammate')
MISSING=NEXT.parts('who','missed','the call')
FINAL=ENDING.parts('knows','exactly','what to','print.')
HOLD=2319.

def cut(c,t):
    if 1714.<=t<1785.:return replace(c,t)
    return continuation(c,t)

def written_pose(t):
    x,y=TASK_VIEW.p(EDGE+20.44,RESULT+26.28)
    z=TASK_VIEW.z
    start=x-TASK_LINE.l*z,y-TASK_LINE.cy*z
    total=TASK_LINE.w+(20.44-1.03)
    s=swing(t,ARRIVE,2116.,.402,2.1,2.84)
    dest=5.41
    xc=CX-(total*.5-19.41+TASK_LINE.l)*dest
    yc=838.-TASK_LINE.cy*dest
    x,y,z=vblend((*start,z),(xc,yc,dest),s)
    pop=swing(t,2262.,2319.,.39,2.21,2.61)
    x,y,z=vblend((x,y,z),(CX-(total*.5-19.41+TASK_LINE.l)*5.5,CY-TASK_LINE.cy*5.5,5.5),pop)
    return x,y,z

def row(c,t):
    x,y,z=written_pose(t)
    with save(c,x,y,z):
        box(c,TASK_LINE.l-19.41,TASK_LINE.cy-6.15,11.84,11.84,CHECK,2.55,s=.89)
        mark(c,TASK_LINE.path,UI)

def roll(t):
    # The paper carrying the selected line is optically stationary at the cut.
    first=swing(t,2086.,2117.,.378,2.1,2.72)
    last=swing(t,2264.,2317.,.46,2.23,2.41)
    top=mix(832.,622.,first)
    return mix(top,-172.,last)

def track(t,pair):
    i=pair
    if i==0:
        a0=2112.;a1=2164.; sign=1.
    else:
        a0=2154.;a1=2209.;sign=-1.
    p=swing(t,a0,a1,.436,2.21,2.56)
    center=sign*mix(-921.,925.,p)
    level=sin(pi*p)**.51
    return CX+center,level

def impression(c,t,mode=0):
    top=roll(t)
    box(c,0.,0.,W,H,FELT)
    def crease(x0):
        v=top
        for id in (0,1):
            px,level=track(t,id)
            h=(x0-px)/173.
            v+=level*(1 if id else -1.)*30.*h*bump(h)
        return v
    if mode==2:
        upper=[(xx,crease(xx)) for xx in range(-41,W+65,8)]
        mark(c,upper+[(W+64,H+16),(-41,H+16)],WHITE)
    else:box(c,0.,top,W,H-top,WHITE)
    if mode==1:return
    # The two colors pass above the written line. Kit has no speaking lane.
    for j in [0,1]:
        x,level=track(t,j)
        if level<.002:continue
        for k in range(-19,20):
            xx=x+k*11.
            f=ease(xx,0.,96.)*ease(xx,W,W-96.)
            tone=ORANGE if not j else AZURE
            ink=stops(.51+.31*cos(.36*k+t*.27)+.14*sin(k*.77),tone)
            m=.58*bump((k-6.)/4.83)+bump((k+4.)/4.4)+.25*bump((k-13.)/2.09)
            wet=(.56+.51*cos(k*.73+t*.33)**2)*level*f
            h=(3.+(72. if mode else 42.)*m)*wet
            if h<=1.:continue
            if mode==0:
                foil(c,xx,top,h,6.6*wet,ink,sign_or(j),.51,FELT)
            else:
                for s in (-1.,1.):
                    col=ink if s<0 else blend(ink,TONE,.21)
                    y=crease(xx)
                    line(c,(xx,y+s*1.6),(xx,y+s*h),col,7.53*level)
def sign_or(i):return 1. if i else -1.

def lead_pose(t):
    shift=swing(t,2193.,2226.,.44,2.2,2.81)
    size=165.
    oldgap=54.
    newgap=46.
    cluster=206.*ease(t,2087.,2117.)*ease(t,2171.,2134.)
    span0=FIRST.w+oldgap+size+cluster
    span1=NEXT.w+newgap+size
    span=mix(span0,span1,shift)
    start=swing(t,2086.,2114.,.468,2.1,2.75)
    x=CX-span*.5
    y=mix(353.,313.,start)
    fall=swing(t,2263.,2308.,.61,1.8,2.5)
    y-=(481.*fall)
    xleft=x+size+cluster+mix(oldgap,newgap,shift)
    return x,y,xleft,size,cluster

def group(c,t):
    x,y,xx,d,gap=lead_pose(t)
    p=swing(t,2085.,2103.,.343,1.61,2.61)
    if p<=.001:return
    fly=swing(t,2144.,2174.,.465,2.19,2.87)
    for i in [0,1,2]:
        if i<2 and gap<1.:continue
        push=out(t,2087.+i*4.43,2108.+i*4.43,2.57)
        if push<=.001:continue
        appear=1.-ease(t,2143.+i*3.,2164.+i*3.) if i<2 else 1.
        if appear<=.001:continue
        center=x+d*.5+i*gap*.5
        v=push*appear
        z=push**.73*(.63+.37*appear)
        radius=d*z*.5
        lift=(1.-push)*36.-(1.-appear)*16.
        with save(c,center,y+lift):
            if appear<.999:c.saveLayerAlpha(None,round(appear*255))
            avatar(c,i,-radius,-radius,d*z,.18,border=FELT,st=.044)
            if appear<.999:c.restore()

def caption(c,t):
    if t<2087. or t>=2305.:return
    x,y,xtext,sz,cluster=lead_pose(t)
    if t<2212.:
        for i,g in enumerate(ATTEND):
            a=2089.+i*7.7
            p=out(t,a,a+17.,2.34)
            off=ease(t,2191.+i*3.1,2207.+i*3.1)
            if p<=.001 or off>.87:continue
            with save(c,xtext-FIRST.l,y-FIRST.cy):
                crop(c,g.l-3.,g.t-3.,g.w+6.,g.h+6.)
                g.draw(c,0.,(1.-p-off)*(g.h+6.),PULP,'origin','baseline')
    if t>=2204.:
        for i,g in enumerate(MISSING):
            a=(2204.,2215.,2208.)[i]
            p=out(t,a,a+13.8,2.18)
            if p<=.001:continue
            col=0xFFDC76 if i==1 else PULP
            anchor=xtext-NEXT.l
            with save(c,anchor,y-NEXT.cy):
                crop(c,g.l-3.,g.t-3.,g.w+6.,g.h+6.)
                if i!=1:
                    g.draw(c,0.,(1.-p)*(g.h+6.),col,'origin','baseline')
                else:
                    with save(c,g.cx,g.cy,.32+.68*p,0,zy=.8+.2*p):
                        g.draw(c,0.,0.,col)

# The definite article can travel intact from one thought to the next.
HEAD=FIRST.parts('So','the','teammate')
CLAUSE=NEXT.parts('who','missed','the','call')
YELLOW=0xFFDC76
LETTERS=tuple(NEXT.span(i,i+1) for i in range(4,10))

def article_position(t,option=1):
    _,y,xx,_,_=lead_pose(t)
    h,k=HEAD[1],CLAUSE[2]
    q=swing(t,2192.,2212.,.448,1.94,2.25)
    x=xx+mix(h.cx-FIRST.l,k.cx-NEXT.l,q)
    y+=mix(h.cy-FIRST.cy,k.cy-NEXT.cy,q)
    height=21.5 if option>=2 else 0.
    y-=height*sin(pi*q)**2
    z=mix(1.,k.w/h.w,q)
    return x,y,z

def holes(c,t,xx,y,cap):
    # The gap behind the moving article briefly has the shape of the two
    # voices traveling along the divide. Their silence reads as 'missed'.
    word=CLAUSE[1]
    if t<2201.:return
    if t>=2220.:
        word.draw(c,xx,y,YELLOW,'origin','baseline')
        return
    pitch=10.16
    n=ceil((word.w+12.)/pitch)
    with save(c,xx,y):
        limit=min(cap-xx-18.,word.r+4.)
        if limit<word.l:return
        crop(c,word.l-4.,word.t-4.,limit-word.l+4.,word.h+8.,0,False)
        p=sk.Path()
        for i in range(n):
            pos=(i+.5)/n
            start=2200.8+9.47*pos+.51*sin(27.4*pos)-.76*cos(49.*pos)
            arrive=out(t,start,start+7.86,2.09)
            if arrive<.003:continue
            x=word.l-6.+pitch*(i+.5)
            y0=word.cy+6.6*cos(i*.45)+9.4*sin(i*.36)
            hw=(.25+.75*arrive)*.5*pitch
            y1=mix(y0,word.t-12.,arrive)
            y2=mix(y0,word.b+12.,arrive)
            if arrive>.83:hw+=1.38*ease(arrive,.83,.975)
            radius=hw*(1.-ease(arrive,.68,.94))
            r=sk.Rect.MakeXYWH(x-hw,y1,hw*2.,y2-y1)
            p.addRoundRect(r,radius,radius)
        c.clipPath(p,doAntiAlias=True)
        word.draw(c,0.,0.,YELLOW,'origin','baseline')

def article(c,t,option=1):
    if t<2188. or t>=2229.:return caption(c,t)
    _,y,xx,_,_=lead_pose(t)
    ax,ay,f=article_position(t,option)
    h=HEAD[1]
    left=ax-.5*h.w*f
    right=ax+.5*h.w*f
    # The outgoing noun leaves through its cap line. The article moves
    # across the space it vacates and remains visible throughout.
    for i in (0,2):
        g=HEAD[i]
        p=ease(t,2191.-1.4*i,2202.-1.41*i)
        if p>=.997:continue
        x=xx-FIRST.l
        top=g.t-2.
        edge=g.l-3. if i==0 else max(g.l-3.,right-x+18.)
        with save(c,x,y-FIRST.cy):
            if edge>=g.r+2.:continue
            crop(c,edge,top,g.r+2.5-edge,g.h+4.,0,False)
            g.draw(c,0.,-(g.h+5.)*p,PULP,'origin','baseline')
    # 'who' and 'call' have separate entrances. The gap acquires the
    # colleague's own color just as 'the' finds its new position.
    x=xx-NEXT.l
    for i,begin,end in [(0,2197.,2208.),(3,2204.,2217.)]:
        g=CLAUSE[i]
        q=out(t,begin,end,2.11)
        if q<.003:continue
        cap=g.r+2.5 if i==3 else min(g.r+2.5,left-x-17.)
        if cap<=g.l-3.:continue
        with save(c,x,y-NEXT.cy):
            crop(c,g.l-3.,g.t-3.,cap-g.l+3.,g.h+6.,0,False)
            g.draw(c,0.,(g.h+7.)*(1.-q),PULP,'origin','baseline')
    if option==1:
        g=CLAUSE[1]
        q=out(t,2205.,2222.,2.25)
        with save(c,x,y-NEXT.cy):
            cap=min(g.r+2.5,left-x-17.)
            if cap>g.l-2. and q>.003:
                crop(c,g.l-2.,g.t-2.,cap-g.l+2.,g.h+4.,0,False)
                g.draw(c,0.,0.,YELLOW,'origin','baseline')
    elif option==3:
        holes(c,t,x,y-NEXT.cy,left)
    else:
        for i,g in enumerate(LETTERS):
            q=out(t,2201.4+i*1.72,2211.4+i*1.72,2.24)
            if q<.002:continue
            with save(c,x,y-NEXT.cy):
                cap=min(g.r+2.5,left-x-17.)
                if cap<=g.l-2.:continue
                crop(c,g.l-2.,g.t-2.,cap-g.l+2.,g.h+4.,0,False)
                g.draw(c,0.,(g.h+6.)*(1.-q),YELLOW,'origin','baseline')
    printline(c,h,ax,ay,PULP,z=f)

def read(c,t,mode=2):
    if t<ARRIVE:return cut(c,t)
    impression(c,t,mode)
    if t<2305.:
        # Keep the action on the page even when the line above has gone quiet.
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            article(c,t,3)
    row(c,t)
def test():
    moments=(2066.,2087.,2096.,2110.,2130.,2153.,2167.,2195.,2217.,2232.,2284.,2318.)
    s,c=page(W*3,4*H,.253,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            read(c,t)
    export(s,D/'cache'/'handoff-B.png')
    print('margins',FIRST.w,NEXT.w,ENDING.w,TASK_LINE.w)
if __name__=='__main__':test()
