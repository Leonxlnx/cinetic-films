"""Optical tests. Each unit pivots on a single pin. Unlike the large pieces,
the little squares recede into their own slots, clear of the common grid."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import squares
from squares import *
BASE_HINGE=squares.hinge
OPTIONS=[
    (.019,5.2,0xCACACB,0x9A9A9B,0xE2E2E2,.47,0x3D3E41),
    (.028,3.8,0xDADADB,0x707173,0xD8D8D9,.65,0x363739),
    (.026,3.15,0x919195,0x616163,0xC6C7C8,.64,0x111113),
    (.031,3.51,0x272728,0xADAFB1,0xEEEFF0,.72,0x343435),
    (.023,3.39,0xBCBDBD,0x595A5C,0xF9F9F9,.87,0x080809)
]
def tile(c,t,k,i,j,d,front,back,mode=1):
    thickness,focal,pale,dark,bright,occlusion,metal=OPTIONS[mode-1]
    u=PITCH_U
    x=i*u;y=j*u
    dx=x+.5*u;dy=y+.5*u
    h=thickness*u;F=focal*u
    a=cos(pi*d)
    b=sin(pi*d)
    r=1. if a>0. else -1.
    face=abs(a)
    bias=h+.5*u*b
    c.save()
    c.clipRect(rect(x,y,u,u))
    # A local coordinate L lies along x for the first group and -y for
    # the second. In the first half turn, the negative edge stays closest.
    def xy(l,s=0.):return (dx+l,dy+s) if not k else (dx+s,dy-l)
    def pin(l,s,z):
        depth=bias+l*b-z*a
        p=1./(1.+depth/F)
        return xy((l*a+z*b)*p,s*p)
    edge=[pin(-.5*u,v,z) for v,z in [(-.5*u,-h),(.5*u,-h),(.5*u,h),(-.5*u,h)]]
    lift=ramp(b,.0,.19)
    floor=tint(WHITE,pale,lift)
    dep=tint(floor,0x404042,.381*lift)
    c.drawRect(rect(x,y,u,u),gradient([xy(-.5*u),xy(.5*u)],[dep,floor]))
    lip=-.5*u*a
    gap=.011*u+.302*u*b
    corners=[xy(lip-gap,-.5*u),xy(lip+gap,-.5*u),xy(lip+gap,.5*u),xy(lip-gap,.5*u)]
    # Trapped light follows the leading lip down the slot. The two
    # gradients are continuous while the visible face changes sides.
    for sign in (-1.,1.):
        poly=polygon([xy(lip,-.5*u),xy(lip,.5*u),xy(lip+sign*gap,.5*u),xy(lip+sign*gap,-.5*u)])
        colors=[color(BLACK,occlusion*b*b),color(BLACK,0.)]
        shine=sk.GradientShader.MakeLinear([sk.Point(*xy(lip)),sk.Point(*xy(lip+sign*gap))],colors)
        c.drawPath(poly,sk.Paint(AntiAlias=True,Shader=shine))
    if b>.0001:
        c.drawPath(polygon(edge),gradient([edge[0],edge[-1]],[0x0B0B0C,metal,0x777779],[0.,.71,1.]))
        line0(c,edge[2],edge[3],u*.0098,WHITE,.76*b)
    if face>.0007:
        # Draw through the true projective transform onto the moving
        # printed face. Reverse both the outward normal and the local
        # reading direction at half a turn to keep the back legible.
        scale=1./(1.+(bias-h*face)/F)
        l=r*h*b*scale
        g=r*b/F*scale
        if not k:mat=(face*scale,0.,l,0.,scale,0.,g,0.,1.)
        else:mat=(scale,0.,0.,0.,face*scale,-l,0.,-g,1.)
        xf(c,dx,dy)
        c.concat(sk.Matrix.MakeAll(*mat))
        c.translate(-dx,-dy)
        c.clipRect(rect(x,y,u,u),doAntiAlias=True)
        bright=tint(WHITE,bright,b*b)
        dark=tint(WHITE,dark,b*b)
        c.drawRect(rect(x,y,u,u),gradient([xy(-.5*r*u),xy(.5*r*u)],[bright,dark]))
        c.drawPath(front if r>0 else back,paint(BLACK))
        c.restore()
    c.restore()
def render(c,event):
    mode,t,view=event
    if mode:squares.hinge=lambda *v:tile(*v[:8],mode)
    if view:frame(c,960.,540.,2.,(960.,540.))
    try:squares.total(c,t,1)
    finally:
        if view:c.restore()
        squares.hinge=BASE_HINGE
