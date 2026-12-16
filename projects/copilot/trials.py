"""Paper constructions, rendered as small vectors in the print's native gate."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from math import *
from PIL import Image
import skia as sk
from ink import mix,tint,paint
BG=0x080C10
palettes=[
    ((0x0F2A20,0x12BE44,0xB4FF67,0xEDFFAD),(0x150934,0x6546F4,0xCE95FF,0xFBDAFF)),
    ((0x011824,0x00774C,0x2EFFA8,0xE2FFE8),(0x12092B,0x4B1CC2,0xAC6DFF,0xE3DEFF)),
    ((0x1C2514,0x427A09,0xBEFF19,0xFFF9B0),(0x071421,0x204FD6,0x36B8FF,0xB7F0F6)),
]
def grad(c,pts,a,b,col,pos=None,edge=0):
    p=sk.Path().moveTo(*pts[0])
    for q in pts[1:]:
        if len(q)==2:p.lineTo(*q)
        else:p.cubicTo(*q)
    p.close()
    ink=paint()
    ink.setShader(sk.GradientShader.MakeLinear([a,b],[x|0xff000000 for x in col],pos))
    c.drawPath(p,ink)
    if edge:c.drawPath(p,paint(edge,.70,1.1))
def arch(c,n,s,col,mode):
    d,m,h,w=col
    for j in range(n):
        def xy(i,z,lift=False):
            u=(j+i)/n
            a=(u-.5)*pi
            x=(u-.5)*1070.
            p=.50+.5*cos((2*u-.05)*2*pi)
            if mode==0:
                x=x*(1+.35*z)+100*sin(2*a)*z
                y=z*(191+202*cos(a))+(35*lift-22)*z
                return x+960,540+s*y
            if mode==1:
                x=x*(1+.4*z)+123*cos(a*3.1)*z
                y=z*(170+253*p)+60*lift*z
                return x+960,540+s*y+58*sin(a*2)
            if mode==2:
                x=x*(1+.10*z)-223*sin(2*a+.55)*z
                y=z*(160+138*cos(a)+114*p)+40*lift*z
                return x+960,540+s*y+95*sin(2*a+.04)
            if mode==3:
                b=(u-.5)*2.65
                x=x*(.27+.38*z)+(360+110*lift)*sin(b)*z
                y=z*(415+50*(lift-1))*cos(b)
                return x+960,540+s*y-55*cos(a*2)
        a,b,hg=xy(0,0),xy(1,0),xy(.5,0)
        e,f,r=xy(0,1),xy(1,1),xy(.5,1,1)
        p=.5+.5*cos(((j+.5)/n)*2*pi)
        hi=tint(h,w,p*.76)
        grad(c,[a,hg,r,e],hg,r,[d,m,h,hi],[0,.32,.72,1],w)
        grad(c,[hg,b,f,r],r,hg,[tint(m,h,.36),m,d,tint(d,m,.22)],[0,.24,.79,1],m)
def tabs(c,n,s,col,mode):
    d,m,h,w=col
    for j in range(n):
        u=(j+.5)/n;p=.5+.5*cos((u-.1)*2*pi)
        a,b,cw=(u-.5)*1220+960,540+52*sin((u-.5)*2*pi),1260/n
        if mode==4:
            phi=180*cos(2*pi*u+.56)
            q=124+315*abs(sin(pi*u*1.1-.12))**.6
            dx,dy=.7*cw*cos(pi*u),.8*cw*sin(pi*u)
        if mode==5:
            phi=(u-.5)*550
            q=128+311*sin(pi*u)
            dx,dy=60*cos(pi*u),68*sin(pi*u)
            a=960+(u-.5)*795
            cw=820/n
        if mode==6:
            phi=260*cos(5.2*u-.8)
            q=190+239*abs(sin(4.4*u-.62))**1.8
            dx,dy=(.9-1.6*u)*cw,.65*cw
        if mode==7:
            phi=140*cos(pi*2*u)
            q=335-115*cos(pi*2*u-.45)
            dx,dy=.3*cw,.5*cw
        start=a-cw*.44,b
        end=a+phi,b+s*q
        hi=tint(h,w,p*.46)
        grad(c,[start,(a+cw*.44,b),(end[0]+.48*cw,end[1]),(end[0]-.48*cw,end[1])],start,end,[d,m,h,hi],[0,.4,.94,1],w)
        grad(c,[(a+cw*.44,b),(a+cw*.44+dx,b-s*dy),(end[0]+.48*cw+dx,end[1]-s*dy),(end[0]+.48*cw,end[1])],start,end,[d,d,m,hi],[0,.2,.77,1])
def render(mode,n1=12,n2=12,palette=0):
    surf=sk.Surface(960,540)
    c=surf.getCanvas()
    c.clear(0xff000000|BG);c.scale(.5,.5)
    c.translate(960,540);c.scale(.92,.92);c.translate(-960,-540)
    for n,s,col in zip([n1,n2],[-1,1],palettes[palette]):
        (arch if mode<4 else tabs)(c,n,s,col,mode)
    return Image.fromarray(surf.makeImageSnapshot().toarray()[:,:,[2,1,0]])
if __name__=='__main__':
    out=Image.new('RGB',(960,1080))
    for mode in range(8):
        budget(ROOT)
        im=render(mode,palette=mode%2)
        out.paste(im.resize((480,270),Image.Resampling.LANCZOS),(mode%2*480,mode//2*270))
    out.save(ROOT/'research/arch-a.jpg',quality=97,subsampling=0)
