"""A short look at the real Screenshot choices as the control opens."""
from capture import *
PANEL=2155
CORNER=2181
toward_menu=lens(
 (2155,*tool(2155)),
 (2158,1012,49,5.189,-.32,-3.0,-11.9,959,547),
 (2164,1080,78,4.796,-.22,-1.3,-7.3,961,548),
 (2171,1104,89,4.634,-.10,.03,-5.7,962,542),
 (2181,1111,91,4.591,-.04,.91,-4.8,962,540))
def options(c,level):
    # screenshots-buttons.css, moz-button-group, Nova light appearance.
    top=TOP-8
    width=225
    height=93
    x=RIGHT+SPLIT_W-10-width
    if level<.001:return
    with local(c,x,top-5*(1-level)):
        with opacity(c,level,(-40,-20,width+80,height+70)):
            shadow(c,0,0,width,height,24,.24,'#0C0420',.63)
            rect(c,0,0,width,height,WHITE,24)
            for i,(tag,ico) in enumerate((('Save visible','visible'),('Save full page','fullpage'))):
                start=12+i*97
                bw=104 if i else 90
                cx=start+bw/2
                fg=WHITE if i else TEXT
                rect(c,start,12,bw,69,'#764EDD' if i else COND,24)
                icon(c,'/screenshots/menu-'+ico+'.svg',cx,35,46,fg)
                mid(c,tag,cx,66,13.2,fg,family='uis')
def pointing(t):
    return handmove(t,2157,2179,SCREEN,(976,117),(996,166),(1176,157),1.09,1.3)
def choices(c,t):
    desktop(c,t,.14)
    v=smooth(t,PANEL,2161)
    # Travel beneath the two controls. The crosshair meets its next lens
    # at (1266,848) before travelling back into the corner of the article.
    point=pointing(t)
    def shade(g,w,h):
        if v<=0:return
        rect(g,0,0,w,h,'#000000',op=.54*v)
        if point[1]>=TOP:
            rect(g,0,0,w,VH-70,WHITE,1,.20)
            rect(g,1,1,w-2,VH-72,WHITE,1,.40,2,dashes=[5.7,5.7])
    with local(c):
        mount(c,toward_menu(t));outer(c)
        with plane(c,10.2*(1-smooth(t,2155,2170)),.4) as p:
            under(p,t,side_active='match',answer=1,scroll=MOVE_PAGE,overlay=shade)
        with region(c,0,0,WIDTH,50):
            chrome_bg(c,WIDTH,HEIGHT,48,0)
            bar(c,WIDTH,'match',0,1,48,'screen',1-smooth(t,2158,2167),tap(t,TOOL),True)
        options(c,v)
        pointer(c,*point,'cross' if point[1]>=TOP else 'arrow',1.09,tap(t,TOOL))
def act(c,t):
    if t<PANEL:tool_beat(c,t)
    elif t<CORNER-.5:choices(c,t)
    else:pick(c,t,CORNER)

