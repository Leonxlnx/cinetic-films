"""One final action. Replay the selection boundaries inside the anchored note."""
from rail import *
SIGN_CHORD=SIGN
ARRIVAL=PASTE+14
route_cam=lens(
 (2406,640,360,1.503,0,0,0,960,540),
 (2412,645,363,1.529,0,0,0,960,540),
 (2426,686,388,1.934,0,0,0,960,540),
 (2442,709,402,2.071,0,0,0,960,540),
 (2462,712,405,2.112,0,0,0,960,540),
 (2476,712,406,2.119,0,0,0,960,540),
 (2497,711,407,2.052,0,0,0,960,540),
 (2522,708,408,2.017,0,0,0,960,540),
 (2554,705,409,1.990,0,0,0,960,540),
 (2582,701,409,1.977,0,0,0,960,540),
 (2616,697,410,1.966,0,0,0,960,540))
def transfer(t):
    # The same two coordinates of the Firefox selection, 4.5 times faster.
    u=lerp(DRAG,RELEASE,stage(t,PASTE,ARRIVAL))
    x,y,w,h=region_drag(u)[1]
    return w/SHOT_BOX[-2],h/SHOT_BOX[-1]
@memo(7)
def reduced(square):
    a=np.asarray(capture_bitmap())
    view=cv2.resize(a,(square,square),interpolation=cv2.INTER_AREA)
    return sk.Image.fromarray(view,sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)
def add_photo(c,d,t,sx,sy,grow):
    reach_x=d*sx;reach_y=d*sy
    if min(reach_x,reach_y)<.25:return
    if grow:
        # Resize the actual square, preserving all four edges of the crop.
        q=math.sqrt(reach_x*reach_y)
        reach_x=reach_y=q
    else:q=d
    selected=1-smooth(t,2494,2504)
    # No substitute graphic. The actual, full-resolution selected region.
    with region(c,0,0,reach_x,reach_y,2.6):
        wanted=q*scale_at(c,0,0)
        size=next((x for x in (24,48,96,192,384,576) if x>=wanted),None)
        photo(c,reduced(size) if size else capture_bitmap(),0,0,q,q)
    rect(c,0,0,reach_x,reach_y,tint('#D9D7CC',GRASS,selected),2.6,sw=.73+.58*selected)
    if selected>0:
        circ(c,reach_x,reach_y,4.1,GRASS,selected)
        circ(c,reach_x,reach_y,2.8,WHITE,selected)
def shape(w,h,t,fixed=False):
    a,b=transfer(t)
    x,_,d,tall=shape_note(w,h,1 if fixed else b)
    # Keep the tip of the note level with the endpoint of the whole dive.
    # Even the gentle zoom on the chart changes its position slightly.
    _,_,_,points=chart_projection(WIDTH-MARGIN,h-HEADER,stage(t,MAP,SIGN_CHORD))
    center=HEADER+points[-1][1]
    return x,center-tall/2,d,tall
def insertion_target(w,h,fixed=False):
    x,y,_,_=shape(w,h,0,fixed)
    return x+22,y+80
def app_note(c,w,h,t,fixed=False,grow=False):
    sx,sy=transfer(t)
    x,y,d,tall=shape(w,h,t,fixed)
    total=d+44
    anchor=y+tall/2
    entered=smooth(t,2449,2454)
    leave=1-smooth(t,2474,2476)
    saved=smooth(t,2494,2505)
    shadow(c,x,y,total,tall,12,.26,'#002934',.74)
    flap=poly([(x+3,anchor-12),(x-10,anchor),(x+3,anchor+12)],True)
    draw(c,flap,LINEN)
    with local(c,x,y):
        rect(c,0,0,total,tall,LINEN,12)
        with region(c,0,0,total,tall,12):
            web(c,'Dive log',22,34,20.8,PENCIL,480)
            caption(c,'24 April 2016',134,34,13.2,INK2)
            if entered<1:caption(c,'Add a note…',22,80,15,INK2,op=1-entered)
            seg(c,22,70,22,90,GRASS,1.6,leave*entered)
            if sy>0:
                with local(c,22,69):add_photo(c,d,t,sx,sy,grow)
            if saved>0:
                z=total-118
                draw(c,poly([(z,34),(z+3.4,37.5),(z+10.9,29.8)]),GRASS,1.8,saved)
                caption(c,'Saved',z+16,34,13.2,GRASS,op=saved)
            for k in (-1,0,1):circ(c,total-32+k*5,34,1.2,PENCIL)
def document(c,w,h,t,fixed=False,grow=False):
    trace=ease(t,2432,ARRIVAL,1.18,1.37)
    with region(c,0,HEADER,w,h-HEADER):relief_chart(c,w,h-HEADER,stage(t,MAP,SIGN_CHORD),trace)
    notebook_header(c,w)
    with local(c,X_START*.475,0):app_note(c,FORM,h,t,fixed,grow)
def folio(c,t,fixed=False,grow=False):
    if t<MAP-.5:return visit(c,t)
    if t>=SIGN_CHORD-.5:return lock(c,t)
    point=insertion_target(FORM,HEIGHT-NBAR,fixed)
    target=(MARGIN+X_START*.475+point[0]+3,NBAR+point[1])
    pt=handmove(t,2406,2445,(234,324),(369,289),(717,427),target,1.46,1.81)
    pressed=tap(t,INSERT)
    with local(c):
        mount(c,route_cam(t))
        x,y,w,h=window(c,'notes',0,48,1,0,split='matched',translated=True)
        with region(c,x,y,w,h,7):document(c,w,h,t,fixed,grow)
        mouse='text' if pt[0]>target[0]-19 and pt[1]>target[1]-22 else 'arrow'
        pointer(c,*pt,mouse,1.09,pressed,1-smooth(t,2453,2461))
def clip_quick(c,t):folio(c,t)
def scale_quick(c,t):folio(c,t,grow=True)
def place_quick(c,t):folio(c,t,fixed=True)
act=scale_quick

