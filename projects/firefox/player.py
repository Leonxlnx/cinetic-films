"""Below, an educational dive-film page, plus Firefox's own player controls."""
from browser import *

DEEP='#040D21'
SALT='#EBF5FD'
MINT='#89F5E9'
AQUA='#00FEFF'

@memo(1)
def wallpaper():
    # Original custom New Tab wallpaper. Keep the whole bell between the
    # left edge and search field. Soft north and south falloff leave room
    # around Firefox's own signature and controls.
    w,h=1280,624
    s,b=canvas(w*2,h*2)
    sea='#040B2D'
    b.clear(argb(sea));b.scale(2,2)
    width=785;height=width*9/16
    x=-45;y=(h-height)/2-12
    photo(b,'gulf.jpg',x,y,width,height)
    edge=x+width
    dark=rgba(sea,0)
    rect(b,0,y-1,edge+1,82,grad((0,y),(0,y+80),[sea,dark]))
    rect(b,0,y+height-80,edge+1,81,grad((0,y+height-80),(0,y+height-2),[dark,sea]))
    rect(b,225,y-1,edge-224,height+2,grad((225,0),(edge-1,0),[dark,rgba(sea,.40),sea],[0,.42,1]))
    return sk.Image.fromarray(np.asarray(s.makeImageSnapshot()),sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)
def background(c,w,h,pan=.5):
    photo(c,wallpaper(),0,0,w,h)
def new_page(c,w,h,hot=0,pressed=0,drift=.5,more=0):
    background(c,w,h,drift)
    return home_page(c,w,h,hot=hot,pressed=pressed,wall=True,more=more)

def pip_button(c,w,h,appear=1,hot=0,press=0):
    # First-use control from pipToggle.css, including the native cyan border.
    bw,bh=200,40
    x=w-18-bw
    y=.7*h-bh
    if appear<=0:return x+179,y+20
    with local(c,x,y):
        with opacity(c,appear*(.8+.2*hot),(-4,-4,bw+8,108)):
            border=2
            more=52*hot
            rect(c,0,3,bw,bh+more,'#02020A',8,.25,blur=4)
            rect(c,0,0,bw,bh+more,'#0C0C0D',8,.65+.21*hot)
            rect(c,0,0,bw,bh,'#0C0C0D',8,.87-.27*press)
            rect(c,1,1,bw-2,bh+more-2,AQUA,7,sw=border)
            icon(c,'pip',22,20,24,WHITE)
            label(c,'Pop out this video',43,20.2,15.2,WHITE,'uis')
            if hot>.01:
                with region(c,2,38,bw-4,more):
                    label(c,'More screens are more fun.',8,10,12.4,WHITE,op=hot)
                    label(c,'Play this video while you do',8,25,12.4,WHITE,op=hot)
                    label(c,'other things.',8,40,12.4,WHITE,op=hot)
    return x+179,y+20

def pip_hole(c,w,h,visible):
    if visible<=0:return
    rect(c,0,0,w,h,'#0C0C0D',op=visible)
    icon(c,'pip',w*.5,h*.5-21,84,WHITE,visible*.84)
    mid(c,'This video is playing in Picture-in-Picture mode.',w*.5,h*.5+44,15.5,WHITE,op=visible*.94)

def ptime(x,nearest=False):
    # Below uses elapsed whole seconds. Firefox's own PiP actor rounds both
    # timestamps independently to the nearest second before formatting.
    sec=(round(max(0,x)*60)+(30 if nearest else 0))//60
    return f'{sec//60}:{sec%60:02}'
def seek(c,x,y,w,position,op=1,rad=4,thick=2):
    x1=x+w*limit(position)
    seg(c,x,y,x+w,y,WHITE,thick,.40*op)
    seg(c,x,y,x1,y,WHITE,thick,.88*op)
    circ(c,x1,y,rad,WHITE,op)
def console(c,w,h,t,duration=645/60,playing=True,active=1,hot=0,press=0,tooltip=0):
    # Windows placement, unlike the mirrored Mac corner controls.
    if active<=0:return
    x,y=30,30
    for px,key in [(x,'unpip'),(w-x,'close')]:
        k=hot if px==x else 0
        center_rect(c,px,y,32,32,WHITE,8,active*(.72+.2*k-.15*press*k))
        icon(c,key,px,y,20,'#181820',.93*active)
    if tooltip>0:
        rect(c,10,50,91,28,'#060408',7,.91*tooltip*active)
        mid(c,'Back to tab',55.5,64,13.4,WHITE,op=active*tooltip)
    rect(c,0,h-106,w,106,grad((0,h-106),(0,h),[rgba('#090913',0),'#03040A']),op=active*.80)
    cy=h-32
    seek(c,25,h-65,w-50,t/duration,active,5.75,4)
    if w>405:
        label(c,ptime(t,True)+' / '+ptime(duration,True),25,cy,14,WHITE,op=active)
    icon(c,'pause' if playing else 'play',w*.5-(28 if w>580 else 18),cy,20,WHITE,active*.87)
    for dx,s in ((-40,'rewind'),(40,'ffwd')):
        icon(c,s,w*.5-(28 if w>580 else 18)+dx,cy,20,WHITE,active*.86)
    right=w-33
    icon(c,'full',right,cy,20,WHITE,active*.90)
    icon(c,'cc',right-40,cy,20,WHITE,active*.63)
    if w>=500:
        icon(c,'speed',right-80,cy,20,WHITE,active*.82)
        right-=40
    if w>=584:
        seek(c,right-142,cy,60,.68,active*.82,4.6,2.1)
        right-=72
    icon(c,'sound',right-80,cy,21,WHITE,active*.88)

def movie(c,img,w,h,framing=(.5,.5),zoom=1,overlay=None):
    if isinstance(img,tuple):
        a,b,t=img
        photo(c,a,0,0,w,h,anchor=framing,zoom=zoom)
        if b is not None and t>0:photo(c,b,0,0,w,h,anchor=framing,zoom=zoom,op=t)
    else:photo(c,img,0,0,w,h,anchor=framing,zoom=zoom)
    if overlay:overlay(c,w,h)

def float_window(c,img,x,y,w,t=6.0,ui=1,hot=0,press=0,tooltip=0,lift=1,op=1,zoom=1,focus=(.5,.5),angle=0,tilt=0,shadow_amt=1,height=0,playing=True,buttons=1):
    if w<10 or op<=0:return
    h=height or w*9/16
    with local(c):
        pose(c,(w/2,h/2),(x+w/2,y+h/2),1,angle,tilt)
        r=lerp(2,13,lift)
        shadow(c,0,0,w,h,r,.51*op*shadow_amt,DEEP,.8+lift*.36)
        with opacity(c,op,(-1,-1,w+2,h+2)):
            with region(c,0,0,w,h,r):
                movie(c,img,w,h,focus,zoom)
                console(c,w,h,t,active=ui*buttons,hot=hot,press=press,tooltip=tooltip,playing=playing)
            rect(c,.4,.4,w-.8,h-.8,'#D6E4FC',r,.31,.8)

def below(c,img,w,h,caption_op=1,t=3,appear=0,hot=0,pressed=0,hole=0,compact=0,ui=1,paused=False,focus=(.18,.36),zoom=1):
    # On a narrow pane the page prioritizes the subject and collapses the masthead.
    if hole<1:
        movie(c,img,w,h,focus,zoom)
        header=(62 if not compact else 47)
        rect(c,0,0,w,header*1.6,grad((0,0),(0,header*1.6),[rgba('#000416',.51),rgba('#000416',0)]),op=ui)
        x=35 if not compact else 24
        emblem(c,'dive',x+13,header/2+5,28,op=ui,light=True)
        web(c,'Below',x+33,header/2+5,22,WHITE,510,op=ui)
        if not compact:
            caption(c,'Dive films',w-219,header/2+5,14.2,WHITE,.5,ui)
            caption(c,'Atlas',w-123,header/2+5,14.2,WHITE,.5,.75*ui)
            caption(c,'About',w-59,header/2+5,14.2,WHITE,.5,.75*ui)
        else:
            caption(c,'Dive films',w-32,header/2+5,14.1,WHITE,1,.91*ui)
        if caption_op>0:
            anchor=w*.685
            web(c,'Name this jelly',anchor,h*.415,43.5,WHITE,460,.5,-.027,caption_op)
            caption(c,'Marianas    /    3,700 m',anchor,h*.415+50,18.3,'#BEEAEF',.5,.94*caption_op)
        if ui>0:
            rect(c,0,h-100,w,101,grad((0,h-100),(0,h),[rgba('#010518',0),rgba('#010518',.91)]),op=.89*ui)
            cy=h-(46 if compact else 33)
            icon(c,'play' if paused else 'pause',x+7,cy,17,WHITE,.96*ui)
            label(c,ptime(t),x+27,cy+.15,13,WHITE,op=.91*ui)
            seek(c,x+76,cy,w-2*x-145,t/11,ui,3.8,2.2)
            icon(c,'sound',w-x-38,cy,18,WHITE,.94*ui)
            icon(c,'full',w-x,cy,16,WHITE,.91*ui)
        if appear>0:pip_button(c,w,h,appear,hot,pressed)
    if hole>0:pip_hole(c,w,h,hole)

