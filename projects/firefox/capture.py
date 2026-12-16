"""Movement IV. An actual Firefox Screenshots selection, an anchored note and signature."""
from record import *
TOOL=2152
PIVOT=2158
DRAG=2202
RELEASE=2265
COPY=2361
GO_NOTES=2367
NOTES=2398
MAP=2406
INSERT=2450
PASTE=2475
SIGN=2616

# From Copy's symbol into the notebook favicon. The cursor moves by the same
# distance in both coordinate systems, keeping the operation easy to follow.
px,py=position_shot(SPLIT_W,VH,SHOT_BOX)
CMD=(RIGHT+px+65,TOP+py+20)
MOUSE_COPY=(CMD[0]+13,CMD[1]+7)
GRAB=(RIGHT+SHOT_BOX[0],TOP+SHOT_BOX[1])
DONE=(GRAB[0]+SHOT_BOX[2],GRAB[1]+SHOT_BOX[3])
RING=(25,304)
LOG_TAB=(114,305)
OPEN_RAIL=208
NOTE_PT=(OPEN_RAIL+insertion(WIDTH-OPEN_RAIL,HEIGHT-NBAR)[0]+3,NBAR+insertion(WIDTH-OPEN_RAIL,HEIGHT-NBAR)[1])

# A short insert through the browser's real camera action.
tool=lens(
 (2114,966,48,3.763,-.19,-1.7,-8.4,915,548),
 (2124,988,44,4.511,-.52,-2.5,-11.2,937,551),
 (2144,999,44,5.156,-.40,-2.9,-12.1,955,548),
 (2158,1000,44,5.266,-.35,-3.1,-12.4,959,547),
)
# Follow the crosshair. The camera travels away precisely as its selected area expands.
# Before the drag this lens sees only the top-left corner of the inspected page.
drag=lens(
 (2158,703,58,6.352,0,0,0,960,540),
 (2173,699,63,6.233,0,0,0,959,540),
 (2190,700,66,6.173,0,0,0,958,540),
 (2203,703,70,6.117,0,0,0,958,540),
 (2213,741,108,4.282,0,0,0,958,540),
 (2226,856,246,2.483,0,0,0,959,538),
 (2244,960,363,1.623,0,0,0,960,537),
 (2258,968,372,1.534,0,0,0,960,540),
 (2278,970,373,1.524,0,0,0,960,540),
 (2287,986,423,1.723,-.03,.22,-.48,960,541),
 (2300,1020,589,2.639,-.51,2.6,-5.7,924,519),
 (2314,1035,605,3.063,-.24,2.8,-7.8,898,487),
 (2340,1038,607,3.133,.02,1.8,-9.6,899,481),
 (2367,1039,609,3.179,.04,.8,-9.9,898,478),
)
def tool_beat(c,t):
    desktop(c,t,.14)
    with local(c):
        mount(c,tool(t));outer(c)
        press=tap(t,TOOL)
        with plane(c,10.2,.39) as p:
            under(p,t,side_active='match',answer=1,scroll=page_scroll(t))
        with region(c,0,0,WIDTH,50):
            chrome_bg(c,WIDTH,HEIGHT,48,0)
            bar(c,WIDTH,'match',0,1,48,'screen',smooth(t,2135,2144),press,True)
        pointer(c,*screen_mouse(t),'arrow',1.033,press)
def region_drag(t,cross_start=PIVOT):
    if t<DRAG:
        if cross_start==PIVOT:
            pt=handmove(t,PIVOT,2192,(813,65),(792,118),(681,88),GRAB,1.25,1.85)
        else:
            pt=handmove(t,cross_start,2198,(749,114),(728,122),(686,76),GRAB,1.24,1.63)
        return pt,(0,0,0,0),'cross',tap(t,DRAG),0
    if t<RELEASE:
        x,y=handmove(t,DRAG,RELEASE,GRAB,(793,217),(1197,569),DONE,1.05,1.59)
        w,h=max(0,x-GRAB[0]),max(0,y-GRAB[1])
        pt=(GRAB[0]+w,GRAB[1]+h)
        return pt,(*SHOT_BOX[:2],w,h),'cross',1,0
    pos=handmove(t,2270,2326,DONE,(1227,686),(1139,690),MOUSE_COPY,1.46,1.63)
    hot=smooth(t,2303,2312)
    return pos,SHOT_BOX,'hand' if hot>.35 else 'arrow',tap(t,COPY),hot
def inspect_overlay(c,t,w,h,box):
    if t<DRAG+2:
        rect(c,0,0,w,h,'#000000',op=.54)
        # Native pointer hit on the outer edge of the article. Its preview
        # and full-page controls are outside this camera's field of view.
        rect(c,0,0,w,VH-70,WHITE,1,.20)
        rect(c,1,1,w-2,VH-72,WHITE,1,.40,2,dashes=[5.7,5.7])
    else:
        screenshot(c,w,h,box,released=0,readout=region_drag(round(t))[1][-2:])
def pick(c,t,cross_start=PIVOT):
    pt,box,mouse,press,hot=region_drag(t,cross_start)
    desktop(c,t,.14)
    with local(c):
        mount(c,drag(t))
        # Foreground UI stays crisp across a rack of focus away from the page.
        density=smooth(t,2281,2309)
        softened=span(t,2213,2245,2284,2304)
        with plane(c,0,.36) as p:
            # First the neighbouring frozen player, then the active capture.
            with plane(p,7.3*softened,.48) as b:
                with local(b):
                    outer(b)
                    window(b,'match',0,48,1,0,split=True,translated=True)
                    if not b.quickReject(R(LEFT,TOP,SPLIT_W,VH)):
                        online(b,t,SPLIT_W)
                        with region(b,LEFT,TOP,SPLIT_W,VH,8):footer(b,SPLIT_W,VH,'dive')
                        framing(b,LEFT,TOP,SPLIT_W,VH,False)
            with region(p,RIGHT,TOP,SPLIT_W,VH,8):
                guide_area(p,SPLIT_W,1,1,scroll=MOVE_PAGE)
                inspect_overlay(p,t,SPLIT_W,VH,box)
            framing(p,RIGHT,TOP,SPLIT_W,VH,True)
        if t>=RELEASE:
            with local(c,RIGHT,TOP):
                shot_commands(c,SPLIT_W,VH,box,smooth(t,RELEASE-.5,RELEASE+4),hot,press)
        size=lerp(.805,1.18,smooth(t,cross_start,2199))
        pointer(c,*pt,mouse,1.02 if mouse!='cross' else size,press)
# Match the notebook favicon to the small Copy symbol. A hover opens the sidebar.
notebook=lens(
 (2367,25,304,3.226,.04,.8,-9.9,983,667),
 (2372,25,304,3.531,.04,1.1,-7.2,870,610),
 (2384,25,304,4.516,-.02,1.7,1.2,581,533),
 (2399,25,304,4.272,-.09,2.1,3.4,537,543),
 (2407,25,304,4.211,-.11,2.2,3.9,532,544),
)
def return_tab(c,t):
    v=ease(t,2367,2389,1.89,2.12)
    side=lerp(48,OPEN_RAIL,v)
    shift=side-48
    pt=handmove(t,2369,2393,(38,311),(59,336),(103,301),LOG_TAB,1.35,1.61)
    desktop(c,t,.14)
    with local(c):
        mount(c,notebook(t))
        outer(c)
        window(c,'match',0,side,1,0,'notes',smooth(t,2366,2371),tap(t,NOTES),split=True,translated=True)
        if not c.quickReject(R(LEFT+shift-1,TOP-1,SPLIT_W,VH)):
            with local(c,shift,0):
                m=SPLIT_W-shift/2
                online(c,t,m)
                with region(c,LEFT,TOP,m,VH,8):footer(c,m,VH,'dive')
                framing(c,LEFT,TOP,m,VH,False)
        pointer(c,*pt,'arrow',1.01,tap(t,NOTES))

locality=lens(
 (2406,640,360,1.506,0,0,0,960,540),
 (2412,647,365,1.543,0,0,0,960,540),
 (2426,730,380,1.928,0,0,0,960,540),
 (2442,772,396,2.076,0,0,0,960,540),
 (2462,781,397,2.115,0,0,0,960,540),
 (2476,783,399,2.127,0,0,0,960,540),
 (2497,777,405,2.072,0,0,0,960,540),
 (2522,774,407,2.034,0,0,0,960,540),
 (2554,771,408,2.012,0,0,0,960,540),
 (2582,769,409,1.997,0,0,0,960,540),
)
def journal_beat(c,t):
    pt=handmove(t,2406,2445,LOG_TAB,(306,226),(763,437),NOTE_PT,1.46,1.81)
    pressed=tap(t,INSERT)
    saved=smooth(t,2522,2534)
    entered=smooth(t,2449,2454)
    paste=ease(t,PASTE,PASTE+23,1.65,2.17)
    with local(c):
        mount(c,locality(t))
        x,y,w,h=window(c,'notes',0,OPEN_RAIL,1,0,split='matched',translated=True)
        with region(c,x,y,w,h,7):journal_page(c,w,h,paste,entered,entered,saved,stage(t,MAP,SIGN))
        mouse='text' if pt[0]>NOTE_PT[0]-19 and pt[1]>NOTE_PT[1]-22 else 'arrow'
        pointer(c,*pt,mouse,1.09,pressed,1-smooth(t,2453,2461))
def lock(c,t):
    # A quiet, uncropped print of Mozilla's own horizontal signature.
    u=(t-SIGN)/(2700-SIGN)
    rect(c,-2,-2,W+4,H+4,CREAM)
    icon(c,'brand',960,540,98.5+5.6*arrive(u,0,.62,3)+7.1*u)
def act(c,t):
    if t<PIVOT-.5:tool_beat(c,t)
    elif t<GO_NOTES-.5:pick(c,t)
    elif t<MAP-.5:return_tab(c,t)
    elif t<SIGN-.5:journal_beat(c,t)
    else:lock(c,t)

