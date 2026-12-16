"""The added row unfolds into three stops. Two of them build the replay test."""
from blocking import *
import revision as C

A,B,D=C.WEST,C.NAME,C.EAST
R=C.RS;T=C.TS
PITCH=C.RX/R
ROOT=C.R_NAME
MID=C.MIDDLE
BLUE='2C7CE9'
ROUTE='FF6338'
SHEET=C.CODE
MARK=C.BODY
MINT=C.SELECT
UPPER=427.
LOWER=558.
LEVEL=506.
DETOUR=644.
LIFT=717
FINISH=902
SPLIT=789
WEST_X=409.
BAY_X=960.
EAST_X=1511.
SCHEMATIC=68.
PLUS=C.GUTTER
DOT_B=C.TX+(C.TCODE[8].index('.')+.5)*C.TW,C.CHECK_START+C.TS*.294
TARGET_A=C.T_WEST+len(A)*C.TW*.5
TARGET_B=C.T_HARBOR+len(B)*C.TW*.5
DX=202.
X0=163.
X1=1757.
BEND=429.
def position(f,n):
    text=(A,B,D)[n]
    old=ROOT+len(text)*C.RX*.5
    width=glide(f,[(730,R),(763,SCHEMATIC),(789,SCHEMATIC),(839,T)])
    if n==0:
        x=glide(f,[(731,old),(752,565.,-21.1),(769,WEST_X),(SPLIT,WEST_X),(815,874.,26.54),(842,TARGET_A)])
        y=glide(f,[(730,MID-C.RH),(754,415),(772,UPPER),(SPLIT,UPPER),(816,487,2.50),(840,C.TY+C.TH)])
    elif n==1:
        x=glide(f,[(734,old),(772,BAY_X),(SPLIT,BAY_X),(834,TARGET_B)])
        y=glide(f,[(735,MID),(770,LOWER),(SPLIT,LOWER),(822,C.CHECK_START)])
    else:
        x=glide(f,[(729,old),(748,1216,27.3),(775,EAST_X),(SPLIT,EAST_X),(815,2105.,37.9),(829,2528.,35.)])
        y=glide(f,[(730,MID+C.RH),(745,648.),(758,581.,-13.),(775,UPPER)])
    return x,y,width

def retract(c,f):
    """Retract only the syntax that isn't needed in the assertion."""
    v=sm(f,731,758)
    if v>=1:return
    q=sm(f,727,746)
    o=1-v
    # Fold out of the way, over a single shared edge beneath the filename.
    with save(c):
        clip(c,0,259,1920,708)
        with save(c,0,-109*v):
            C.source_line(c,C.RCODE[0],C.R0,C.RY,R,o)
            C.numeral(c,1,C.R0-98,C.RY,R,o)
        with save(c,0,101*v):
            C.source_line(c,C.RCODE[4],C.R0,C.RY+4*C.RH,R,o)
            C.numeral(c,5,C.R0-98,C.RY+4*C.RH,R,o)
    if q<1:
        for i,s in enumerate((A,B,D)):
            y=MID+(i-1)*C.RH
            C.numeral(c,i+2,C.R0-98-q*125,y,R,1-q,i==1)
            x,ty,size=position(f,i)
            dx=size*PITCH
            C.mono(c,',',x+dx*(len(s)*.5+1)+21*q,ty,size,C.BODY,1-q)
        C.mono(c,'+',PLUS-125*q,MID-1,R*.89,C.GREEN,1-q,510,.5)
def mint(c,f):
    """The mint diff background stays with its own literal throughout."""
    x,y,k=position(f,1)
    w=k*PITCH
    start=C.R0-179
    end=C.R0+(len(C.RCODE[0])+.8)*C.RX
    a=sm(f,729,752)
    b=sm(f,782,808)
    l=lerp(start,x-w*4.74,a)+b*.52*w
    r=lerp(end,x+w*4.74,a)-b*.52*w
    h=lerp(C.RH*.97,k*1.30,b)
    alpha=1-sm(f,828,859)
    box(c,l,y-h*.5,r-l,h,MINT,8*a,alpha)
    box(c,l,y-h*.5,4.7,h,'239154',a=1-a)
def node(c,x,y,u=1,s=1,ink=MARK,interior=SHEET):
    if s<=0 or u<=0:return
    circ(c,x,y,17.4*s,ink,u)
    circ(c,x,y,10.45*s,interior,u)
def stops(c,f):
    for i,w in enumerate((A,B,D)):
        x,y,k=position(f,i)
        if x>2300.:continue
        step=PITCH*k
        center=x-len(w)*step*.5
        t=sm(f,733+i*2,762+i*2)*(1-sm(f,798+i*3,831+i*4))
        # The opening quotes carried the strings here. Keep the two needed ones
        # attached, so even the fast overtake reads as one continuous move.
        if t<=0:
            C.quote(c,w,center,y,k,1)
        else:
            ink=blend(C.STR,'122A39',t)
            mark=blend(C.STR,'DF4C20',t)
            C.mono(c,w,center,y,k,ink)
            for s in (-1,1):
                q=center+(len(w) if s>0 else -1)*step
                C.mono(c,'"',q+s*t*4.,y-t*2.,k,mark)
def first_track(c,f):
    # A thin piece of the blue annotation emerges from under the inserted row.
    # It runs to the midpoint, then opens into a full transit line.
    tip=sm(f,LIFT,741)
    reveal_left=sm(f,735,773)
    reveal_right=sm(f,751,785)
    unfold=sm(f,733,768)
    x,y,k=position(f,1)
    base=lerp(574.,LEVEL,unfold)
    low=lerp(574.,DETOUR,unfold)
    a=x-DX
    b=x+DX
    if tip<=0:return
    color=blend(BLUE,ROUTE,sm(f,742,771))
    width=lerp(4.5,12.,sm(f,732,766))
    if f<747:
        # The initial dash departs the plus and contracts as it arrives.
        end=lerp(PLUS,x,sm(f,717,741))
        left=lerp(PLUS,x,sm(f,727,747))
        line(c,left,low,end,low,color,width,sm(f,717,724))
        circ(c,end,low,9.3,color,sm(f,717,725))
    if reveal_left>0:
        west=poly([(x,low),(a,low),(x-309,low,x-320,base,x-BEND,base),(X0,base)])
        east=poly([(x,low),(b,low),(x+309,low,x+320,base,x+BEND,base),(X1,base)])
        for p,q in ((west,reveal_left),(east,reveal_right)):
            if q<=0:continue
            path(c,reveal(p,0,q),color,width)
            if q<1:
                ex,ey,_=onpath(p,q)
                circ(c,ex,ey,width*.91,color,1-sm(q,.86,1))
    # Register the center stop first.
    for j,(cx,cy,on) in enumerate([(WEST_X,base,757),(x,low,741),(EAST_X,base,768)]):
        node(c,cx,cy,sm(f,on,on+8),land(f,on,on+19,.114,.62))
    t=sm(f,745,785)
    if 0<t<1:
        circ(c,x,low,16+51*out(t,0,1,1.52),ROUTE,.51*(1-t),2.65)
def text_rows(c,f):
    """Carry the test rows in on the wake of a station."""
    if f<=794:return
    x0,y0,k0=position(f,0)
    front0=x0-k0*PITCH*5-3
    for j in range(3):
        ii=j+6
        y=C.TY+j*C.TH
        # Whole keywords emerge behind the actual traveling label. Never cut
        # through a letter or leave an accidental partial word on a hold.
        start=(802,806,809)[j]
        C.numeral(c,ii+1,C.TX-25,y,T,sm(f,start,start+7))
        omit=() if j==0 else ('"West End"',')',';') if j==1 else ('"Harbor"',')',';','.')
        for n,(index,token,ink) in enumerate(C.tokens(C.TCODE[ii])):
            if token in omit:continue
            x=C.TX+C.TW*index
            at=(802,809,813)[j]+n*(3.52,3.98,3.32)[j]
            free=1.
            if j==0:
                free=max(sm(front0-x-C.TW*len(token),2,39),sm(y0-C.TY,60,78))
            if j==1:
                free=sm(front0-x-C.TW*len(token),1,38)
                if token=='(':free=sm(f,840,849)
            a=sm(f,at,at+7.82)*free
            C.mono(c,token,x,y+(1-a)*15.,T,ink,a)
        if j:
            x=C.T_WEST if j==1 else C.T_HARBOR
            length=len(A) if j==1 else len(B)
            C.mono(c,');',x+(length+1)*C.TW,y,T,C.BODY,sm(f,832+j*2,846+j*2))
def split_track(c,f):
    """The outer rail carries Pier 8 away. The other two part into baselines."""
    # The western stroke tucks under the name before pulling the stop through
    # the test. Its height follows the run, preserving clearance above Harbor.
    u=sm(f,SPLIT,811)
    v=sm(f,804,843)
    w=sm(f,799,824)
    x0,y0,k0=position(f,0);x1,y1,k1=position(f,1);x2,y2,k2=position(f,2)
    a=lerp(BAY_X-DX,x0+k0*PITCH*5.25,u)
    b=x0
    y=lerp(LEVEL,y0+k0*.87,u)
    dock=lerp(DETOUR,y,u)
    left=lerp(X0,x0-k0*PITCH*5.25,u)
    ink=blend(ROUTE,'1578D8',w)
    if v<1:
        section=poly([(left,y),(a-227*(1-u),y),(a-118*(1-u),y,a-107*(1-u),dock,a,dock)])
        path(c,reveal(section,0,1-sm(f,815,844)*.85),ink,12.-7.*v,1-v*v)
        node(c,b,y,1-v,.99-.4*v,blend(MARK,BLUE,w))
    # The right part leaves with the unused stop, preserving its offset.
    offset=x2-EAST_X
    if offset<859.:
        freeze=BAY_X+DX+offset
        p=poly([(freeze,DETOUR),(freeze+107,DETOUR,freeze+118,LEVEL,freeze+227,LEVEL),(X1+offset,LEVEL)])
        path(c,p,ROUTE,12.)
        node(c,x2,LEVEL)
    # A new baseline extends back from the station. A single point becomes
    # the operator in assert.equal, which will open the dark test view.
    trail=sm(f,810,844)
    x=lerp(x1,DOT_B[0],trail)
    y=lerp(lerp(DETOUR,y1+k1*.88,u),DOT_B[1],sm(f,843,852))
    a=lerp(BAY_X-DX,x1-k1*PITCH*4.6,u)
    right=lerp(BAY_X+DX,x1+k1*PITCH*4.6,u)
    left=lerp(a,x,sm(f,811,829))
    tx=lerp(right,x,sm(f,821,846))
    height=lerp(DETOUR,y1+k1*.88,u)
    if f<847:
        line(c,left,height,tx,height,blend(ROUTE,BLUE,trail),lerp(12.,4.,trail),1-sm(f,839,847))
    # Land exactly inside the punctuation. It remains blue until the test is armed.
    rim=lerp(17.4,5.27,sm(f,815,851))
    mid=lerp(10.45,0.,sm(f,815,851))
    circ(c,x,y,rim,blend(MARK,BLUE,sm(f,807,839)))
    if mid>0:circ(c,x,y,mid,SHEET)
def armed(c,f):
    if f>=902:return
    x,y=DOT_B
    alpha=1-sm(f,879,902)
    circ(c,x,y,5.27,BLUE,alpha)
    if f>848:
        u=sm(f,848,885)
        if 0<u<1:circ(c,x,y,6+22*out(u,0,1,1.71),BLUE,.50*(1-u),2.3)

def passage(c,f):
    c.clear(col(C.CODE))
    C.file_header(c,f)
    if f<852:
        mint(c,f)
        retract(c,f)
        if f<=SPLIT:first_track(c,f)
        else:split_track(c,f)
        text_rows(c,f)
        stops(c,f)
    else:
        if f<859:mint(c,f)
        C.quote(c,A,C.T_WEST,C.TY+C.TH,T,1)
        C.quote(c,B,C.T_HARBOR,C.CHECK_START,T,1)
        C.test_block(c,f)
        armed(c,f)

