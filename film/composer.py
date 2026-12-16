from art import *
import cv2 as cv
import numpy as np
PROMPT='Build a 3D Earth. Light up cities after dark.'
SEND=(579,58)
SW=(421,-254)
def pose_ui(b):
 # Camera target in local layout space and actual camera field width.
 push=e(b,11.38,13.53,2.15)
 click=e(b,14.4,16.9)
 snap=e(b,7.23,9.48,2.1)
 z=expmix(1.95,1.026,snap)*(1+.015*clip(b-9,0,5))
 z=expmix(z,1.56+.027*(b-13),push)
 ax=mix(550.,-16.+35*smooth(b,9.3,11.3),snap);ay=mix(53.,-4.,snap)
 ax=mix(ax,197.,push);ay=mix(ay,-185.,push)
 ax=mix(ax,SW[0],click);ay=mix(ay,SW[1],click)
 z=expmix(z,3.8,click)
 if b>21:
    target=e(b,24.84,27.75,2.25)
    z=expmix(1.04+.026*(b-25),4.3,target)
    ax=mix(-34,579,target);ay=mix(8,58,target)
 return (960-z*ax,540-z*ay,z)
def toggle(c,x,y,v,z=1):
 xf(c,x,y,z)
 rr(c,-34,-18,68,36,18,tint(0xccced3,BLUE,v))
 slide=mix(-16,16,v)
 disk(c,slide,2,15,0x11182a,.19,2)
 disk(c,slide,0,15,W)
 c.restore()
def menu(c,b,opening):
 # Floating menu occupies the context above the active model picker.
 a=out(b,12.05,13.15)
 if a<.0005 or b>18:return
 layer(c,smooth(b,12.05,12.46))
 xf(c,485,-156,.81+.19*a)
 c.translate(-485,156+(1-a)*61)
 soft(c,-101,-462,603,263,36,1.3)
 rr(c,-101,-462,603,263,36,W);rr(c,-101,-462,603,263,36,0xe3e4e6,1,stroke=1.5)
 txt(c,'GPT-6.3 Astra',-58,-408,34,INK,'Medium',-.015,0)
 icon(c,'check',441,-408,33,INK)
 txt(c,'Reasoning effort',-58,-337,32,INK,'Regular',-.015,0)
 txt(c,'High',393,-337,31,GREY,'Regular',-.018,1)
 icon(c,'right',450,-337,27)
 line(c,-70,-298,471,-298,1.5,0xe9eaec)
 rr(c,-85,-291,571,76,23,0xf5f6f7,smooth(b,13.28,13.86))
 icon(c,'infinity',-38,-254,40,INK)
 txt(c,'Persistent mode',-2,-254,33,INK,'Medium',-.018,0)
 toggle(c,SW[0],SW[1],opening,1-.085*bell(b,15.92,.17))
 c.restore();c.restore()
def composer(c,b,hide=.0):
 on=b>=21
 # The floating mark, edit field and project selector are on one common plane.
 h=163
 mark(c,0,-322,242+4*sin(1.6*b))
 soft(c,-660,-h,1320,h*2,56)
 rr(c,-660,-h,1320,h*2,56,W);rr(c,-660,-h,1320,h*2,56,0xe1e3e7,1,stroke=2)
 n=int(mix(18,len(PROMPT),u(b,8.35,11.7)))
 p=PROMPT[:n]
 txt(c,p,-596,-66,46,INK,'Regular',-.018,0)
 if b<12.15:
    xx=-593+width(p,46,'Regular',-.018)
    rr(c,xx,-89,3.6,56,1,BLUE,1.-smooth(b,11.73,12.03))
 icon(c,'plus',-590,58,50,INK,smooth(b,23.74,24.) if on else 1)
 icon(c,'mic',475,58,42,0x6a6b71)
 rr(c,154,21,278,75,38,0xf2f3f5,smooth(b,11.52,11.87)*(1.-smooth(b,12.83,13.5)))
 txt(c,'6.3 Astra',300,58,34,0x45464a,'Medium',-.025,1)
 txt(c,'High',311,58,34,GREY,'Regular',-.022,0)
 icon(c,'down',409,58,32)
 if on:
    q=out(b,23.69,24.66)
    rr(c,-532,20,259*q,76,38,0xeaf3ff)
    icon(c,'infinity',-484,58,43,BLUE,q,2)
    if q>.3:
        c.save();clipbox(c,-454,18,181*q,80)
        txt(c,'Persistent',-447,58,33,0x145ddc,'Medium',-.019,0)
        c.restore()
 if hide<1:
    k=1.-.134*bell(b,26.24,.17)
    disk(c,579,58,46*k,INK,1-hide)
    icon(c,'up',579,58,52*k,W,(1-hide)*(1.-smooth(b,26.26,26.72)),2.28)
 icon(c,'folder',-604,225,38,GREY)
 txt(c,'atlas',-566,225,32,GREY,'Regular',-.01,0)
 icon(c,'down',-482,225,25)
 icon(c,'branch',-387,225,34,GREY)
 txt(c,'main',-353,225,32,GREY,'Regular',-.015,0)
 icon(c,'down',-259,225,25)
def first(c,b,st):
 # Open above an unlit Pacific. The planet contracts into the send button.
 if b<9:
    x,y,z=pose_ui(b)
    sx=x+579*z;sy=y+58*z
    turn=e(b,5.9,8.76,2.52)
    r=expmix(2690*exp(-b*.104),46*z,turn)
    cx=mix(1050-34*b,sx,turn)
    cy=mix(695-17*b+r,sy,turn)
    close=smooth(b,6.74,8.57)
    aperture=expmix(1870,46*z,close)
    size=max(r,aperture) if b>6.74 else 4800
    if b<7.0:size=max(size,2180)
    st.update(globe=(cx,cy,r,mix(1.53,3.58,turn)),axis=(113.-5.6*b-58*turn,7+2.55*b,-9+3*b),sun=(98.-2*b,132.-b*1.7,0.,(.62+.31*sin(.91*b-.73))*(1-turn)),build=(1,0,0,1-turn),crop=(cx,cy,size,size),corner=size)
    if b>6.58:
        xf(c,x,y,z)
        composer(c,b,smooth(b,8.7,8.3))
        c.restore()
        c.save()
        # Reveal the shader under the UI through a round matte.
        c.drawCircle(cx,cy,size,sk.Paint(AntiAlias=True,BlendMode=sk.BlendMode.kClear))
        c.restore()
    if b<7.5:
        y0=362.-b*10
        rise(c,'What if',960,y0,147+3*b,b,-.48,.86,W,leave=1.31)
        rise(c,'one prompt',960,y0,156-1*b,b,1.59,.88,W,leave=3.19)
        rise(c,'could work for hours?',960,y0,128-2*(b-4),b,3.54,.87,W,leave=6.26)
    if 8.24<b<9:
        xf(c,x,y,z)
        disk(c,579,58,46,INK,smooth(b,8.24,8.7))
        icon(c,'up',579,58,52,W,out(b,8.36,8.98),2.28)
        c.restore()
    return
 x,y,z=pose_ui(b)
 # After press we detach the switch from the menu and light its physical model.
 if b<16.75 or 22.96<b<27.13:
    v=smooth(b,15.87,16.41)
    op=1.-smooth(b,15.97,16.58) if b<20 else smooth(b,23.27,24.15)
    layer(c,op)
    # The card unfolds from the Persistent control on the return.
    if b>22:
        size=.78+.22*out(b,23.14,24.76)
        anchor=x-484*z
        ay=y+58*z
        xf(c,anchor,ay,size)
        c.translate(-anchor,-ay)
    xf(c,x,y,z)
    composer(c,b,smooth(b,26.35,26.8))
    menu(c,b,v)
    c.restore();c.restore()
    if b>22:c.restore()
    if b<20:
        a=e(b,10.09,12.02,1.96);mw=e(b,12.37,14.53,2.1)
        px=mix(mix(941,383,a),411,mw)
        py=mix(mix(442,63,a)-76*sin(pi*a),-254,mw)+8*sin(pi*mw)
        pointer(c,x+z*px,y+z*py,min(2.12,z*1.36)*(1-.18*bell(b,12.08,.14)-.2*bell(b,15.87,.14)),(1-smooth(b,15.89,16.21))*smooth(b,10.10,10.45),-13+9*sin(pi*mw))
    elif b<26.68:
        a=e(b,24.15,26.1,2.03)
        pointer(c,x+z*mix(243,572,a),y+z*(mix(298,69,a)-69*sin(pi*a)),min(2.03,z*1.22)*(1.-.19*bell(b,26.25,.125)),smooth(b,24.1,24.58)*(1-smooth(b,26.27,26.57)),-18+7*a)
 if 15.88<b<24.26:
    engage=e(b,15.85,17.92,2.18);pull=e(b,17.62,19.86,1.79)
    shift=e(b,19.62,21.3,1.98)
    fall=e(b,22.61,24.18,2.15)
    xx=mix(x+SW[0]*z,684,engage);yy=mix(y+SW[1]*z,653,engage)
    xx=mix(xx,960,pull)-554*shift;yy=mix(yy,540,pull)
    xx=mix(xx,x-484*z,fall);yy=mix(yy,y+58*z,fall)
    r=expmix(z*18,564,engage)
    r=expmix(r,230,pull);r=expmix(r,78,shift)*(1+.021*(b-21))
    r=expmix(r,22,fall)
    st.update(knob=(xx,yy,r,smooth(b,15.86,16.51)),pose=(24*engage-20*pull-4*shift,-15*engage+21*pull-6*shift,-14*engage+10*pull+4*shift-9*fall,smooth(b,15.9,16.4)*(1-smooth(b,23.46,23.86))))
    if b>19.83:
        zt=147+1.32*(b-21)
        c.save();c.clipRect(rect(xx+2*r+14,349,1550,400))
        rise(c,'Persistent mode',1159+168*(1-shift),533,zt,b,20.38,1.02,INK,'Medium',-.048,.22,22.94)
        c.restore()
 if b>26.28:
    # The outer rim of the send button peels into the first ring of the mechanical dial.
    k=e(b,26.76,27.54,1.9)
    if 26.43<b<27.13:
        # Fade all four premultiplied channels in the raster surface together before drawing the rim.
        opacity=1.-smooth(b,26.43,27.13)
        p=sk.Pixmap()
        if c.peekPixels(p) and p.rowBytes()==4*p.width():
            arr=np.frombuffer(p.writable_addr(),np.uint8).reshape((p.height(),p.width(),4))
            cv.convertScaleAbs(arr,dst=arr,alpha=opacity)
        else:
            c.drawColor(color(W,1.-opacity),sk.BlendMode.kDstOut)
    join=e(b,26.61,27.25)
    sx=mix(x+579*z,960,join);sy=mix(y+58*z,540,join)
    roll=smooth(b,26.65,27.27)
    rr1=mix(46*z,154,smooth(b,26.85,27.28))
    rr1=mix(rr1,213,e(b,27.27,28.27,1.65))
    t=tint(INK,BLUE,roll)
    if b<27.78:
        catch=smooth(b,26.84,27.43)
        rim=rr1*(1.-catch)+10*catch
        strength=smooth(b,26.25,26.76)*(1.-smooth(b,27.38,27.78))
        if b<27.0:disk(c,sx,sy,rr1,t,strength)
        else:disk(c,sx,sy,rr1-rim*.5,t,strength,stroke=rim)
        if b>=27.0:disk(c,sx,sy,mix(rr1*.65,21,k),t)
        spread=e(b,26.88,27.82,1.49)
        for j in range(3):
            glint=smooth(b,26.85+.074*j,27.32+.074*j)*(1.-smooth(b,27.5,27.78))
            r=rr1+(j+1)*spread*21.
            start=-168+j*120+426*spread
            if glint>.001:
                c.drawArc(rect(sx-r,sy-r,r*2,r*2),start,118+87*spread,False,paint([0x2887fe,0x68c5ff,0x0b59ff][j],glint*(1.-.16*j),stroke=9.-2*j))

