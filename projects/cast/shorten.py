"""A three-part press for the answer. Negative space is the only fixed background."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from opening import opener_layout, category_layout, question, category, shorthand
from press import *


def flanks(c,t,pigment=RED):
    _,g=opener_layout()
    for i,letter in enumerate(g.letters()):
        k=102+10*i
        if t<k-8:continue
        p=spine(t,k-8,k+1,.49,2.1,3.2)
        hop=math.sin(PI*phase(t,k-12,k+6))**2
        q=letter.posed(letter.center[0]+22*(1-p),letter.center[1]-76*(1-p),.78+.22*p+.023*hop)
        if p<1:
            c.save()
            l,y,r,d=q.box
            x=mix(l-q.h*.7,r+q.h*.7,p)
            facet(c,-3300,x,1,q.center[1])
            q.draw(c,pigment)
            c.restore()
        else:q.draw(c,pigment)


def sheet(c,t):
    q,g=opener_layout()
    groups=(q.part("How short"),q.part("can an invite"),q.part("get?"))
    l1,r1=(a.box[2] for a in groups[:2])
    l2,r2=(a.box[0] for a in groups[1:])
    fields=(-345,(l1+l2)/2,(r1+r2)/2,2265)
    u=spine(t,77,109,.52,3.0,2.1)
    f=smooth(u,0,.72)
    skew=.998*f
    for j,(a,b,letter) in enumerate(zip(fields,fields[1:],g.letters())):
        dest=letter.center[0]
        left=mix(a,dest,u)
        right=mix(b,dest,u)
        center=mix((a+b)*.5,dest,u)
        if right-left<.23:continue
        c.save()
        facet(c,left,right,skew)
        width=right-left
        axis=(left,540)
        far=(left+width/(1+skew**2),540-skew*width/(1+skew**2))
        lit=math.sin(u*math.pi)**1.4
        field=color(PAPER,0x93908D,.48*f+.32*lit)
        glint=color(PAPER,0xFFFFFF,lit)
        edge=color(PAPER,0x454240,f)
        third=color(PAPER,0xCCC5C0,lit)
        base=linear(axis,far,[(0,edge),(.012,glint),(.17,field),(.68,third),(1,glint)])
        rect(c,-40,-40,1960,1120,base)
        if u>.035:
            c.save()
            facet(c,left,left+min(width,3.35*f),skew)
            rect(c,-40,-40,1960,1120,ink(color(0xE8DADB,RED,f)))
            c.restore()
        # The letters stay optically normal until the paper turns. At grazing incidence
        # their ink is visible only in the edge, never in the neighboring field.
        p=smooth(u,.06,.37)
        c.translate(dest*u,540)
        c.skew(skew,0)
        c.scale(1-u,1-p*.23)
        c.translate(0,-540)
        if p<1:
            if j==0:
                q.part("How").draw(c,color(INK,field,p))
                q.part("short").draw(c,color(RED,field,p))
            else:groups[j].draw(c,color(INK,field,p))
        c.restore()


def moving_letters(t,route="stock"):
    _,g=opener_layout()
    head,mark,tail,icon=category_layout()
    u=spine(t,137,153,.48,2.2,2.84)
    gg=list(g.letters())
    first=gg[0].center[0]
    scale=mix(1,mark*150/578.89/g.h,u)
    gg1=mix(first,icon,u)
    divide=mix(205,950,spine(t,148,164,.35,2.2,2.72))
    if route=="crossover":
        divide=mix(183,950,spine(t,144.5,164,.50,2.2,2.5))
    cuts=[]
    if t<153:
        for i,b in enumerate(gg):
            z=smooth(t,144-i*2.23,153-i*2.23)
            if route=="change" and i==0:z=0
            elif route=="bind" and i==0:z*=.55
            elif route=="crossover" and i==0:z*=.80
            if z>=1:continue
            center=gg1+(b.center[0]-first)*scale
            q=b.posed(center,mix(g.center[1],540,u),scale)
            extent=(q.w+q.h)*.5+2
            # The right and left clips refer to the identical global axis.
            d=540-q.center[1]
            l=center-extent+d
            r=center+extent*(1-2*z)+d
            if route=="crossover" and t>=144.5:l=max(l,divide+17.62)
            elif t>=148 and route!="stock":l=max(l,divide+(15 if route=="change" else 9.2))
            if r>l:cuts.append((q,l,r))
    return cuts,divide


def brand_hand(c,t,pigment=RED,route="crossover"):
    head,mark,tail,icon=category_layout()
    cuts,divide=moving_letters(t,route)
    for q,l,r in cuts:
        c.save()
        facet(c,l,r,1)
        q.draw(c,pigment)
        c.restore()
    if t>=(144.5 if route=="crossover" else 148):
        c.save()
        facet(c,-3800,divide,1)
        signature(c,head,540,mark)
        c.restore()
    if t>=151:
        for i,txt in enumerate(("is a","Mac","launcher")):
            b=tail.part(txt)
            reveal(c,b,t,151+i*1.1,161+i,WHITE,1,1.3,.14)


def second_clause(c,t):
    q=words("that speaks shorthand.",138,960,542,TITLE)
    left=q.part("that speaks")
    right=q.part("shorthand.")
    if t<260:
        p=release(t,238,257,3.15)
        dx=mix(960-left.center[0],0,p)
        left.draw(c,WHITE,dx=dx)
        reveal(c,right.moved(dx,0),t,244,260,RED,-1,1.25,-.15)
    else:shorthand(c,t)


def start(c,t):
    if t<77:
        rect(c,-1,-1,W+1,H+1,ink(PAPER))
        question(c,t)
        return
    rect(c,-1,-1,W+1,H+1,ink(BLACK))
    if t<132:
        flanks(c,t)
        if t<109:sheet(c,t)
    elif t<164:brand_hand(c,t)
    elif t<238:category(c,200)
    else:second_clause(c,t)
