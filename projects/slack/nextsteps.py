"""'notes' becomes 'next steps' in the same piece of typesetting.

Four of the letters are the original outlines. The o opens into an e and
the spaces for x, s, t and p open inside the moving word. Every stem is
placed using its actual advance. The counter of the o pushes the stock out.
"""
from studio import *
from voice import say,ORANGE,AZURE
from opening import PULP,VIOLET
from proofword import TONE
from letterpress import print_e
from inkturn import project
from continuation import ACTION,MOVE,REPORT,REST,ICE,FELT,action_pose,step_pos,action,steps,switch

OLD=ACTION.pick('notes')
PAST=ACTION.span(0,18)
TRACKS=((19,4),(20,5),(21,7),(22,11),(23,13))
INSETS=((6,5,7),(9,7,11),(10,7,11),(12,11,13))
POSE=step_pos(1774.)

@lru_cache(maxsize=48)
def old(n):return ACTION.span(n,n+1)
@lru_cache(maxsize=52)
def new(n):return REPORT.span(n,n+1)

def pose(t):
    x,y,z=action_pose(min(t,1714.))
    lead=swing(t,1714.,1740.,.429,2.1,2.78)
    track=swing(t,1745.,1768.,.442,2.47,2.61)
    h=swing(t,1748.,1774.,.427,2.41,2.87)
    # Bring the named object to the center before it opens into two words.
    cx=mix(x+OLD.cx*z,CX,lead)
    cy=mix(y+OLD.cy*z,CY,lead)
    newx,newy,newz=POSE
    dest=newx+newz*REST[1].cx
    post=newy+newz*REST[1].cy
    cx=mix(cx,dest,h)
    cy=mix(cy,post,h)
    ratio=mix(z,2.28,lead)
    size=mix(ratio*OLD.size,newz*REPORT.size,h)
    oldcenter=OLD.cy/OLD.size
    newcenter=REST[1].cy/REPORT.size
    y0=cy-size*mix(oldcenter,newcenter,h)
    return cx,y0,size,track

def shifted(t):
    x,y,size,p=pose(t)
    memo={}
    for i,j in TRACKS:
        raw=(old(i).cx-OLD.cx)/OLD.size
        end=(new(j).cx-REST[1].cx)/REPORT.size
        center=x+size*mix(raw,end,p)
        memo[j]=center
    return memo

def inset_positions(t,y,size):
    if t<1748.:return
    known=shifted(t)
    z=size/REPORT.size
    for j,left,right in INSETS:
        L=known[left]+new(left).w*z*.5
        R=known[right]-new(right).w*z*.5
        # The whole interval is aligned by its adjoining ink.
        g=new(j)
        fx0=new(left).r;fx1=new(right).l
        ratio=(g.cx-fx0)/(fx1-fx0)
        cx=mix(L,R,ratio)
        at=1753.+(j-6)*.61
        rise=out(t,at,at+8.1,2.55)
        gap=sat((R-L)/(z*(fx1-fx0)))
        amount=min(gap,rise)
        if amount<.002:continue
        tilt=(1. if j in (6,10) else -1.)*.197*(1.-rise)
        height=1.-.625*(1.-rise)**3
        yield j,g,cx,y+z*g.cy,z*amount,z*height,tilt

def new_arrivals(c,t,x,y,size,p,ink):
    for j,g,cx,cy,z,zy,tilt in inset_positions(t,y,size):
        with save(c,cx,cy,z,0.,zy=zy):
            c.skew(0.,tilt)
            g.draw(c,0.,0.,ink)

def counter(t):
    x,y,size,p=pose(t)
    cx=shifted(t)[5]
    cy=mix(old(20).cy/ACTION.size,new(5).cy/REPORT.size,p)
    return cx,y+cy*size,size

def letters(c,t,ink,lead=PULP):
    x,y,size,p=pose(t)
    known=shifted(t)
    for i,j in TRACKS:
        cx=known[j]
        if i!=20 or p>.997:
            g=new(j)
            printline(c,g,cx,y,ink,z=size/REPORT.size,base='baseline')
        else:
            oval=old(i);e=new(j)
            k=swing(t,1751.,1760.,.39,1.81,2.66)
            print_e(c,oval,e,cx,y,size,k,ink)
    new_arrivals(c,t,x,y,size,p,ink)
    if t>1761.5:
        f,xx,yy,zz,r,a=conjunction(t)
        with save(c,xx,yy,zz):
            project(c,REST[0],0.,0.,f,lead,TONE,r,a)

def conjunction(t):
    x,y,size,p=pose(t)
    known=shifted(t)
    f=out(t,1761.5,1773.,2.05)
    gx,gy,gz=POSE
    term=REST[0]
    space=new(4).l-term.r
    dest=known[4]-new(4).w*size/REPORT.size*.5-gz*(term.w*.5+space)
    return f,dest-gz*term.cx,gy,gz,52.3,pi-.045

def earlier(c,t):
    fade=swing(t,1713.,1737.,.45,2.28,2.48)
    if fade>=1:return
    ox,oy,oz=action_pose(1714.)
    x,y,size,p=pose(t)
    left=x+(OLD.l-OLD.cx)*size/ACTION.size
    with save(c):
        crop(c,-15.,0.,left-16.,H,0,False)
        printline(c,PAST,ox+oz*PAST.cx-1510.*fade,oy,PULP,z=oz,base='baseline',blur=1.5*sin(fade*pi))

def breath(t,variant=0):
    x,y,size=counter(t)
    reach=swing(t,1738.,1759.,.517,2.24,2.62)
    breath=swing(t,1746.,1772.,.461,2.29,2.66)
    width=107.+1230.*reach+862.*breath**2
    radius=2.+21.*reach+1027.*breath
    pressure=sin(pi*reach)*.74+sin(pi*breath)
    top=[];bot=[]
    n=121
    for i in range(n):
        k=2.*i/(n-1)-1.
        xx=width*k
        q=xx/(width+.01)
        normal=(1.-q*q)**.67
        c0=.47*cos(6.7*q+t*.19)+.35*cos(9.6*q-t*.12)+.19*sin(18.9*q-t*.06)
        if variant==1:c0=sin(7.21*q-.4)
        val=normal*(.93+.47*c0*(1.-.86*breath))
        ht=val*radius
        center=y+pressure*(14.*sin(4.17*q+t*.041)+10.*sin(7.7*q-t*.17))
        top.append((x+xx,center-ht))
        bot.append((x+xx,center+ht))
    return top,bot,pressure,reach,breath

def print_stock(c,t,variant=0):
    if t<1738.:return
    top,bottom,pressure,v,p=breath(t,variant)
    path1=path(top+bottom[::-1],True)
    with save(c):
        c.clipPath(path1,doAntiAlias=True)
        box(c,0.,0.,W,H,PULP)
        letters(c,t,TONE,VIOLET)
    if pressure>.01:
        outline=blend(0x78DBFF,0xF5C25E,p*.84)
        mark(c,top,outline,3.8*pressure)
        mark(c,bottom,ICE,3.8*pressure)
    if t<1767. and variant==0:
        q=ease(t,1738.,1747.)*(1.-ease(t,1756.,1767.))
        for j in range(0,len(top),1):
            u=j/(len(top)-1)
            k=sin(pi*u)**.74
            for sign,row,cols in [(-1.,top,AZURE),(1.,bottom,ORANGE)]:
                x,y=row[j]
                a=.53+.39*sin(u*24.4+t*.19)**2
                h=(71.*a+80.*bump((u-.58+.18*sin(t*.31))/.09))*q*k
                if h<=1.:continue
                rad=min(6.31,(top[1][0]-top[0][0])*.357)*q
                col=stops(.47+.38*cos(j*.24+t*.42),cols)
                line(c,(x,y+sign*(2.+rad)),(x,y+sign*h),col,rad*2.,.91*q)

def replace(c,t,variant=0):
    if t<1714.:return switch(c,t)
    if t>=1774.:
        box(c,0,0,W,H,PULP);steps(c,t)
        return
    box(c,0,0,W,H,FELT)
    earlier(c,t)
    print_stock(c,t,variant)
    if t<1738.:
        letters(c,t,ICE)
    else:
        top,bottom,_,_,_=breath(t,variant)
        with save(c):
            c.clipPath(path(top+bottom[::-1],True),sk.ClipOp.kDifference,doAntiAlias=True)
            letters(c,t,ICE)

def test():
    moments=(1705.,1722.,1737.,1745.,1751.,1755.,1759.,1764.,1773.,1786.,1805.,1854.)
    s,c=page(W*3,4*H,.229,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            replace(c,t)
    export(s,D/'cache'/'follow-C.png')
if __name__=='__main__':test()
