"""Movement I. The width of a question, the size of the answer."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from press import *


@lru_cache(None)
def opener_layout(route="press"):
    em=130 if route=="press" else 115
    q=words("How short can an invite get?",em,960,544,TITLE,maxw=1640)
    g=words("ggg",251,955,558,Style(445,24,-.018))
    return q,g


@lru_cache(None)
def category_layout():
    phrase=words("is a Mac launcher",116,0,0,TITLE,base=True,align=0)
    cap=words("H",116,0,0,TITLE).h
    mark=cap*578.89/75.
    gap=40
    w=mark+gap+phrase.w
    left=960-w/2
    tail=phrase.moved(left+mark+gap,540+cap/2)
    head=left+mark/2
    icon=left+75*mark/578.89
    return head,mark,tail,icon


def question(c,t,alt=False):
    q,g=opener_layout("shade" if alt else "press")
    parts=["How","short","can an","invite","get?"]
    start=[-10,-9,-5,-1,2]
    for i,(piece,s) in enumerate(zip(parts,start)):
        a=q.part(piece)
        if i==1:
            # One word presses into the paper as the question resolves.
            d=phase(t,-8,57)
            lift=math.sin(PI*d)**2
            axial=1.5*d-.54
            if d<1:
                b=a.moved(0,-6*lift)
                leaf(c,b,LETTER_RED,depth=21*lift,yaw=(-.095*lift,.21*lift),
                     twist=(-.065*lift,.24*lift),wave=-.10*lift,curl=.18*lift,
                     mark=.27*lift,phase0=axial,shade=lift,shadow=.135*lift,edge=1.65*lift,rake=(d,.33*lift),face_size=258)
            else:
                a.draw(c,LETTER_RED)
        elif i==3 and t>40:
            d=phase(t,40,82)
            p=math.sin(PI*d)**3
            if p>.01:
                leaf(c,a.moved(0,-7*p),INK,depth=13*p,twist=(.024*p,.25*p),rise=.04*p,wave=.076*p,
                     curl=.22*p,phase0=.65-d,shade=p,rake=(1-d,.30*p),shadow=.14*p,edge=1.4*p,face_size=258)
            else:a.draw(c,INK)
        elif alt:
            reveal(c,a,t,s,s+15,INK)
        else:
            press(c,a,INK,release(t,s,s+11))
    if t<15 or t>68:
        # A low grazing shadow accompanies the pressure, always clipped to the page.
        p=1-smooth(t,0,15) if t<15 else smooth(t,68,84)
        if p>.001:
            rect(c,0,0,W,H,linear((0,0),(480,950),[(0,0x423126,.046*p),(.55,PAPER,0),(1,PAPER,0)]))


def squeeze(c,t,alt=False):
    q,g=opener_layout("shade" if alt else "press")
    target=list(g.letters())
    sources=(q.part("How short"),q.part("can an invite"),q.part("get?"))
    for j,(a,b) in enumerate(zip(sources,target)):
        begin=81+5*j
        stop=101+7*j
        p=spine(t,begin,stop,.46,2.52,3.38)
        cx,cy=a.center
        bx,by=b.center
        new=102+10*j
        if p<1:
            left,top,right,bottom=a.box
            x=mix(cx,bx,p)
            extent=(a.w*.5+a.h*.7)*(1-p)
            c.save()
            facet(c,x-extent,x+extent,.78,cy)
            dx=(bx-cx)*p*.72
            if j==0:
                q.part("How").draw(c,INK,dx=dx)
                q.part("short").draw(c,RED,dx=dx)
            elif j==2:
                # The g in the question is already the first ink in the solution.
                a.part("et?").draw(c,INK,dx=dx)
                old=a.part("g")
                old.draw(c,color(INK,RED,p),dx=dx)
            else:a.draw(c,INK,dx=dx)
            c.restore()
        u=phase(t,new-11,new)
        if u>0:
            pop=math.sin(phase(t,new-9,new+8)*PI)
            b0=b.posed(bx+mix((cx-bx)*.21,0,release(t,new-11,new)),by-58*(1-u)**2,.58+.42*catch(t,new-11,new+3,.092))
            if u<1:
                # Fresh cut from the inner edge. The ink appears exactly once.
                w=b0.w*.5+b0.h*.41
                x,y=b0.center
                k=release(t,new-11,new)
                c.save()
                facet(c,x-k*w,x+k*w,.7,y)
                relief(c,b0,RED,pop)
                c.restore()
            else:relief(c,b0,RED,pop*.83)


def turn_to_name(c,t):
    _,g=opener_layout()
    head,mark,tail,icon=category_layout()
    scale=mark*150/578.89/g.h
    for i,letter in enumerate(g.letters()):
        u=spine(t,133+i*1.7,151,.55,2.65,2.2)
        b=letter.posed(mix(letter.center[0],icon,u),mix(letter.center[1],540,u),mix(1,scale,u))
        weight=math.sin(PI*u)
        if i and u>.49:
            c.save()
            facet(c,icon-g.w*(1-u),icon+g.w*(1-u),.90)
        if weight>.03:
            leaf(c,b,RED,yaw=(.24*weight,.16*weight),twist=(0,-.36*weight),rise=.06*weight,
                 curl=.25*weight,shade=weight,shadow=.09*weight,rake=(1-u,.33),phase0=u,edge=1.4*weight,face_size=322)
        else:
            b.draw(c,RED)
        if i and u>.49:c.restore()


def category(c,t):
    head,mark,tail,icon=category_layout()
    start=149
    p=release(t,start,start+12,3.67)
    end=spine(t,223,246,.56)
    c.save()
    if end:
        c.translate(-96*end,0)
        facet(c,-3500,2100-2460*end,1)
    if p<1:
        c.save()
        # A full, unaltered wordmark under a moving foreground mask.
        facet(c,-2800,mix(icon,head+mark*.8,p),.83)
        signature(c,head+18*(1-p),540,mark)
        c.restore()
    else:signature(c,head,540,mark)
    for i,key in enumerate(("is a","Mac","launcher")):
        b=tail.part(key)
        reveal(c,b,t,149+i*1.75,159+i*1.5,WHITE,1,1.05,.14)
    c.restore()


def shorthand(c,t):
    q=words("that speaks shorthand.",138,960,542,TITLE)
    left=q.part("that speaks")
    right=q.part("shorthand.")
    if t<249:
        c.save()
        p=spine(t,223,246,.56)
        facet(c,2115-2556*p,3500,1)
        left.draw(c,WHITE,dx=(1-p)*75)
        c.restore()
    else:left.draw(c,WHITE)
    if t<260:
        swing_in(c,right,t,239,260,RED,24,.84,1)
    elif t<299:
        u=phase(t,260,299)
        pulse=math.sin(PI*u)**3
        leaf(c,right,RED,yaw=(.047*pulse,-.077*pulse),twist=(-.055*pulse,.22*pulse),mark=.37*pulse,
             wave=-.055*pulse,rise=.05*pulse,curl=.12*pulse,phase0=1.32*u-.64,
             shade=pulse,rake=(u,.39*pulse),edge=1.45*pulse,face_size=244)
    else:right.draw(c,RED)


def opening(c,t,opt="press"):
    alt=opt=="shade"
    if t<149:
        rect(c,-10,-10,W+10,H+10,ink(PAPER))
        if t<81:question(c,t,alt)
        elif t<133:squeeze(c,t,alt)
        else:turn_to_name(c,t)
    else:
        rect(c,-10,-10,W+10,H+10,ink(BLACK))
        if t<246:category(c,t)
        if t>=223:shorthand(c,t)
