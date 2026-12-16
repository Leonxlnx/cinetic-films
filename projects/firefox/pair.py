"""Movement III. Rejoin the film, put the guide beside it and line up the bells."""
from camera import *
from lookup import PICK,RETURN

CLOSE_RAIL=1495
OPEN_MENU=1545
ADD_SPLIT=1620
CHOOSE=1708
COMPARE=1722
TURN=1830
REJOIN=1883
ANSWER=2018
LEFT=50
TOP=54
VH=661
GAP=8
SPLIT_W=609
DIVIDE=LEFT+SPLIT_W+GAP/2
RIGHT=LEFT+SPLIT_W+GAP
ICON=(24,25)
TAB=(25,73)
ROW=(201,154)
LIST=(1033,365)
TOUCH=(31+LEFT,TOP+VH-46)
REVEAL=(RIGHT+SPLIT_W/2+57,TOP+VH-50.5)
SCREEN=(1000,25)
def page_scroll(t):
    return 70*ease(t,2096,2134,1.35,2.1)
def screen_mouse(t):
    return handmove(t,2094,2138,(1122,598),(1055,523),(934,179),SCREEN,1.38,1.81)

# The top-down bell leaves PiP and turns up under the same point in the lens.
restored=lens(
 (1429,0,0,1.489,  0,0,0,267.45,4.80),
 (1446,0,0,1.578,-.36, .7,1.8,223,13),
 (1459,0,0,1.952,-.25,-1.7,3.8,201,57),
 (1480,0,0,3.51,  .17,-4.2,6.8,358,203),
 (1495,0,0,3.783, .21,-3.3,6.1,407,226),
 (1505,0,0,3.795, .19,-2.8,6.0,406,226),
 (1525,0,0,3.67,  .15,-2.4,6.9,357,208),
 (1543,0,0,3.58,  .11,-1.2,7.3,325,183),
 (1554,0,0,3.42,  .08, .3,8.0,269,133),
 (1571,0,0,3.173, .01,1.2,10.4,118,62),
 (1590,0,0,3.211,-.25,1.2,11.1, 84,52),
 (1628,0,0,3.308,-.38,1.0,11.7, 67,44)
)
def return_pointer(t):
    if t<1504:
        pt=handmove(t,1434,1483,(343,194),(298,92),(96,27),ICON,1.35,1.85)
        return pt,'sidebar',smooth(t,1465,1480),tap(t,CLOSE_RAIL)
    if t<1552:
        pt=handmove(t,1508,1537,ICON,(67,25),(35,69),TAB,1.28,1.87)
        return pt,'dive',smooth(t,1527,1535),tap(t,OPEN_MENU)
    pt=handmove(t,1555,1593,TAB,(130,72),(179,122),ROW,1.5,1.65)
    return pt,'dive',1,tap(t,ADD_SPLIT)
def here(c,t):
    desktop(c,t,.14)
    with local(c):
        mount(c,restored(t))
        pt,hot,over,press=return_pointer(t)
        side=lerp(SIDE,48,ease(t,1500,1524,1.73,2.1))
        with local(c):
            outer(c)
            x,y,w,h=window(c,'dive',0,side,1,0,hot,over,press,translated=True)
            with region(c,x,y,w,h,7):
                hide=1-smooth(t,1459,1482)
                with plane(c,4.35*span(t,1549,1577,1621,1628),.54) as b:
                    below(b,video(t),w,h,caption_op=0,t=source_time(t),ui=hide,focus=(.18,.36))
        if t>=1547:
            split_menu(c,*TAB,smooth(t,1547,1553),smooth(t,1579,1587),tap(t,ADD_SPLIT))
        pointer(c,*pt,'arrow',1.045,press)

choice=lens(
 (1627,640,360,1.503,   0,0,0,960,540),
 (1639,648,359,1.553,   0,0,0,960,540),
 (1659,724,345,1.949,   0,0,0,961,533),
 (1679,738,340,2.031,   0,0,0,961,536),
 (1706,753,338,2.096,   0,0,0,961,536),
 (1722,760,337,2.107,   0,0,0,961,536),
)
# Crop trim in CSS pixels. This places the yellow clusters at the same
# relative position when the visitor pauses on the chosen camera field.
TRIM_X=-4.25
TRIM_Y=2.80
def focus_in(m):
    # The Below page has a responsive crop, with a fixed centre of interest
    # in the source image, also when the human viewer moves the divider.
    mag=1.135
    s=max(m/1920,VH/1080)*mag
    xfocus=limit((717*s-.506*m-TRIM_X)/max(.01,1920*s-m))
    yfocus=limit(.24-TRIM_Y/max(.01,1080*s-VH))
    return (xfocus,yfocus),mag
def online(c,t,m,ui=1,compact=True,focus=None,zoom=0):
    if focus is None:focus,zoom=focus_in(m)
    with region(c,LEFT,TOP,m,VH,8):
        img=video(t,max(m,1.778*VH)*scale_at(c,m*.48,210))
        below(c,img,m,VH,0,source_time(t),compact=compact,ui=ui,paused=t>=HOLD,focus=focus,zoom=zoom)
def page_menu(c,t):
    v=ease(t,1627,1654,1.52,2.06)
    span_w=(SPLIT_W*2+GAP)
    m=lerp(span_w,SPLIT_W,v)
    n=span_w-m-GAP
    px=LEFT+m+GAP
    xt=1-smooth(t,1648,1657)
    with local(c):
        mount(c,choice(t))
        x,y,w,h=window(c,'dive',0,48,1,0,split='picker',translated=True)
        focus,mag=focus_in(m)
        online(c,t,m,ui=smooth(t,1631,1648),compact=True,focus=mix((.18,.36),focus,v),zoom=lerp(1,mag,v))
        if n>1.5:
            with region(c,px,TOP,n,VH,8):
                with local(c,n-SPLIT_W,0):
                    tab_picker(c,SPLIT_W,VH,smooth(t,1687,1697),smooth(t,1630,1654))
            framing(c,px,TOP,n,VH,False)
        if v>.15:framing(c,LEFT,TOP,m,VH,True)
        pt=handmove(t,1631,1701,(405,322),(695,142),(889,381),LIST,1.4,1.76)
        pointer(c,*pt,'arrow',1.08,tap(t,CHOOSE))
def divider(t):
    a=ease(t,1764,1791,1.8,2.2)
    b=ease(t,1792,1813,1.55,1.82)
    return SPLIT_W-115*(a-b)
def guide_area(c,w,answer=1,rise=1,hot=0,pressed=0,scroll=0):
    # The article continues beneath the illustration. Scroll before choosing
    # the exact image so the screenshot controls fit beneath its lower edge.
    rect(c,0,0,w,VH,CREAM)
    with local(c,0,-scroll):
        masthead(c,w,1)
        with region(c,0,70,w,VH-70):plate_card(c,w,VH-70,answer,rise,hot,pressed)

def under(c,t,m=SPLIT_W,side_active='english',answer=0,rise=1,press=0,hot=0,resize=0,down=0,scroll=0,
          tool='',control=0,contact=0,overlay=None,display=1):
    n=SPLIT_W*2-m
    start=LEFT+m+GAP
    x,y,w,h=window(c,side_active,0,48,1,0,tool,control,contact,split=True,translated=True)
    in_video=side_active=='dive'
    left_visible=not c.quickReject(R(LEFT-1,TOP-1,m+2,VH+2))
    if left_visible:
        online(c,t,m,ui=display)
        if not in_video:
            with region(c,LEFT,TOP,m,VH,8):footer(c,m,VH,'dive')
        framing(c,LEFT,TOP,m,VH,in_video)
    if not c.quickReject(R(start-1,TOP-1,n+2,VH+2)):
        with region(c,start,TOP,n,VH,8):
            guide_area(c,n,answer,rise,hot,press,scroll=scroll)
            if in_video:footer(c,n,VH,'english')
            if overlay:overlay(c,n,VH)
        framing(c,start,TOP,n,VH,not in_video)
    split_handle(c,LEFT+m+GAP/2,TOP,VH,resize,down)
    return start
# The first lens arrives at the real bell. The next cut replaces only its
# appearance: the drawn bell is registered in size, colour and screen position.
real=lens(
 (1722,640,360,1.502,0,0,0,960,540),
 (1744,640,360,1.515,0,0,0,960,540),
 (1778,640,360,1.518,0,0,0,960,540),
 (1795,634,359,1.54, 0,0,0,960,540),
 (1807,461+TRIM_X,295+TRIM_Y,2.466,0,0,0,960,540),
 (1820,355+TRIM_X,238+TRIM_Y,3.212,0,0,0,960,540),
 (1830,353+TRIM_X,237+TRIM_Y,3.279,0,0,0,960,540),
)
ink_lens=lens(
 (1830,970.5,274.5,3.931,0,0,0,960,540),
 (1854,972.7,275.3,3.854,0,0,0,960,540),
 (1883,974.6,276.0,3.761,0,0,0,960,540),
)
paired=lens(
 (1883,640,360,1.537,0,0,0,960,540),
 (1916,640,360,1.518,0,0,0,960,540),
 (1941,640,360,1.507,0,0,0,960,540),
 (1984,640,360,1.511,0,0,0,960,540),
 (2018,640,360,1.521,0,0,0,960,540),
 (2035,640,360,1.514,0,0,0,960,540),
 (2081,640,360,1.504,0,0,0,960,540),
 (2114,640,360,1.509,0,0,0,960,540),
 (2152,640,360,1.521,0,0,0,960,540),
)
def studying(c,t):
    with local(c):
        in_close=t>=TURN-.5
        mount(c,ink_lens(t) if in_close else real(t))
        m=divider(t)
        selected=span(t,1753,1764,1806,1814)
        drag=span(t,1761,1764,1814,1817)
        under(c,t,m,'english',answer=0,rise=stage(t,1720,1748),resize=selected,down=drag,display=1-smooth(t,1786,1802))
        if not in_close:
            if t<1758:
                pt=handmove(t,1722,1758,LIST,(897,354),(725,391),(DIVIDE,377),1.4,1.66)
            else:
                pt=(LEFT+m+GAP/2,377-8*smooth(t,1766,1814))
            pointer(c,*pt,'resize' if t>=1754 else 'arrow',1.13,drag,1-smooth(t,1797,1809))
def confirming(c,t,rail=paired,glass=False):
    with local(c):
        mount(c,rail(t))
        if glass:outer(c)
        if t<1944:
            pt=handmove(t,1883,1933,(469,558),(366,567),(149,650),TOUCH,1.2,1.56)
            on=pt[0]<113 and t>1910
            pressure=tap(t,HOLD)
            alpha=smooth(t,1883,1893)
        else:
            pt=handmove(t,1946,2010,TOUCH,(275,531),(808,640),REVEAL,1.39,1.63)
            on=pt[0]>890 or pt[0]<113
            pressure=tap(t,ANSWER)
            alpha=1-smooth(t,2022,2032)
        # The formerly active pane keeps focus until the control has responded.
        off=t>=HOLD and t<ANSWER+5
        active='dive' if off else 'match' if t>=ANSWER+5 else 'english'
        reveal=stage(t,ANSWER+4,ANSWER+20)
        if t>=2081:
            pt=screen_mouse(t)
            on=False;alpha=smooth(t,2081,2092)
        under(c,t,side_active=active,answer=reveal,press=pressure if t>1960 else 0,hot=smooth(t,1991,2008),scroll=page_scroll(t))
        pointer(c,*pt,'hand' if on else 'arrow',1.16,pressure,alpha)
def act(c,t):
    if t<1626.5:here(c,t)
    elif t<COMPARE-.5:page_menu(c,t)
    elif t<REJOIN-.5:studying(c,t)
    else:confirming(c,t)

