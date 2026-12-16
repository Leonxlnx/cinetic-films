"""Photo grid selection. Keep the saved exposure still as the day settles around it."""
from control import *
from dataclasses import dataclass

# Ten successive photographs from the same flight. Reverse chronological on
# the day grid, selected starting at its lower right. Maker plays forward.
ORDER=(105,107,108,109,112,115,117,124,125,130)
DATESHEET=tuple(reversed(ORDER))
PRESS=945
HELD=963
HITS=(HELD,991,999,1006,1012,1021,1027,1033,1041,1048)
TRAY_HIT=1088
MAKER_HIT=1154

def grid_metrics(f):
    pull=quint(f,958,1005)
    early=out(f,913,946,2.4)
    gap=lerp(11,8,pull)
    w=lerp(597-60*early,309,pull)
    ax=1594.
    ay=634.
    return ax,ay,w,gap

def cell(p,key,x,y,w,choice,alpha,first,pressed,active):
    border=w*(.065*choice+.019*pressed)
    r=.079*w*choice+.031*w*pressed
    rect=C(x,y,w,w)
    if alpha:
        p.box(*rect,0,WASH,choice*alpha)
    ww=w-2*border
    photo(p,key,*C(x,y,ww,ww),r,1,z=1+.022*pressed)
    if first:
        # Distinguish the moving version of the saved shot in the day grid.
        x0=x+ww*.5-.108*w
        y0=y-ww*.5+.108*w
        p.dot(x0,y0,.07*w,0x151820,.33)
        p.glyph('play_arrow',x0+.006*w,y0,.115*w,WHITE,1)
    if active:
        cx=x-w*.5+w*.118
        cy=y-w*.5+w*.118
        if choice<1:
            p.dot(cx,cy,w*.066,0x161b22,.32*alpha)
            p.dot(cx,cy,w*.066,WHITE,alpha,w*.0115)
        check(p,cx,cy,w*.089,choice)
    return rect

def day(p,f):
    ax,ay,w,gap=grid_metrics(f)
    active=out(f,958,975)
    press=motion_press(f,PRESS,17,13)
    # While the camera withdraws, the changing columns keep one focal point.
    for j,key in enumerate(DATESHEET):
        x=ax+(j%5-4)*(w+gap)
        y=ay+(j//5-1)*(w+gap)
        hit=HITS[9-j]
        if x+w/2 < 0:continue
        choice=out(f,hit-1,hit+12,2.8)
        cell(p,key,x,y,w,choice,active,j==9,press if j==9 else 0,active>0)
    p.tap(ax,ay,f,PRESS,17,76,WHITE,.19)
    size=out(f,992,1009)*(1-ease(f,1090,1108))
    count=sum(f>=a for a in HITS)
    y=80-8*(1-size)
    if count:
        p.glyph('close',198,y,69,INK,a=size)
        p.label(f'{count} selected',316,y,55,INK,480,0,size)
        p.glyph('more_vert',1686,y,68,INK,a=size)
    show=out(f,959,998,2.28)
    yy=lerp(1100,825,show)+310*ease(f,1091,1111)
    if show:
        p.shadow(0,yy,1920,447,95,.084,29,-2)
        p.box(0,yy,1920,447,95)
        p.box(*C(960,yy+43,117,12),6,0xc0c7d0)
        taps=[('share','Share',464,389),('add','Add to',951,414),('brush','Create',1454,418)]
        for i,(icon,title,x,w) in enumerate(taps):
            a=motion_press(f,TRAY_HIT) if i==2 else 0
            button(p,x,yy+151,title,icon,w,125,a,False,1,51)
        p.tap(1454,yy+151,f,TRAY_HIT,5,72,BLUE,.145)

def maker_sheet(p,f):
    if not 1091<=f<1177:return
    g=out(f,1091,1128,3.8)
    shut=quint(f,1159,1177)
    shade=.412*out(f,1091,1111,2.1)*(1-ease(f,1158,1175))
    p.box(0,0,1920,1080,0,0x0b141f,shade)
    z=1.187+.164*ease(f,1093,1159)+.012*sin(pi*shut)
    x=960-(374+69*g)*z
    def edge(t):return lerp(1100,181,out(t,1091,1128,3.8))-32*ease(t,1118,1161)+981*quint(t,1159,1177)
    top=edge(f)
    with p.travel(f,edge,.314,(x-130,top-125,886*z+260,1810)):
        options(p,f,x,top,886,z,1,MAKER_HIT,True,2)

def scene(p,f):
    p.clear()
    select=quint(f,1086,1124)
    # The second path to Create comes from a selected day. Frame its first
    # two choices and the New flag, exactly where the launch version puts it.
    with p.scope(960-38*select,540-15*select,1+.062*select,960,540):
        day(p,f)
    maker_sheet(p,f)

