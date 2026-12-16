"""Measured drawings of a small subset of the v0 desktop product."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from interface import *
from site_art import View
from motion import curve

def button_tag(c,x,y,alpha=1.,menu=True):
    if alpha<.003:return
    with move(c,x,y,alpha=alpha,bounds=rect(x-1,y-1,96,26)):
        w=88. if menu else 69.
        panel(c,0.,0.,w,22.,TAG,5.6)
        border(c,.48,.48,w-.96,21.04,0x9bd1ff,5.25,.84)
        lineart(c,[(7.6,11.),(13.6,5.),(19.6,11.),(13.6,17.)],MODE,1.37,1,True)
        label(c,'button',24.,11.,12.2,MODE,500,-.011,0)
        if menu:chevron(c,74.9,11.,7.,i=MODE,stroke=1.44)

def selection(c,v,hover,chosen,toolbar=0.):
    if max(hover,chosen)<.003:return
    x,y,w,h=v.play_bounds()
    border(c,x-.5,y-.5,w+1.,h+1.,TRACE,0.,1.05,max(hover,chosen))
    if chosen<.002:return
    button_tag(c,x,y-25.,chosen)
    # Dotted inner text boundary and restrained square selection handles.
    l=v.w*.5-32.;t=v.base-10.5
    with move(c,alpha=chosen,bounds=rect(x-5,y-7,w+10,h+15)):
        art=pen(0x399dff,1,.86)
        art.setPathEffect(sk.DashPathEffect.Make([.62,1.66],0))
        c.drawRect(rect(l,t,64.,21.),art)
        for tx in (x-.5,x+w+.5):
            for ty in (y-.5,y+h+.5):
                panel(c,tx-1.7,ty-1.7,3.4,3.4,WHITE,.38)
                border(c,tx-1.7,ty-1.7,3.4,3.4,TRACE,.38,.84)
    if toolbar<.002:return
    bx=v.w*.5-76.;by=y-67.+4.*(1.-toolbar)
    with move(c,bx,by,alpha=toolbar,bounds=rect(bx-21,by-17,197,72)):
        panel(c,0.,3.8,152.,33.,0x020504,10,.21,sigma=6.)
        panel(c,0.,0.,152.,33.,WHITE,10.)
        border(c,.5,.5,151.,32.,0xe5e5e5,9.5,.87)
        circle(c,17.,16.6,8.05,BARK)
        label(c,'Base',49.,16.5,12.8,MUTED,500,-.013)
        chevron(c,74.4,14.,4.7,180,MUTED,stroke=1.24)
        chevron(c,74.4,19.,4.7,0,MUTED,stroke=1.24)
        # Custom B and I drawn as strokes, matching the compact type toolbar.
        lineart(c,[(101,10),(101,23),(106,23),(112,23,112,16.3,106,16.3),(101,16.3)],MUTED,1.58)
        lineart(c,[(101,10),(106,10),(111,10,111,16.3,106,16.3)],MUTED,1.58)
        lineart(c,[(130.,10.),(138.,10.)],MUTED,1.46)
        lineart(c,[(127.,23.),(135.,23.)],MUTED,1.46)
        segment(c,135.2,10.,130.5,23.,MUTED,1.43)

def input_box(c,x,y,w,text,swatch=None,cascade=True):
    panel(c,x,y,w,31.,WHITE,7.)
    border(c,x+.5,y+.5,w-1.,30.,EDGE,6.6,.92)
    if swatch is not None:
        panel(c,x+9.,y+7.5,16.,16.,swatch,3.4)
        border(c,x+9.37,y+7.87,15.26,15.26,0x888888,3.2,.72,.48)
    dx=33. if swatch is not None else 10.
    label(c,text,x+dx,y+15.5,13.2,BLACK,400,-.008,0)
    if cascade:chevron(c,x+w-15.,y+15.5,6.4,i=MUTED,stroke=1.26)

def inspector(c,f,vh):
    # Reframed detail at the selected element. The existing instructions,
    # typography, background and Apply control share a single panel.
    k=math.floor(f+.5)
    y0=vh-424.
    panel(c,0.,0.,320.,vh,WHITE)
    with move(c,0,y0):
        label(c,'Content',17.,16.,12.7,BLACK,500,-.01,0)
        input_box(c,16.,30.,287.,'Play',cascade=False)
        segment(c,0.,74.5,320.,74.5,EDGE,1.)
        label(c,'Typography',17.,93.,12.7,BLACK,500,-.008,0)
        input_box(c,16.,108.,170.,'Geist')
        input_box(c,193.,108.,110.,'Medium')
        label(c,'Color',17.,163.,12.7,BLACK,500,-.008,0)
        label(c,'Background',164.,163.,12.7,BLACK,500,-.008,0)
        input_box(c,16.,177.,140.,'#13251B',BARK)
        input_box(c,163.,177.,140.,'#FBFBF2',MIST)
        segment(c,0.,224.5,320.,224.5,EDGE,1.)
        label(c,'Instructions',17.,249.,13.4,BLACK,500,-.012,0)
        panel(c,14.,267.,291.,83.,WHITE,10.)
        border(c,14.5,267.5,290.,82.,0xcccccc,9.5,1.)
        button_tag(c,25.,278.,1.,False)
        if k<1057:
            label(c,'Refine this element…',26.,323.,14.,0x888888,400,-.014,0)
        else:
            body=TWEAK if k>=1094 else 'Replace Play with a' if k>=1077 else 'Replace Play'
            label(c,body,26.,323.,14.2,BLACK,400,-.013,0)
            if k<1141:textcursor(c,26.8+advance(body,14.2,400,-.013),323.,14.)
        tab(c,144.,365.,67.,32.,'Reset',z=13.1)
        if k<1057:tab(c,218.,365.,86.,32.,'Apply',0x909090,0xf2f2f2,0xf2f2f2,z=13.1)
        else:primary(c,218.,365.,86.,32.,'Apply',13.7,press(f,1182.))
    segment(c,319.5,0.,319.5,vh,EDGE,1.)

def menu_icon(c,k,x,y):
    if k==0:pencil(c,x,y)
    elif k==1:sight(c,x,y)
    elif k==2:
        blockIcon(c,x,y,12.)
    elif k==3:
        lineart(c,[(x-5.7,y-5.7),(x-5.7,y+5.7),(x+6.6,y+5.7)],MUTED,1.21)
        lineart(c,[(x-3.1,y+1.3),(x-.4,y-2.8),(x+2.55,y-.1),(x+6.6,y-5.1)],MUTED,1.19)

def deploy(c,f,thumbnail):
    # Production status for an existing project without a GitHub branch.
    x=1042.;y=44.;w=389.;h=342.
    enter=land(1646.,1659.,f)
    if enter<.002:return
    frame=math.floor(f+.5)
    busy=1710<=frame<1796
    ready=frame>=1796
    with move(c,x,y-7.*(1.-enter)):
        panel(c,0.,8.,w,h,0x060610,12.,.132,sigma=13.)
        panel(c,0.,1.9,w,h,0x060610,12.,.096,sigma=2.3)
        panel(c,0.,0.,w,h,WHITE,12.)
        border(c,.43,.43,w-.86,h-.86,0xe3e3e3,11.56,.86)
        label(c,'Production Deployment',15.,23.,12.8,MUTED,500,-.009,0)
        circle(c,173.,23.,6.1,0xf1f1f1)
        label(c,'i',173.,23.,10.,BLACK,500)
        with move(c):
            cut(c,15.,45.,104.,69.,4.)
            if ready:
                c.drawImageRect(thumbnail,rect(15.,45.,104.,69.),sk.SamplingOptions(sk.FilterMode.kLinear))
            else:
                panel(c,15.,45.,104.,69.,0x102f21)
                stamp(c,'BRAND',67.,79.5,21.,ROSE)
        label(c,'anthesis-lotus.vercel.app',131.,54.,12.8,BLACK,450,-.011,0)
        panel(c,360.,49.,8.,8.,0x888888,1.,1,.96)
        panel(c,364.,52.,8.,8.,WHITE,1.)
        border(c,364.,52.,8.,8.,0x888888,1.,.96)
        figure(c,137.5,79.,6.75)
        label(c,'Updated just now' if ready else 'Updated 1d ago',148.,79.,12.5,BLACK,400,-.007,0)
        if frame<1710 or ready:
            status='Ready';tone=0x44a465
        else:
            status='Publishing' if frame<1738 else 'Building';tone=0xeaa63b
        pulse=bell(1798.,5.3,f) if ready else .27*bell(1738.,4.7,f)
        circle(c,136.,105.,5.72+pulse*5.2,tone,.14+pulse*.11)
        circle(c,136.,105.,3.51+pulse*.53,tone)
        label(c,status,146.,105.,12.7,BLACK,400,-.005,0)
        segment(c,0.,128.5,w,128.5,EDGE,1.)
        for k,body in enumerate(['Customize Domain','Visibility','Inspect on Vercel','Analytics']):
            yc=154.+k*35.
            menu_icon(c,k,24.,yc)
            label(c,body,38.,yc,13.1,BLACK,400,-.012,0)
            if k==1:label(c,'Public',352.,yc,12.4,MUTED,400,-.012,1)
            chevron(c,366.,yc,5.7,-90.,i=MUTED,stroke=1.27)
        segment(c,0.,286.5,w,286.5,EDGE,1.)
        tap=press(f,1855.,5.)
        with move(c,101.,314.,1.-tap*.05,origin=(101.,314.)):
            bg=blend(WHITE,0xf3f3f3,smooth(1814.,1849.,f))
            tab(c,12.,299.,177.,30.,'',bg=bg,r=6.)
            label(c,'Visit Site',93.,314.,13.1,BLACK,500)
            external(c,132.,314.,5.1,BLACK,weight=1.23)
        if busy:
            tab(c,200.,299.,177.,30.,'',MUTED,0xf4f4f4,EDGE,6.)
            spinner(c,250.,314.,6.,(f-1710.)/58.)
            label(c,'Publishing',297.,314.,13.1,MUTED,500)
        elif ready:tab(c,200.,299.,177.,30.,'Update',MUTED,0xf4f4f4,EDGE,6.,13.1)
        else:primary(c,200.,299.,177.,30.,'Publish Changes',13.1,press(f,1710.))
