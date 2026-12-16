"""An animated reconstruction of the relevant v0 controls in CSS-pixel space."""
from pathlib import Path
import math,sys
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
from vector import *

W,H=1440.,810.
SHEET=(320.,96.,1120.,714.)
PROMPT='Build a website where a lotus blooms.'
TWEAK='Replace Play with a pink slider.'
MODE=0x0068d6
TAG=0xd4eaff
TRACE=0x47a4ff
SUB=0x909090

def press(f,on,off=4):
    return smooth(on-3,on,f)*(1.-smooth(on+off,on+off+9,f))
def tab(c,x,y,w,h,body,fg=BLACK,bg=WHITE,ink=EDGE,r=6,z=14,b=500,k=-.012):
    panel(c,x,y,w,h,bg,r)
    if ink is not None:border(c,x+.5,y+.5,w-1,h-1,ink,r,.92)
    label(c,body,x+w/2,y+h/2,z,fg,b,k)
def chip(c,x,y,w,h,body):
    tab(c,x,y,w,h,body,MODE,TAG,0x93caff,6,12,500)
def figure(c,x,y,r):
    circle(c,x,y,r,0x354c3c)
    stamp(c,'BRAND',x,y,r*1.35,ROSE)
def bubble(c,x,y,body):
    w=advance(body,13)
    panel(c,x-w-25,y-17.5,w+25,35,0xf2f2f2,16)
    label(c,body,x-12.5,y,13,BLACK,400,-.012,1)
def fileIcon(c,x,y,i=MUTED):
    border(c,x-4.5,y-6,9,12,i,1.3,1.2)
    for k in (-2.5,0.,2.5):segment(c,x-2,y+k,x+2,y+k,i,1)
def chatIcon(c,x,y,i=MUTED):
    lineart(c,[(x-5,y+3),(x-10,y-3,x-4,y-8,x+1,y-6),(x+9,y-6,x+9,y+6,x+1,y+6),(x-1,y+6),(x-6.5,y+7),(x-5,y+3)],i,1.36)
def blockIcon(c,x,y,s=14,i=MUTED):
    border(c,x-s*.5,y-s*.5,s,s,i,s*.26,s*.095)
    border(c,x-s*.29,y-s*.29,s*.58,s*.58,i,s*.14,s*.086)
def settingsIcon(c,x,y,i=MUTED):
    for o in (-3.1,3.1):
        segment(c,x-6.5,y+o,x+6.5,y+o,i,1.26)
        circle(c,x-o*.76,y+o,1.96,WHITE)
        circle(c,x-o*.76,y+o,1.96,i,1,1.16)
def lightning(c,x,y,r=8,i=MUTED):
    lineart(c,[(x+.11*r,y-.95*r),(x-.64*r,y+.08*r),(x-.09*r,y+.08*r),(x-.2*r,y+.95*r),(x+.65*r,y-.19*r),(x+.08*r,y-.19*r)],i,1.28,1,True)
def refresh(c,x,y,r=5,i=MUTED):
    c.drawArc(rect(x-r,y-r,2*r,2*r),6.,302.,False,pen(i,1,1.2))
    lineart(c,[(x+r*.98,y-r*.88),(x+r*.95,y-r*.28),(x+r*.43,y-r*.28)],i,1.2)
def sideIcon(c,x,y,i=MUTED):
    border(c,x-6.4,y-6.4,12.8,12.8,i,2.7,1.4)
    segment(c,x-2.7,y-3.5,x-2.7,y+3.5,i,1.4)
def star(c,x,y,r=7.6,i=MUTED):
    p=[(x+math.sin(j*math.pi/5)*r*(.53 if j%2 else 1),y-math.cos(j*math.pi/5)*r*(.53 if j%2 else 1)) for j in range(10)]
    lineart(c,p,i,1.42,1,True)
def inspectIcon(c,x,y,r=8,i=MUTED):
    with move(c,x,y,r/8):
        lineart(c,[(-3.9,-4.1),(7.22,-.5),(2.29,1.23),(.94,6.32)],i,1.42,1,True)
        segment(c,2,1.2,6.2,5.46,i,1.56)
        for u,v in [(-.2,-1.),(-1.,-.1),(-.83,-.83)]:
            segment(c,-3.6+u*2.7,-3.6+v*2.7,-3.6+u*4.4,-3.6+v*4.4,i,1.33)
def pencil(c,x,y,i=MUTED):
    lineart(c,[(x-6,y+5.8),(x-5.3,y+2.35),(x+3.2,y-6.3),(x+5.9,y-3.5),(x-2.5,y+5.1)],i,1.3,1,True)
    segment(c,x+1.6,y-4.2,x+4.4,y-1.6,i,1.15)
    segment(c,x+.5,y+5.6,x+6,y+5.6,i,1.25)
def textcursor(c,x,y,z=15,i=BLACK):
    segment(c,x,y-z*.59,x,y+z*.59,i,1.,1,True)
def primary(c,x,y,w,h,text,z=14,down=0,a=1):
    with move(c,x+w/2,y+h/2,1-.045*down,origin=(x+w/2,y+h/2),alpha=a,bounds=rect(x-2,y-2,w+4,h+4)):
        panel(c,x,y,w,h,blend(BLACK,0x515151,down),6)
        label(c,text,x+w/2,y+h/2,z,WHITE,500)
def composer(c,body,typing,hover,down):
    # Local coordinates around the exact input proportions of the v0 prompt.
    x,y,w,h=-242.,-52.,484.,104.
    panel(c,x,y+3.2,w,h,0x17221e,15,.041,sigma=6.9)
    panel(c,x,y+.8,w,h,0x17221e,15,.073,sigma=1.5)
    panel(c,x,y,w,h,WHITE,15)
    border(c,x+.5,y+.5,w-1,h-1,0xcacaca,14.7,.88)
    label(c,body,x+15,y+25.75,16,BLACK,400,-.014,0)
    if typing:textcursor(c,x+16.3+advance(body,16,400,-.014),y+25.9,16)
    plus(c,x+24,26,13.2,BLACK,stroke=1.3)
    settingsIcon(c,x+55,26,BLACK)
    blockIcon(c,x+87,26,14.1,BLACK)
    label(c,'v0 Max',x+100,26,13,BLACK,500,-.013,0)
    chevron(c,x+153,26,6.8,0,BLACK,stroke=1.2)
    with move(c,216,26,1.-down*.087+hover*.032):
        panel(c,-15,-15,30,30,blend(blend(BLACK,0x303030,hover),0x525252,down),7)
        caret(c,0,0,8.48,WHITE)

def header(c,edit=0,editTouch=0,edHover=0,pub=0,pubTouch=0,pubHover=0,loaded=True,editor=False,changes=True):
    panel(c,0,0,W,96,WHITE)
    sideIcon(c,28,25)
    star(c,63,25,7.36,0xa0a0a0)
    label(c,'Anthesis',78,25,13,MUTED,500,-.014,0)
    chevron(c,142,25,6,0,MUTED,stroke=1.5)
    chatIcon(c,345,25)
    segment(c,353,19,353,31,0xc5c5c5,1.2)
    if editor:
        border(c,366,11,126,28,0xf2f2f2,7,1)
    else:panel(c,366,11,126,28,0xf1f1f1,7)
    planet(c,382,25,6.3)
    label(c,'Preview',395,25,13,MUTED if editor else BLACK,500,-.014,0)
    if editor:panel(c,496,11,124,28,0xf1f1f1,7)
    else:border(c,496,11,124,28,0xf3f3f3,7,1)
    label(c,'</>',512,25,14,MUTED,450)
    label(c,'Code',527,25,13,BLACK if editor else MUTED,500,-.015,0)
    plus(c,636,25,12.2,MUTED)
    figure(c,1234,25,10)
    circle(c,1227,32,2.3,0x41ae55)
    border(c,1255.5,11.5,27,27,EDGE,6)
    ellipsis(c,1269,25,BLACK,1.25)
    tab(c,1289,11,54,28,'Invite',z=13,b=500)
    with move(c,1390,25,1.-.048*pubTouch,origin=(1390,25)):
        if not pub:
            panel(c,1349,11,82,28,blend(blend(BLACK,0x303030,pubHover),0x484848,pubTouch),6)
            planet(c,1365,25,6.45,WHITE)
            label(c,'Publish',1376,25,13,WHITE,500,-.018,0)
            if loaded and changes:
                circle(c,1429,13,5.55,WHITE)
                circle(c,1429,13,4.35,BLUE)
        else:
            border(c,1349.5,11.5,81,27,EDGE,6)
            spinner(c,1365,25,5.8,pub)
            label(c,'Publish',1376,25,13,BLACK,500,-.018,0)
    segment(c,0,49.5,W,49.5,EDGE,1)
    if not loaded or editor:return
    # In the current runtime the Edit button sits in the preview header.
    with move(c,365,73,1.-.061*editTouch,origin=(365,73)):
        panel(c,334,59.5,62,27,blend(blend(WHITE,0xf4f4f4,edHover),BLUE,edit),6)
        border(c,334.5,60,61,26,blend(EDGE,BLUE,edit),6)
        inspectIcon(c,349.3,73,6.7,blend(BLACK,WHITE,edit))
        label(c,'Edit',374.5,73,13,blend(BLACK,WHITE,edit),500)
    panel(c,638,59.5,498,27,0xfafafa,5)
    border(c,638.5,60,497,26,0xeeeeee,5,.88)
    chevron(c,653,73,6.,90,MUTED,stroke=1.25);chevron(c,677,73,6.,-90,0xbfbfbf,stroke=1.25)
    border(c,697,67.1,7.4,11.8,MUTED,1.3,1.25)
    circle(c,700.7,76.8,.72,MUTED)
    label(c,'/',719,73,13,MUTED,450,align=0)
    external(c,1080,73,6,MUTED,weight=1.16)
    refresh(c,1100,73,4.3)
    chevron(c,1119,73,5.4,0,MUTED,stroke=1.14)
    ellipsis(c,1415,73)
    segment(c,SHEET[0],95.5,W,95.5,EDGE,1)

def footer(c):
    border(c,8.5,722,303,79,EDGE,13)
    planet(c,29,742,7.1,MUTED)
    label(c,'Ready to go live?',44,742,13,BLACK,500,-.014,0)
    label(c,'Publish',257,742,12.7,MUTED,450)
    chevron(c,293,742,6,-90,MUTED,stroke=1.27)
    panel(c,8,760,304,42,0xfafafa,11)
    border(c,8.5,760.5,303,41,0xe4e4e4,10.6)
    plus(c,28,781,13,MUTED)
    label(c,'Ask a follow-up…',47,781,13.3,0x909090,400,-.012,0)
    chatIcon(c,172,781)
    blockIcon(c,203,781)
    chevron(c,226,781,6)
    lightning(c,257,781)
    panel(c,278,767,28,28,BLACK,6)
    border(c,289.2,773,5.6,9.1,WHITE,2.8,1.27)
    lineart(c,[(286.5,779.3),(287.,786.,297.,786.,297.5,779.3)],WHITE,1.25)
    segment(c,292,784.4,292,788,WHITE,1.22)
def history(c,y,body,work,reply,amount=1,run=0):
    figure(c,277,y,8)
    bubble(c,288,y+33,body)
    if amount<.001:return
    with move(c,0,6*(1.-amount),1,alpha=amount,bounds=rect(0,y+54,319,165)):
        if run:
            spinner(c,26,y+105,6.2,run,MUTED)
            label(c,work,40,y+105,13,MUTED,400,-.012,0)
            return
        chevron(c,26,y+105,5.3,-90,MUTED,stroke=1.16)
        label(c,work,39,y+105,13,MUTED,400,-.012,0)
        ellipsis(c,276,y+105,MUTED,1.35)
        segment(c,20,y+125,288,y+125,EDGE,1.)
        for k,line in enumerate(reply):
            label(c,line,20,y+159+21*k,13,BLACK,400,-.008,0)
def chat(c,stage=0,fade=1,progress=0,latest=1):
    panel(c,0,50,320,H-50,WHITE)
    history(c,83,PROMPT,'Worked for 3m 42s' if not progress else 'Building the lotus…',
            ['Built the lotus in 3D. Press Play to open it.'],fade,progress)
    if stage:
        history(c,306,TWEAK,'Worked for 48s',
                ['Drag the pink handle to open or close', 'the petals.'],latest)
    footer(c)
    segment(c,319.5,50,319.5,H,EDGE,1)
