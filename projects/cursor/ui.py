"""Measured details of the June 2026 Cursor Editor surfaces.

Units in the New Chat panel refer to the public 2× raster. The browser
toolbar and inline prompt use the original article's video points.
"""
from point import *
SURFACE=0xFBFBFA
FIELD=0xFDFDFD
BORDER=0xDADADA
SHADOW=0x181816
BODY=0x272726
DIM=0x838484
SYMBOL=0x929393
BUTTON=0x303030
ACTIVE=0xEEEEED
PILOT=0x232323
SEND=0x383837
CANVAS_BLUE=0x429AD1
ACCENT=0x3577A2
PROMPT_BLUE=0x39739B

def icon(c,d,x,y,col,w,a=1.,s=1.,angle=0.):
    if a<.002 or s<.001:return
    brush=stroke(col,w,a) if w else pig(col,a)
    paint(c,pathdata(d),x,y,sy=s,sx=s,angle=angle,brush=brush)
def more(c,x,y,col=DIM,a=1.,k=1.):
    for i in [-1,0,1]:dot(c,x+i*k*8.6,y,k*2.05,col,a)
def close(c,x,y,col=DIM,a=1.,k=1.):
    icon(c,'M-7.5 -7.5 L7.5 7.5 M-7.5 7.5 L7.5 -7.5',x,y,col,1.98,a,k)
def down(c,x,y,col=DIM,a=1.,k=1.):
    icon(c,'M-5 -2.5 L0 2.5 L5 -2.5',x,y,col,1.77,a,k)
def infinity(c,x,y,a=1.,s=1.,col=SYMBOL):
    icon(c,'M0 0 C-2.4 -2.45 -5.3 -5 -8.13 -5 C-10.95 -5 -13.1 -2.95 -13.1 0 C-13.1 2.96 -10.87 5.1 -8.08 5.1 C-5.3 5.1 -2.45 2.35 0 0 C2.56 -2.53 5.25 -5 8.04 -5 C10.99 -5 13.18 -2.99 13.18 0 C13.18 2.93 10.96 5.1 8.1 5.1 C5.22 5.1 2.47 2.44 0 0 Z',x,y,col,1.92,a,s)
def local_source(c,x,y,a=1.):
    icon(c,'M-10.7 5.6 L-10.7 -5.3 Q-10.7 -7 -8.9 -7 L8.8 -7 Q10.7 -7 10.7 -5.3 L10.7 5.6 M-13 6.55 H13',x,y,SYMBOL,1.84,a)
    label(c,'Local',22.5,x+23.,y+1.,0x747573,a)
    down(c,x+106.,y,SYMBOL,a)
def picture(c,x,y,a=1.):
    local(c,x,y)
    pen=stroke(SYMBOL,2.,a)
    rect(c,-12.,-9.15,24.,18.6,SYMBOL,a,2.1,pen)
    dot(c,-5.,-3.,2.55,SYMBOL,a)
    icon(c,'M-12 8.75 L-7.2 2.95 Q-6.1 1.9 -4.9 2.97 L-1.6 6.02 L3.1 .65 Q4.8 -1.0 6.36 .5 L12.05 5.71 L12 8.95 Z',0.,0.,SYMBOL,0.,a)
    c.restore()
def submit(c,x,y,r=20.,a=1.,down=0.,busy=0.,col=SEND):
    if a<.002 or r<.02:return
    scale=r/20.
    local(c,x,y,scale*(1.-.112*down))
    dot(c,0.,0.,20.,combine(col,BLACK,down),a)
    if busy<.999:
        icon(c,'M-8 -2 L0 -10 L8 -2 M0 -10 V10',0,0,PAPER,2.45,a*(1.-busy),1.+.15*down)
    if busy>.0:
        q=6.9*busy
        rect(c,-q,-q,q*2,q*2,WHITE,a*busy,2.1*busy)
    c.restore()
def microphone(c,x,y,a=1.):
    rect(c,x-2.5,y-7.8,5.,9.2,0x535354,a,2.5)
    icon(c,'M-5.3 -2 Q-5.3 4.7 0 4.7 Q5.3 4.7 5.3 -2 M0 4.9 V7.5',x,y,0x535354,1.39,a)
def pen_design(c,x,y,col=0x434445,a=1.,k=1.):
    icon(c,'M-6 6 L-4 -3.2 L3.2 -5.4 L5.65 -2.8 L3.5 4.18 Z M-6 6 L-1 .9 M3.1 -5.3 L4.82 -7 L7.17 -4.47 L5.54 -2.8',x,y,col,1.24,a,k)
    dot(c,x-.22*k,y+.22*k,1.17*k,col,a)
def pointer_label(c,x,y,col=ACCENT,a=1.,k=1.):
    icon(c,'M-1.62 5.55 L-5.45 5.55 Q-6.15 5.55 -6.15 4.77 V-5.1 Q-6.15 -5.85 -5.4 -5.85 H4.9 Q5.65 -5.85 5.65 -5.1 V-1.3 M-.76 -.14 L5.85 -.05 L3.6 2.32 L5.76 4.58 L4.28 6.1 L1.98 3.75 L.0 5.6 Z',x,y,col,1.2,a,k)
def model_glyph(c,x,y,a=1.,k=1.):
    icon(c,'M-1.9 -5.15 Q2.32 -8.47 5.6 -5.5 Q8.45 -2.97 6.7 .34 M.89 2.48 A4.78 4.78 0 1 1 -8.67 2.48 A4.78 4.78 0 1 1 .89 2.48',x,y,0x7B77B0,1.2,a,k)
def contact_shadow(c,x,y,w,h,r,depth=1.):
    if depth<.003:return
    # Short contact shadow then broad diffuse room light. Scales with the UI.
    for offset,blur,strength in ((2.,2.,.062),(11.,15.,.11)):
        effect=pig(SHADOW,strength*depth)
        effect.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
        rect(c,x,y+offset,w,h,SHADOW,1.,r,effect)
PAD=66.
RASTER=1.5
@memo(14)
def softbox(w,h,r):
    # The penumbra is much larger than a UI point. Keep the two original
    # Gaussian kernels at a fixed density, and cache their low frequencies.
    fr=sk.Surface(ceil(RASTER*(w+2*PAD)),ceil(RASTER*(h+2*PAD)))
    q=fr.getCanvas()
    q.clear(0)
    q.scale(RASTER,RASTER)
    contact_shadow(q,PAD,PAD,w,h,r)
    return fr.makeImageSnapshot()
def shade(c,x,y,w,h,r,depth=1.):
    if depth<.003:return
    qh=max(1.,round(h))
    sh=softbox(w,qh,r)
    dh=h/qh
    paste(c,sh,x-PAD,y-PAD*dh,sh.width()/RASTER,sh.height()*dh/RASTER,depth)
