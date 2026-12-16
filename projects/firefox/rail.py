"""Hover treatment follows Firefox 161's clipped launcher over the live page."""
from capture import *
def floating_strip(c,t,side):
    if side<=48.01:return
    # In Expand sidebar on hover, content keeps its original dimensions and
    # the expanded sidebar snapshot is clipped to the animating width.
    seg(c,side+1,NBAR,side+1,HEIGHT,UI,.95,.15)
    with local(c):
        clip(c,0,NBAR,side,HEIGHT-NBAR)
        browser_back(c)
        sidebar(c,OPEN_RAIL,'match',1,1,0,'notes',1,True,True)
def visit(c,t):
    v=ease(t,2368,2388,1.58,2.25)
    side=lerp(48,OPEN_RAIL,v)
    pt=handmove(t,2369,2393,(38,311),(59,336),(103,301),LOG_TAB,1.35,1.61)
    desktop(c,t,.14)
    with local(c):
        mount(c,notebook(t))
        outer(c)
        window(c,'match',0,48,1,0,'notes',smooth(t,2365,2368),tap(t,NOTES),split=True,translated=True)
        if not c.quickReject(R(LEFT-1,TOP-1,SPLIT_W+2,VH+2)):
            online(c,t,SPLIT_W)
            with region(c,LEFT,TOP,SPLIT_W,VH,8):footer(c,SPLIT_W,VH,'dive')
            framing(c,LEFT,TOP,SPLIT_W,VH,False)
        floating_strip(c,t,side)
        pointer(c,*pt,'arrow',1.01,tap(t,NOTES))
map_cam=lens(
 (2406,640,360,1.503,0,0,0,960,540),
 (2412,645,363,1.529,0,0,0,960,540),
 (2426,686,388,1.934,0,0,0,960,540),
 (2442,709,402,2.071,0,0,0,960,540),
 (2462,712,405,2.112,0,0,0,960,540),
 (2476,712,406,2.119,0,0,0,960,540),
 (2497,711,407,2.052,0,0,0,960,540),
 (2522,708,408,2.017,0,0,0,960,540),
 (2554,705,409,1.99,0,0,0,960,540),
 (2582,701,409,1.977,0,0,0,960,540),
)
# Browser content in the chart fills the width under the temporarily expanded
# sidebar. At the cut the pointer has already left the launcher.
MARGIN=48
FORM=1072
X_START=WIDTH-MARGIN-FORM
def make_page(c,w,h,paste,caret,entered,saved,pan):
    # A wider chart. Keep the note's original size and its anchor relation.
    with region(c,0,HEADER,w,h-HEADER):end=relief_chart(c,w,h-HEADER,pan)
    notebook_header(c,w,saved)
    with local(c,X_START*.475,0):sheet(c,FORM,h,paste,caret,entered)
def shot_log(c,t):
    point=insertion(FORM,HEIGHT-NBAR)
    target=(MARGIN+X_START*.475+point[0]+3,NBAR+point[1])
    pt=handmove(t,2406,2445,(234,324),(369,289),(717,427),target,1.46,1.81)
    pressed=tap(t,INSERT)
    saved=smooth(t,2522,2534)
    entered=smooth(t,2449,2454)
    paste=ease(t,PASTE,PASTE+23,1.65,2.17)
    with local(c):
        mount(c,map_cam(t))
        x,y,w,h=window(c,'notes',0,48,1,0,split='matched',translated=True)
        with region(c,x,y,w,h,7):make_page(c,w,h,paste,entered,entered,saved,stage(t,MAP,SIGN))
        mouse='text' if pt[0]>target[0]-19 and pt[1]>target[1]-22 else 'arrow'
        pointer(c,*pt,mouse,1.09,pressed,1-smooth(t,2453,2461))
def act(c,t):
    if t<MAP-.5:visit(c,t)
    elif t<SIGN-.5:shot_log(c,t)
    else:lock(c,t)

