"""A cropped, scrolled huddle thread and the notes canvas in the thread.

The compact crop preserves the actual title, channel, message and attachment.
It leaves the unrelated activity feed and the original call card off camera.
"""
from studio import *
from voice import say,ORANGE,AZURE
from channel import View,CHANNEL
from opening import PULP,VIOLET
from controls import icon,arrow,joinvalue,lamps,BORDER,DARK,CHROME
from team import avatar

THREAD_W=354.
THREAD_H=545.
ENTRY=(62.5,156.,269.,139.)
MEMO=(16.,81.,36.)
LABEL='Huddle Notes for July 8'
START=(1949,1954)
UNREAD=0xE01E5A
MUTE=0x616061
CARD=0x1098CB
PANEL=0xFCFCFC
ANGLE=0x371139

def hand(c,x,y,size,weight=0.):
    # A pointer hand appears only once the attachment is a live target.
    with save(c,x,y,size/26.*(1.-.136*weight)):
        q=path([(0.,15.4),(-4.4,11.1),(-7.3,8.9,-9.6,11.5,-8.1,13.4),
                 (-4.2,18.86),(-1.3,22.3),(-.21,23.8,-.4,25.1,.4,25.5),
                 (3.4,25.5),(4.,23.5),(5.16,25.54),(12.48,25.54),
                 (12.83,24.2,12.88,23.91,13.71,22.97),(17.36,18.6,17.92,12.8,17.08,9.3),
                 (16.71,7.36,14.18,7.12,12.92,8.14),(12.05,6.45,9.97,5.97,8.71,7.45),
                 (7.51,5.96,5.34,5.97,4.27,7.16),(3.36,1.02),(.88,-1.78,-1.53,.1,-1.11,2.1),
                 (.42,13.2),(.0,15.4)],True)
        with save(c,.21,.65):mark(c,q,BLACK,a=.22,blur=.91)
        mark(c,q,WHITE)
        mark(c,q,0x151219,1.52)
        for j in range(3):
            line(c,(4.26+j*3.38,14.01),(4.5+j*3.27,20.18),0x17141C,1.3)
def canvas_icon(c,x,y,d,a=1.):
    with save(c,x,y,d/36):
        box(c,0.,0.,36.,36.,CARD,8.35,a)
        p=path([(10.15,10.26),(10.15,8.9,11.36,8.14,12.5,8.14),(23.43,8.14),
                (25.04,8.14,26.06,9.13,26.06,10.74),(26.06,21.3),
                (20.36,27.13),(12.6,27.13),(11.09,27.13,10.15,26.24,10.15,24.37)],True)
        mark(c,p,WHITE,a=a)
        line(c,(14.,12.43),(22.,12.43),CARD,1.48,a)
        line(c,(14.,16.12),(18.34,16.12),CARD,1.48,a)
        mark(c,[(20.,27.3),(20.,22.35),(20.,21.18,20.87,20.46,22.,20.46),(26.54,20.46)],CARD,1.75,a)

def thread_view(t):
    intro=swing(t,1844.,1884.,.432,2.23,2.79)
    reveal=swing(t,1909.,1935.,.393,2.01,2.83)
    z=mix(3.54,3.396,intro)+.832*reveal
    x=CX-z*(THREAD_W*.5-13.4)-13.*reveal
    y=mix(H+161.,265.,intro)-183.*reveal
    return View(x,y,z)

def attachment(c,t):
    x,y,w,h=ENTRY
    hover=ease(t,1912.4,1918.4)
    state=joinvalue(t,*START)
    shade=blend(WHITE,0xF5F5F5,hover)
    shade=blend(shade,0xE4E3E4,state)
    box(c,x,y,w,h,shade,8.5)
    box(c,x,y,w,h,0xE4E3E4,8.5,s=.82)
    box(c,x,y+1.,w,h,0x1C0C2F,8.5,.04,s=1.13,blur=1.41)
    canvas_icon(c,x+15.,y+15.,36.)
    icon(c,'headphones',x+68.,y+25.6,13.7,MUTE,1.64)
    ui(c,LABEL,x+78.,y+25.88,13.36,700)
    ui(c,'Last viewed today',x+62.,y+46.31,13.03,400,MUTE)
    line(c,(x,y+65.),(x+w,y+65.),BORDER,.62)
    ui(c,'#'+CHANNEL,x+15.,y+96.61,13.,700)
    ui(c,'The team chose the blue cover.',x+15.,y+119.5,13.4,400,MUTE)

def message(c,t):
    p=out(t,1873.,1894.,3.01)
    if p<=.001:return
    rise=(1.-p)*55.
    with save(c,0.,rise):
        if p<.998:c.saveLayerAlpha(None,round(p*255))
        line(c,(0.,66.),(THREAD_W-49.,66.),UNREAD,.58,.79)
        ui(c,'New',THREAD_W-43.,66.,12.5,700,0xCD1052)
        box(c,*MEMO[:2],MEMO[2],MEMO[2],0xECECED,7.7)
        icon(c,'memo',MEMO[0]+18.,MEMO[1]+18.,20.,UI,1.88)
        ui(c,'Your huddle notes are ready',62.8,93.3,15.8,900)
        ui(c,'Edit, share, assign action items…',62.6,116.3,15.,400,0x454145)
        ui(c,'Canvas',62.68,142.1,13.3,400,MUTE)
        mark(c,[(113.42,140.21),(120.68,140.21),(117.05,144.64)],UI)
        attachment(c,t)
        if p<.998:c.restore()

def app(c,t):
    w=THREAD_W
    # Surround from the outer corner of Slack and the Activity pane.
    box(c,-36.,-24.,w+42.,THREAD_H+31.,0x3F0E40,9.)
    box(c,-36.,-1.,36.,THREAD_H,0x522655)
    box(c,0,0,w,THREAD_H,WHITE,6.)
    with save(c):
        crop(c,0.,48.,w,470.)
        message(c,t)
        box(c,87.,323.,245.,35.,WHITE,8.)
        box(c,87.,323.,245.,35.,BORDER,8.,s=.75)
        icon(c,'plus',106.,340.5,16.,MUTE)
        icon(c,'share',309.,340.5,15.,0xB9B7BA)
    line(c,(0.,49.),(w,49.),BORDER,.73)
    ui(c,'Thread',16.,24.75,19.5,900)
    ui(c,'#'+CHANNEL,87.6,24.91,14.46,400,MUTE)
    icon(c,'close',w-23.,24.7,17.4,MUTE,1.73)

def cursor_pos(t):
    q=swing(t,1900.,1942.,.407,1.89,2.77)
    return cubic((355.,301.),(300.,214.),(316.,175.),(288.73,204.71),q)
def pointer(c,t):
    if t<1900.:return
    p=out(t,1900.,1907.)*ease(t,1962.,1954.)
    if p<.001:return
    x,y=cursor_pos(t)
    in_card=ENTRY[0]<x<ENTRY[0]+ENTRY[2] and ENTRY[1]<y<ENTRY[1]+ENTRY[3]
    if in_card:hand(c,x,y,18.74*p,joinvalue(t,*START))
    else:arrow(c,x,y,18.56*p)
def thread(c,t):
    q=thread_view(t)
    with q.draw(c):
        box(c,-36.,-20.,THREAD_W+42.,THREAD_H+31.,0x2F1331,10.34,.126,blur=9.6)
        app(c,t)
        pointer(c,t)

def test():
    moments=(1861.,1879.,1892.,1912.,1934.,1951.)
    s,c=page(W*2,3*H,.319,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%2),H*(i//2)):
            crop(c,0,0,W,H,0,False)
            thread(c,t)
    export(s,D/'cache'/'thread-A.png')
if __name__=='__main__':test()
