"""Alternate opening studies. Three adjacent portions of one real inscription
turn around a common diagonal. The three contacts come from the score.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from shorten import *
from leaf import draw_grid


@lru_cache(None)
def runs():
    q,g=opener_layout()
    clauses=(q.part("How short"),q.part("can an invite"),q.part("get?"))
    l1,r1=(a.box[2] for a in clauses[:2])
    l2,r2=(a.box[0] for a in clauses[1:])
    fields=(-345,(l1+l2)/2,(r1+r2)/2,2265)
    targets=tuple(g.letters())
    distance=(targets[-1].center[0]-targets[0].center[0])*.5
    return clauses,fields,targets,distance


@lru_cache(4)
def inscription(index):
    phrases,fields,_,_=runs()
    phrase=phrases[index]
    l,t,r,d=phrase.box
    x,y=math.floor(l-4),math.floor(t-4)
    w=math.ceil(r+3)-x
    h=math.ceil(d+3)-y
    factor=1.6
    xr,yr=math.ceil(w*factor),math.ceil(h*factor)
    sheet=skia.Surface(xr,yr)
    c=sheet.getCanvas()
    c.clear(0)
    c.scale(factor,factor)
    c.translate(-x,-y)
    if index==0:
        phrase.part("How").draw(c,INK)
        phrase.part("short").draw(c,LETTER_RED)
    else:phrase.draw(c,INK)
    image=sheet.makeImageSnapshot()
    shader=image.makeShader(skia.TileMode.kDecal,skia.TileMode.kDecal,skia.SamplingOptions(skia.FilterMode.kLinear))
    paint=skia.Paint(Shader=shader,AntiAlias=True)
    return (xr,yr,x,y,factor,paint)


def roll_ink(c,i,l,r,k,p):
    if p>.999 or r-l<2:return
    q,edges,_,_=runs()
    a,b=edges[i:i+2]
    xp,yp,x0,y0,factor,paint=inscription(i)
    step=8
    nx,ny=3+int(xp/factor/step),7
    z=np.linspace(x0,x0+xp/factor,nx,dtype=np.float32)[None,:]
    u=((z-a)/(b-a))
    y=np.linspace(y0,y0+yp/factor,ny,dtype=np.float32)[:,None]-540
    bend=math.sin(PI*p)
    shift=bend*(.30*u*(1-u)-.072*np.sin(PI*2*u))
    # Half a broad reflection rolls over the text. The surface turns in
    # both dimensions, retaining enough contrast to see which words moved.
    roll=np.sin(PI*u)*.068
    z1=540+y*(1-.18*k+.063*bend*(u-.5))+17*bend*(roll+u-.5)
    z2=z1-540
    w=(r-l)*(u+shift)
    coords=np.empty((ny,nx,2),np.float32)
    coords[:,:,0]=l+w+k*z2
    coords[:,:,1]=z1
    ring=np.exp(-np.power((u-(1.4*p-.16))*8,2))
    alpha=np.clip((1-.44*smooth(p,.037,.54))*(1-smooth(p,.37,.693))*(1.-ring*.46*bend),0,1)
    count=np.broadcast_to(np.rint(alpha*255).astype(np.uint32),(ny,nx))
    cols=((count<<24)|0x00FFFFFF).ravel().tolist()
    draw_grid(c,coords,paint,cols,xp,yp)


def field_shading(l,r,k,p,version):
    q=smooth(p,.045,.51)
    v=math.sin(PI*p)**1.17
    edge=color(PAPER,0x927F78,.38*q+.38*v)
    inside=color(PAPER,0x9B8B8A,.52*v+.19*q)
    dark=color(PAPER,0xF9AEA8,v*.50 if version=="punch" else .19*v)
    glint=color(PAPER,0xFFFFFF,min(1,q*2))
    bright=color(PAPER,0xD5D4D3,.58*q+.38*v)
    stops=[(0,edge),(.026,inside),(.081,dark),(.129,glint),(.24,bright),
           (.59,color(PAPER,0xE2DFDE,.75*v)),(.91,glint),(.95,PAPER),(1,edge)]
    if version=="light":
        stops=[(0,edge),(.05,glint),(.47,bright),(.94,glint),(1,inside)]
    h=(r-l)/(1+k*k)
    return linear((l,540),(l+h,540-k*h),stops)


def edge(c,l,r,k,p,version):
    if p<.018:return
    w=r-l
    hair=1.8 if version=="light" else 4.9
    weight=smooth(p,.02,.56)
    red=color(0xEEC6BB,RED,weight)
    if version=="punch":hair+=12.33*math.sin(PI*phase(p,.5,.96))**2
    sh=min(hair*weight,w*.11)
    if sh<.09:return
    line(c,l-553*k+sh*.5,-13,l+553*k+sh*.5,1093,red,sh/(1+k*k)**.5,.9)
    line(c,l-553*k+sh,-13,l+553*k+sh,1093,WHITE,1.18,weight)


def panels(c,t,version):
    # The intervals are convex combinations of adjacent old intervals and inset
    # new intervals. The common slant therefore cannot make two faces cross.
    q,edges,dest,spacing=runs()
    p=spine(t,77,104,.526,2.77,2.75)
    shear=.994*smooth(p,0,.81)
    z=spine(t,113,124,.65)
    shear*=1-.14*z
    if p<.025:
        # Keep the initial joint clean until its physical width is measurable.
        c.clear(argb(color(PAPER,BLACK,smooth(p,.0,.025))))
    for i,letter in enumerate(dest):
        a,b=edges[i:i+2]
        target=letter.center[0]
        settle=102+10*i
        tail=spine(t,settle-12,settle,.59,2.27,1.55)
        half=spacing*.308*(1-tail)
        l=mix(a,target-half,p)
        r=mix(b,target+half,p)
        if i==0 and t>101:
            end=1-phase(t,101,102)
            l=mix(target,l,end)
            r=mix(target,r,end)
        if r-l<.075:continue
        fraction=1-(r-l)/(b-a)
        n=clamp(fraction)
        v=548*shear
        plane=path([(l-v,-8),(r-v,-8),(r+v,1088),(l+v,1088)])
        c.drawPath(plane,field_shading(l,r,shear,n,version))
        edge(c,l,r,shear,n,version)
        if t<96:
            c.save()
            c.clipPath(plane,skia.ClipOp.kIntersect,True)
            roll_ink(c,i,l,r,shear,n)
            c.restore()


def flick(c,t,mode):
    if mode=="none" or t<101.66 or t>141:return
    q=opener_layout()[1]
    n=sum(t>=a for a in (101.66,111.66,121.66))
    a=1.-smooth(t,136,140)
    if n==1:a*=1.-smooth(t,105,107)
    elif n==2:a*=1.-smooth(t,115,117)
    if mode=="last" and n<3:return
    ink_color=RED if mode=="white" else WHITE
    from ray import caret
    caret(c,q.span(0,n).end+1,q.baseline-.345*q.size,q.size,5.9,a,ink_color)


def triple(c,t,version="light",mode="last"):
    if version=="plain" or t<77 or t>=164:return start(c,t)
    c.clear(argb(BLACK))
    pigment=WHITE if mode=="white" else RED
    if t<137:
        flanks(c,t,pigment)
        flick(c,t,mode)
        if t<123:panels(c,t,version)
        if t<84:
            # The bevel and the first fold are struck by the same raking light.
            p=smooth(t,68,84)*(1-smooth(t,77,84))
            rect(c,0,0,W,H,linear((0,0),(480,950),[(0,0x423126,.046*p),(.55,PAPER,0),(1,PAPER,0)]))
    else:
        brand_hand(c,t,pigment)
        flick(c,t,mode)
