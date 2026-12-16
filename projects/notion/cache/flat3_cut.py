"""Creative timeline. Beat zero is the first clean attack of Coffee or Tea."""
from finale import *
import calendar_ui
from calendar_ui import ui

BPM=105.
BEAT=60./BPM
FIRST=.14
FPS=60
LENGTH=47.5
FRAMES=round(FPS*LENGTH)
def beat(sec):return (sec-FIRST)/BEAT
def sec(b):return FIRST+b*BEAT
def number(b):return round(sec(b)*FPS)

def film(s,b):
    if b<6:setup(s,b)
    elif b<12:wind(s,b)
    elif b<16:conflict(s,b)
    elif calendar_ui.turning(b):turn_controller(s,b)
    elif b<38:raise ValueError('These beats use the vector pass')
    elif b<42.68:return_to_desk(s,b)
    elif b<52:change_time(s,b)
    elif b<69:chase(s,b)
    else:signoff(s,b)

def turn_controller(s,b):
    # An editorial page turn, with the real control still under the cursor.
    # Both UI surfaces are rendered from the registered vector endpoints.
    hand=calendar_ui.LIFT
    desk=calendar_ui.OPEN
    turn=curve(b,hand,desk,.195,.825)
    motion=sin(pi*turn)
    s.cam(0.,0.,0.,span=1920.,focus=0.,aperture=.21,focal=2.12,
          sun=(-.33,.24),background=W,coverage=1.35)
    def display(draw,beat):
        def plate(c):
            c.clear(0xffffffff);draw(c,beat,beat)
        return s.plate(('surface',beat),1920.,1080.,plate,s.w/1920.)
    target=display(calendar_ui.page,desk)
    s.card(target,w=1920.,h=1080.,cast=False,lit=.68*motion)
    incoming=display(calendar_ui.drag,hand)
    front=4.
    scale=1.-front/(1920.*2.12)
    leaf(s,incoming,turn,z=front,w=1920.*scale,h=1080.*scale,lit=.94*motion,skew=.41)

def ui_plate(s,b,latch):
    # Draw once into native premultiplied memory. The camera, all dates and
    # pointer contacts remain vector paths at the final gate resolution.
    if not hasattr(s,'ui_buffer'):
        rgba=np.empty((s.h,s.w,4),dtype='u1')
        info=sk.ImageInfo.MakeN32Premul(s.w,s.h)
        surf=sk.Surface.MakeRasterDirect(info,rgba)
        if not surf:raise RuntimeError('Cannot create the native UI buffer.')
        channels=cv.COLOR_BGRA2RGB if info.colorType()==sk.ColorType.kBGRA_8888_ColorType else cv.COLOR_RGBA2RGB
        s.ui_buffer=(surf,rgba,channels)
    surf,rgba,channels=s.ui_buffer
    c=surf.getCanvas()
    c.clear(0xffffffff);c.save();c.scale(s.w/1920,s.w/1920)
    try:
        if latch<calendar_ui.page_edge():calendar_ui.drag(c,b,latch)
        else:calendar_ui.page(c,b,latch)
    finally:c.restoreToCount(1)
    return rgba
def ui_image(s,b,latch):
    return cv.cvtColor(ui_plate(s,b,latch),s.ui_buffer[2])

# Symmetric subpixel offsets. The exposure remains centered on the source frame.
AA={
    1:((0.,0.),),
    2:((-.226,-.173),(.226,.173)),
    3:((-.325,-.162),(.29,-.22),(.035,.382)),
    4:((-.32,.11),(.14,.34),(.32,-.11),(-.14,-.34)),
    5:((-.34,.156),(.14,.36),(0.,0.),(.34,-.156),(-.14,-.36)),
    6:((-.35,-.19),(.17,.37),(.16,-.28),(-.16,.28),(-.17,-.37),(.35,.19)),
    8:((.061,-.19),(-.058,.19),(.313,.062),(-.19,-.312),
       (-.31,.313),(-.44,-.062),(.19,.438),(.438,-.439))
}
def shutter(b):
    if calendar_ui.turning(b):return 8 if 32.44<=b<33.33 else 4
    if 16<=b<38:
        if 29.01<=b<29.79:return 4
        if calendar_ui.MODE=='manage' and 29.79<=b<32.45:return 3
        if any(a<=b<z for a,z in [(19.12,20.53),(23.05,24.21),(26.42,28.01),(29.,29.39),(30.79,31.89),(36.08,37.88)]):
            return 3
        if any(a<=b<z for a,z in [(18.96,20.68),(22.91,25.27),(25.42,29.52),(29.67,30.43),(30.69,33.34),(35.97,37.95)]):
            return 2
        return 1
    if 5.38<=b<6.56 or 68.11<=b<68.61:
        return 8
    if any(a<=b<z for a,z in [(-.095,1.37),(1.6,2.4),(5.16,6.99),(10.94,12.53),
            (38.,38.54),(41.1,42.),(43.86,44.22),(45.83,46.84),(47.22,48.09),
            (50.39,51.58),(67.73,68.85),(74.02,75.44)]):
        return 6
    if any(a<=b<z for a,z in [(-1.,3.54),(4.94,7.53),(10.65,13.18),(14.81,15.77),
            (38.,39.77),(40.56,42.57),(42.79,44.16),(44.67,49.12),(49.99,76.4)]):
        return 4
    return 2

def exposure(s,t,fps=60,samples=1):
    b=beat(t)
    samples=samples or shutter(b)
    if samples not in AA:raise ValueError('Use 0–6 or 8 exposures.')
    step=(.14 if 29.<=b<29.84 else .42)/(fps*BEAT)
    u=[(j+.5)/samples-.5 for j in range(samples)]
    if 16<=b<38 and not calendar_ui.turning(b):
        if samples==1:return ui_image(s,b,b)
        combined=cv.add(ui_plate(s,b+step*u[0],b),0,dtype=cv.CV_16U)
        for k in u[1:]:
            cv.add(combined,ui_plate(s,b+step*k,b),combined,dtype=cv.CV_16U)
        average=cv.convertScaleAbs(combined,alpha=1./samples)
        return cv.cvtColor(average,s.ui_buffer[2])
    for j,k in enumerate(u):
        s.start()
        p=b+step*k
        for edge in [6.,12.,16.,calendar_ui.LIFT,calendar_ui.OPEN,38.,42.68,52.,69.]:
            if b<edge<=p:p=edge-.0001
            if p<edge<=b:p=edge
        film(s,p)
        s.expose(1./samples,clear=(j==0),jitter=AA[samples][j])
    return s.read()

