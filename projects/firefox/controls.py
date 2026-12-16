"""Firefox UI states from the public 161.0 release package and SUMO measurements."""
from browser import *

THEME='#714BDD'
FOCUS='#754CDA'
TEXT='#20123A'
COND='#EFECF6'
BORDER='#D6D1DF'
def button(c,x,y,w,labeltext,accent=False,hot=0,pressed=0,icon_name='',op=1,h=32):
    fill=tint(THEME if accent else COND,'#352057' if accent else '#C6BFD7',.18*hot+.21*pressed)
    fg=WHITE if accent else TEXT
    rect(c,x,y,w,h,fill,h/2,op)
    cx=x+w/2;cy=y+h/2
    if icon_name:
        icon(c,icon_name,x+17,cy,16,fg,op)
        cx+=9
    if labeltext:mid(c,labeltext,cx,cy,13.3,fg,family='uis',op=op)
def translator(c,x=928,y=43,op=1,hot=0,pressed=0,loading=0):
    # The panel is anchored to the translation action in the address bar.
    width=344;height=252
    if op<=0:return
    with local(c,x,y+7*(1-op),.975+.025*op):
        c.translate(-width+30,0)
        with opacity(c,op,(-37,-31,width+74,height+74)):
            shadow(c,0,0,width,height,13,.18,s=.67)
            rect(c,0,0,width,height,WHITE,13)
            rect(c,.4,.4,width-.8,height-.8,BORDER,13,sw=.8)
            mid(c,'Translate this page?',width*.5,22,14.2,TEXT,family='uis')
            icon(c,'settings',width-23,22,16,TEXT)
            seg(c,0,43,width,43,BORDER,.8)
            for i,(tag,value) in enumerate([('Translate from','French'),('Translate to','English')]):
                py=61+i*63
                label(c,tag,16,py,13.2,TEXT)
                rect(c,16,py+14,width-32,32,WHITE,7.8)
                rect(c,16.5,py+14.5,width-33,31,'#ACA5BC',7.4,sw=1)
                label(c,value,28,py+30,13.6,TEXT)
                chevron(c,width-32,py+30.3,size=4.4,col=TEXT)
            seg(c,0,192,width,192,BORDER,.8)
            button(c,width-187,206,77,'Cancel')
            button(c,width-102,206,86,'Translate' if not loading else 'Please wait…',True,hot,pressed)
    return x-29,y+222

def popup(c,x,y,entries,width=254,focus='',open=1,hot=0,clicked=0):
    step=30
    height=12+sum((9 if e=='' else step) for e in entries)
    if open<=0:return
    with local(c,x,y+4*(1-open),.982+.018*open):
        with opacity(c,open,(-32,-22,width+65,height+77)):
            shadow(c,0,0,width,height,11,.24,s=.72)
            rect(c,0,0,width,height,'#FEFDFF',11)
            rect(c,.5,.5,width-1,height-1,BORDER,10.5,sw=.9)
            ty=6
            for value in entries:
                if value=='':
                    seg(c,5,ty+4.5,width-5,ty+4.5,'#DBD8E5',1)
                    ty+=9;continue
                if isinstance(value,tuple):name,arrow=value
                else:name,arrow=value,''
                if name==focus:
                    rect(c,5,ty,width-10,step,tint('#E8E3F7','#D3C7F8',clicked),7.3,hot)
                label(c,name,18,ty+step/2,13.6,TEXT)
                if arrow=='>':chevron(c,width-17,ty+step/2,d=-90,size=4,col=TEXT)
                elif arrow:label(c,arrow,width-17,ty+step/2,12.4,FADED,align=1)
                ty+=step
VERTICAL=['New Tab','','Reload Selected Tab','Bookmark Selected Tab…','Select All Tabs','Reopen Closed Tab','','Customize Sidebar','Turn on Vertical Tabs','','Menu Bar',('Bookmarks Toolbar','>'),'','Customize Toolbar…']
SPLIT=['New Tab Below',('Add Tab to Group','>'),'Add Split View','','Reload Tab','Mute Tab','Pin Tab','Duplicate Tab','','Bookmark Tab…',('Move Tab','>'),'Select All Tabs','',('Send Tab to Device','>'),'','Close Tab',('Close Multiple Tabs','>'),'Reopen Closed Tab']
def vertical_menu(c,x,y,op=1,hot=1,pressed=0):
    popup(c,x,y,VERTICAL,250,'Turn on Vertical Tabs',op,hot,pressed)
    return x+204,y+219
def split_menu(c,x,y,op=1,hot=1,pressed=0):
    popup(c,x,y,SPLIT,238,'Add Split View',op,hot,pressed)
    return x+194,y+81

def tab_picker(c,w,h,highlight=0,op=1):
    rect(c,0,0,w,h,grad((0,0),(w*.23,h),['#F0EBFD','#F1EBF8','#FDF2EA']))
    cols=min(w-40,330)
    x=w/2-cols/2;y=112
    mid(c,'Choose a tab to add to split view',w/2,y,17,UI,op=op)
    yy=y+26
    rect(c,x,yy,cols,34,WHITE,17,op)
    rect(c,x+.5,yy+.5,cols-1,33,'#AEA7BD',16.5,op,1)
    icon(c,'search',x+18,yy+17,15.5,LABEL,op)
    label(c,'Search tabs',x+35,yy+17,13.4,FADED,op=op)
    start=yy+48
    tabs=['depth','plankton','blue','english','notes']
    height=12+len(tabs)*34
    shadow(c,x,start,cols,height,13,.09*op,s=.62)
    rect(c,x,start,cols,height,WHITE,13,op)
    for i,k in enumerate(tabs):
        ty=start+23+i*34
        item=arrive(op,.068*i,.67+.07*i)
        if k=='english':rect(c,x+6,ty-16.5,cols-12,33,'#EDE7FC',10,op*highlight)
        emblem(c,k,x+24,ty+7*(1-item),17,op=item)
        label(c,sites[k][0],x+42,ty+7*(1-item),13.5,UI,op=item)
    return x+cols*.62,start+23+3*34
def split_handle(c,x,y,h,hot=0,pressed=0):
    # Real narrow pane separator, with cursor feedback while the user resizes.
    rect(c,x-2,y,4,h,FOCUS,2,hot*(.75+.21*pressed))

def footer(c,w,h,k='dive'):
    # The inactive pane retains its host and its own three-dot menu.
    host=sites[k][1].split('/')[0]
    tw=length(host,12.3)
    width=59+tw
    with local(c,w-width,h-26):
        rect(c,.5,.5,width-1,31,'#F9F9FA',7.4)
        rect(c,7,.6,width-7,26,'#F9F9FA')
        rect(c,.5,7,9,20,'#F9F9FA')
        p=sk.Path().moveTo(.5,26).lineTo(.5,7.5).quadTo(.5,.5,7.5,.5).lineTo(width,.5)
        draw(c,p,'#DDDDDD',1)
        emblem(c,k,15,13,15.2)
        label(c,host,29,13,12.3,'#444444')
        for i in range(3):circ(c,width-18+4.4*i,13,1.12,'#383740')

def framing(c,x,y,w,h,has_focus=True,r=8):
    if has_focus:rect(c,x-1,y-1,w+2,h+2,FOCUS,r+1,.98,2)
    else:rect(c,x-.4,y-.4,w+.8,h+.8,'#B6A9C3',r+.4,.38,.8)
SHOT_W=258
def position_shot(w,h,box):
    x,y,bw,bh=box
    px=max(0,min(w,x+bw)-SHOT_W)
    py=min(y+bh,h)+10-(60 if h-y-bh<70 else 0)
    return px,py
def shot_commands(c,w,h,box,op=1,hot=0,pressed=0):
    if op<=0:return
    px,py=position_shot(w,h,box)
    py+=2.6*(1-op)
    with opacity(c,op,(px-1,py-1,SHOT_W+2,42)):
        rect(c,px,py,SHOT_W,40,WHITE,6)
        button(c,px+8,py+4,32,'',False,icon_name='close')
        button(c,px+48,py+4,82,'Copy',False,hot,pressed,'copy')
        button(c,px+138,py+4,112,'Download',True,0,0,'download')
    return px+89,py+20
def screenshot(c,w,h,box,op=1,released=1,hot=0,pressed=0,hover_only=0,phase=0,readout=None):
    x,y,bw,bh=box
    if op<=0:return
    scrim=sk.Path()
    scrim.addRect(R(0,0,w,h))
    scrim.addRect(R(x,y,bw,bh))
    scrim.setFillType(sk.PathFillType.kEvenOdd)
    draw(c,scrim,'#000000',op=.50*op)
    if bw<3 or bh<3:return
    rect(c,x+1,y+1,bw-2,bh-2,WHITE,1,.8*op,2,dashes=[5.7,5.7],phase=phase)
    if hover_only:rect(c,x,y,bw,bh,WHITE,op=.23*hover_only)
    if hover_only:return
    # Display dimensions centred inside the active selection until copying.
    # The returned bitmap never contains the editor or its handles.
    # One layout for this display refresh even while the camera integrates.
    dw,dh=readout or (bw,bh)
    text=f'{round(dw)} × {round(dh)}'
    length0=length(text,12.7)+10
    tx=x+(bw-length0)*.5
    ty=y+(bh-26)*.5
    v=op*smooth(min(bw-length0,bh-26),6,26)
    rect(c,tx,ty+1.5,length0,26,'#050411',6,.15*v,blur=3)
    rect(c,tx,ty,length0,26,WHITE,6,v)
    rect(c,tx+.5,ty+.5,length0-1,25,BORDER,5.5,v,.8)
    label(c,text,tx+5,ty+13,12.7,UI,op=v)
    radius=8 if min(bw,bh)>80 else 5
    op*=smooth(min(bw,bh),11,32)
    for xx,yy in ((0,0),(.5,0),(1,0),(0,.5),(1,.5),(0,1),(.5,1),(1,1)):
        a=x+2+(bw-4)*xx;b=y+2+(bh-4)*yy
        circ(c,a,b,radius,'#050411',.5*op,blur=2)
        circ(c,a,b,radius,WHITE,op)
    return shot_commands(c,w,h,box,released*op,hot,pressed)

