"""The chosen photo moves from search into the viewer and out through a working handset."""
from control import *
import optics
import dawn
from handset import display, Pose

RESULTS=(107,105,112,117, 109,108,124,130)
def search_heading(p,f,a=1):
    head=a*(1-ease(f,311,320))
    p.glyph('arrow_back',188,124,83,SUB,a=head)
    p.label('balloons',308,124,73,INK,418,0,head)
    p.glyph('cast',1525,124,84,SUB,a=head)
    p.glyph('more_vert',1726,124,78,SUB,a=head)
    chip=out(f,247,268,2.4)
    h=123
    with p.scope(138,304+25*(1-chip)):
        p.box(0,-h/2,450,h,h/2,0xa9adb4,a*chip,3)
        p.label('Most recent',225,0,57,INK,480,.5,a*chip)
        p.box(485,-h/2,532,h,h/2,SKY,a*chip)
        p.glyph('check',578,0,65,ONSKY,a=a*chip)
        p.label('Best match',796,0,57,ONSKY,480,.5,a*chip)
def result_tiles(p,f):
    """The center square is one continuous window on 105. Reframe the search page around it."""
    # Height of the strip above the picture at a native plane-to-plane cut.
    yviewer=211.
    xf=371
    picked=368
    b=motion_press(f,picked,3,7)
    arrival=quint(f,305,351)
    drift=out(f,327,374,2.1)
    magnify=1+.375*arrival+.075*drift
    # Match the camera to the contents of the expanding center tile.
    z1=out(f,xf,404,2.3)*ease(f,xf,387)**.42
    z2=out(f,xf+2,403,2.6)*ease(f,xf+1,388)**.32
    # Native position of column 1 of 4.
    w=430
    y=443
    x=85
    gap=10
    xhero=x+w+gap
    cx=xhero+w*.5
    cy=y+w*.5
    # Entrance lens tracks along the first strip; it pushes just once.
    v=lerp(cy,417,arrival)-9*drift
    u=lerp(cx,960,arrival)
    with p.scope(u,v,magnify,cx,cy):
        if z2<.998:
            exit=1-ease(f,319,333)
            search_heading(p,f,exit)
            for i,k in enumerate(RESULTS):
                col=i%4
                row=i//4
                if i==1:continue
                xx=x+col*(w+gap)
                yy=y+row*(w+gap)
                # The contact sheet is physically pushed aside by the opening.
                xx+=-344*z1 if (col<1) else 344*z1 if (col>1) else 0
                yy+=190*z2 if row>0 else 0
                show=out(f,264+row*6+abs(col-2)*3,293+row*6+abs(col-2)*3)
                a=show*(1-ease(f,xf+3,393))
                if a<.002:continue
                photo(p,k,xx,yy+(1-show)*26,w,w,0,a,1+.03*(1-show))
    if z2<.99999:
        # The white plane above the photo eventually becomes its toolbar.
        p.box(0,0,1920,1080,0,WHITE,ease(f,xf,396))
    pulse=w*magnify*(1-.028*b)
    wFinal=1920.
    hFinal=1920.*dawn.H/dawn.W
    ww=lerp(pulse,wFinal,z1)
    hh=lerp(pulse,hFinal,z2)
    y0=lerp(v-pulse/2,yviewer,z2)
    if f<307:
        show=out(f,254,286)
        y0+=(1-show)*30
    else:show=1.
    photo(p,105,u-ww/2,y0,ww,hh,26*b+20*sin(pi*z1),show,1+.02*(1-show),ay=0)
    p.tap(960,v+8,f,picked,3,56,WHITE,.25*(1-z2))

def viewer(p,f):
    p.clear()
    # The search image becomes the full-size photo with the real timestamp.
    if f<405:result_tiles(p,f)
    else:
        menu=out(f,486,517,2.65)
        create=ease(f,551,569)
        back=quint(f,622,675)
        top=211-12*ease(f,397,471)-199*menu
        # The optical axis is on the photograph, offset by the right-hand menu.
        left_shift=-502*menu*(1-create)
        lens=1+(.014*ease(f,397,473)+.556*menu*(1-create)+.092*create)*(1-back)
        y0=lerp(top,-dawn.V*dawn.BASE,back)
        # A separate held exposure behind the creation sheet eliminates a tiny
        # crescent of canopy above the heading. Rejoin it at the moving horizon.
        center=lerp(101,1216,create)
        with p.scope(960+left_shift,center,lens,960,center):
            photo(p,105,0,y0,1920,1920*dawn.H/dawn.W,ay=0)
    if 378<f<509:
        a=out(f,382,409,2.8)*(1-ease(f,488,505))
        dy=-68*(1-out(f,378,404,2.3))-12*ease(f,397,471)-195*ease(f,486,503)
        heading(p,f,a,dy)
    if 486<=f<670:
        shade=(.115*out(f,486,508)+.302*ease(f,554,571))*(1-ease(f,641,662))
        p.box(0,0,1920,1080,0,0x0b141f,shade)
    if 486<=f<561:overflow(p,f)
    if 549<=f<665:
        show=out(f,549,580,3.55)
        leave=glide(f,634,665,1.67)
        z=.97+.063*ease(f,552,631)
        def edge(t):return lerp(1100,129,out(t,549,580,3.55))-35*ease(t,565,627)+1070*glide(t,634,665,1.67)
        yy=edge(f)
        with p.travel(f,edge,.315,(320,yy-107,1280,1844)):
            options(p,f,960-523*z,yy,1046,z,3,630)

def projection_clock(f):
    a=linear(f,674,858)
    t=.81*smooth(a)+.19*linear(f,675,939)
    return t

def cinematic_clip(p,f):
    # First the measured 3D result, then exactly the same projection on the Pixel.
    p.clear()
    t=projection_clock(f)
    back=quint(f,807,873)
    still=out(f,835,937,2)
    turn=sin(pi*back)
    save=motion_press(f,892,6,13)
    # Perspective return starts within the frame. The shadow reveals the depth of the glass.
    x=960+14*back-22*still+15*turn
    y=540-19*back+6*still-11*turn+7*save
    pose=Pose(
        scale=1-.354*back+.013*still-.005*save,
        x=x,y=y,
        ax=-5.4*back-3.1*turn+2.03*still+1.1*save,
        ay=-6.75*back-3.79*turn+3.45*still-1.6*save,
        az=1.22*back-.52*still+.25*turn)
    im=thumb(105) if optics.PRELIGHT else original(105)
    if back<.00001:dawn.depth(p,t,im)
    else:
        with display(p,pose,alpha=ease(f,807,828)):
            with p.scope(252.,0):
                p.c.clipRect(R(0,0,1920,1080),doAntiAlias=True)
                dawn.depth(p,t,im)
            a=out(f,830,855)*(1-ease(f,906,917))
            p.glyph('close',139,130,76,WHITE,a=a)
            collapse=quint(f,899,912)
            pale_save(p,2143,906,f,892,347-203*collapse,145,a,1-ease(f,898,904))
            # The save gesture returns quietly to the photo surface.
            response=out(f,905,914)*(1-ease(f,919,933))
            if response>.002:
                p.dot(2143,906,67*response,0xa8c7fa,response)
                p.glyph('check',2143,906,82*response,0x062e6f,0,500,response)

def scene(p,f):
    if f<675:viewer(p,f)
    else:cinematic_clip(p,f)

