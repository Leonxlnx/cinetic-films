"""Small visible details from the wide product view in Google's demo."""
import notebook as ui
from glyph import *
from math import cos,sin,pi
def quick_tools(c):
    # The round account outline is anonymous.
    y=40.;x=1342.
    for left,w,text in ((x,99.,'Share'),(x+112.,115.,'Settings')):
        g.rr(c,left,y-18,w,36,18,0xffffff,.435)
        g.rr(c,left,y-18,w,36,18,0xd4d8de,.96,.93)
        ui.L(c,text,left+37.,y,14.8,ui.D,520)
    g.line(c,x+17,y,x+29,y-6,1.9,ui.ink)
    g.line(c,x+17,y,x+29,y+6,1.9,ui.ink)
    for dx,dy in ((17,0),(29,-6),(29,6)):
        g.disk(c,x+dx,y+dy,2.4,ui.W)
        g.disk(c,x+dx,y+dy,2.4,ui.ink,1.,1.68)
    cx=x+135.
    points=[]
    for j in range(32):
        angle=2*pi*j/32.
        radius=7.1 if j%4 in (0,1) else 9.2
        points.append((cx+cos(angle)*radius,y+sin(angle)*radius))
    g.path(c,points,1.52,ui.ink,closed=True)
    g.disk(c,cx,y,3.1,ui.ink,1.,1.55)
    cx=x+258.
    g.disk(c,cx,y,18,0xffffff,.53)
    g.disk(c,cx,y,18,0xd4d8de,1.,1.)
    g.disk(c,cx,y-4.,3.2,ui.ink,1.,1.48)
    g.path(c,[(cx-6.7,y+6.6),(cx-6.7,y-1.6,cx+6.7,y-1.6,cx+6.7,y+6.6),
              (cx-6.7,y+6.6)],1.5,ui.ink)
def ideas(c):
    # In the launch demo these sit below the inactive composer.
    g.disk(c,750.,790.,24.,0xF1F1F1)
    g.path(c,[(742.,781.),(761.,790.),(742.,799.),(742.,781.)],2.,0xCECFD1)
    g.line(c,742.,790.,751.,790.,1.63,0xCECFD1)
    colors=(0xF3F4F7,0xADB1B5)
    for x,t in ((39.,'How does a screen produce color?'),(418.,'Why does viewing distance matter?')):
        g.rr(c,x,834.,364.,61.,14.,colors[0],1.,1.25)
        ui.L(c,t,x+18,864.,15.4,colors[1])
    g.disk(c,758.,864.,21.5,0x151515,.083,0.,5.)
    g.disk(c,758.,864.,21.,ui.W)
    g.path(c,[(755.,858.),(761.,864.),(755.,870.)],2.08,ui.ink)
def with_ideas(c):
    ui.chat(c)
    ideas(c)
if __name__=='__main__':
    p,c=ui.page(990,283,1,0xE2E9F9)
    g.xf(c,-1280,0.)
    quick_tools(c);c.restore()
    g.xf(c,19.,97.)
    g.rr(c,0.,0.,812.,176.,19.,ui.W)
    g.box(c,0.,0.,812.,176.)
    c.translate(0.,-723.)
    with_ideas(c);c.restore()
    cv.imwrite(str(F/'tools.png'),ui.result(p)[:,:,:3][:,:,::-1])

