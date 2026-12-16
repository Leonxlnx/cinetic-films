"""From Firefox Home, a single shortcut takes us to the Marianas."""
from camera import *
FIRST_CLICK=83
MATCH=88
LAUNCH=110
ANGLE=218
FISH_VIEW=298
home_lens=lens(
    # A real New Tab signature at the first key. Keep it and the URL field
    # intact as the camera moves sideways far enough to find the red bell.
    ( 0,640,349,2.492,  0,0,0,960,540),
    ( 9,622,359,2.248,  0,0,0,960,540),
    (26,550,392,1.932, -.16,.39,-.47,959,537),
    (43,539,404,1.858, -.04,.11,-.18,955,536),
    (65,540,405,1.839,   0,0,0,953,538),
    (83,542,404,1.849,   0,0,0,953,538),
    (88,543,404,1.854,   0,0,0,953,538),
)
GO_FILMS=(655.7,469.2)
def first(c,t):
    with local(c):
        mount(c,home_lens(t))
        x,y,w,h=content_box()
        xy=handmove(t,6,66,(923,535),(922,642),(733,596),GO_FILMS,1.19,1.87)
        on=(602.5<=xy[0]<=677.5 and 415<xy[1]<=518)
        pressed=tap(t,FIRST_CLICK,d=3.5)
        with region(c,x,y,w,h):
            new_page(c,w,h,arrive(t,52,58,1.9),pressed,more=arrive(t,55,61,1.9))
        pointer(c,*xy,'hand' if on else 'arrow',1.045,pressed,smooth(t,8,19))
# A graphic cut between two genuine representations of Below’s favicon.
# Its centre stays exactly where the eye left the shortcut.
favicon=lens(
    ( 88,27,23,4.054,    0,0,0,1133,629.7),
    ( 91,27,23,3.966,  -.68,-1.7,-2.5,1021,562),
    ( 98,27,23,3.416, -1.62,-4.7,-5.7,461,334),
    (105,27,23,3.104, -1.26,-3.9,-4.8,291,252),
    (110,27,23,2.986,  -.72,-3.6,-4.4,231,213),
)
def insert(c,t):
    desktop(c,t,.14)
    with local(c):
        mount(c,favicon(t))
        outer(c)
        x,y,w,h=window(c,'dive')
        with region(c,x,y,w,h,6):
            below(c,stream(611),w,h,caption_op=0,t=0,ui=smooth(t,93,100),focus=(.06,.08))
challenge=lens(
    (110,640,360,1.522,   0,0,0,960,540),
    (136,640,360,1.506,   0,0,0,960,540),
    (166,640,360,1.505,   0,0,0,960,540),
    (207,640,360,1.516,   0,0,0,960,540),
    (219,640,360,1.530,   0,0,0,960,540),
)
def dive(c,t):
    with local(c):
        mount(c,challenge(t))
        x,y,w,h=window(c,'dive')
        with region(c,x,y,w,h):
            below(c,video(t),w,h,caption_op=arrive(t,110,120),t=source_time(t),ui=1,focus=(.06,lerp(.08,.99,smooth(t,145,218))))
def radial_view(c,t):
    # A full-bleed observation. Keep the unaltered recording and actual
    # progress control in the same shot, including its second counter.
    u=stage(t,ANGLE,FISH_VIEW)
    img=video(t)
    mag=1.84-.164*u
    photo(c,img,0,0,W,H,(.064+.019*u,.59+.208*u),mag)
    op=1-smooth(t,236,255)
    if op>0:
        rect(c,0,H-140,W,140,grad((0,H-140),(0,H),[rgba('#030521',0),'#020319']),op=.77*op)
        k=1.7
        icon(c,'pause',68,1017,17*k,WHITE,op)
        label(c,ptime(source_time(t)),102,1018,13*k,WHITE,op=op)
        seek(c,196,1017,1501,source_time(t)/11,op,6.6,3.3)
        icon(c,'sound',1777,1017,18*k,WHITE,op)
        icon(c,'full',1845,1017,17*k,WHITE,op)
def act(c,t):
    if t<MATCH-.5:first(c,t)
    elif t<LAUNCH-.5:insert(c,t)
    elif t<ANGLE-.5:dive(c,t)
    else:radial_view(c,t)

