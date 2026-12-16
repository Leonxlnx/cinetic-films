"""Private alternative for the ordering beat. Uses the approved edition only as input."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
PROJECT=EX.parent/"earlier" if (EX.parent/"earlier"/"FROZEN.json").exists() else EX.parent
sys.path.insert(0,str(EX.parent.parent))
import guard
guard.gentle()
sys.path.insert(0,str(PROJECT))
sys.path.insert(0,str(EX))

from dataclasses import dataclass
import cv2
cv2.setNumThreads(1)
import numpy as np
from plates import *
from invite import line_up,sheet_edge
from last import signature_film
from leaf import draw_grid
from curve_lens import as_paint
import transfer

NAVY=0x323236
TAG=Style(445,32,-.019)
SILVER=0xD4D4D6


@dataclass(frozen=True)
class Pair:
    top:str
    bottom:str
    size:float
    syntax_size:float
    gap:float

    @property
    def strings(self):return self.top,self.bottom


PAIRS={
    "margin":Pair("Latest","Previous",117,113,88),
    "couplet":Pair("Latest copy","Previous copy",94,103,92),
    "copied":Pair("Copied last","Copied first",98,107,82),
}


@lru_cache(maxsize=10)
def pair_origins(key):
    p=PAIRS[key]
    wide=words(p.bottom,p.size,0,0,TAG).w
    code=token(1)[1]
    syntax_length=code.w*p.syntax_size/code.size
    code_left=.5*(W+wide+p.gap-syntax_length)
    value_left=.5*(W+wide+p.gap-plate(1).w)
    return code_left,value_left


def left(key,t,i,live=True):
    a,b=pair_origins(key)
    # The change of measure on the paper pulls the words toward the margin.
    p=spine(t,1622+i*6,1679+i*7,.46,2.1,3.8)
    return a+(b-a)*p*(1. if live else .18)


def tag(key,t,i):
    p=PAIRS[key]
    shift=left(key,t,i)-p.gap
    return words(p.strings[i],p.size,shift,plate(i).center[1]-1,TAG,None,1)


def stated(c,t,i,key):
    """Two lines of real syntax, with a square opening reserved for the next pair."""
    a,q,z=token(i)
    p=PAIRS[key]
    base=plate(i).center[1]
    n=spine(t,1573+i*5,1603+4*i,.45,2.35,3.29)
    aim=left(key,t,i,False)
    k=p.syntax_size/q.size
    x=mix(q.center[0],aim+q.w*k*.5,n)
    y=mix(q.center[1],base,n)
    draw_token(c,q.posed(x,y,1+(k-1)*n))
    if t<1589:
        # Keep each piece of the invitation whole until the new register opens.
        away=spine(t,1572+i,1587+i,.56,2.04,2.03)
        strength=math.cos(away*PI*.5)
        for word in (a,z):
            if word.w<1:continue
            cd=word.center[1]
            word.draw(c,0xC6C6C8,1-smooth(away,.74,1.),dy=(660-cd)*away,
                      dx=(-45 if i==0 else 31)*away,sx=1-.12*away,sy=strength)


def origin_pair(c,t,key):
    """One 'copy' occupies the gap for a beat, then prints a copy of itself."""
    if t<=1585:return
    q=tag(key,1607,0)
    if key=="couplet":q=q.part("copy")
    elif key=="copied":q=q.part("Copied")
    else:q=None
    shared=q is not None
    d=spine(t,1585,1592,.41,2.,2.34)
    if t<1592 and shared:
        s=q.posed(cy=661,scale=1+.088*(1-d))
        s.draw(c,WHITE,alpha=smooth(d,0,.4),sx=.91+.09*d,sy=math.sin(d*PI*.5))
        return
    for i in range(2):
        whole=tag(key,t,i)
        sign=2*i-1
        if t>=1613:
            whole.draw(c,SILVER)
            continue
        if shared:
            shared_word="copy" if key=="couplet" else "Copied"
            portion=whole.part(shared_word)
            p=spine(t,1592,1609,.443,2.12,3.52)
            ang=math.sin(PI*p)
            h=sign*ang*(1.-p)
            show=portion.posed(cx=mix(q.center[0],portion.center[0],p)+h*24,
                               cy=mix(661.,portion.center[1],p),scale=1-.108*ang)
            # A single physical middle cut. It keeps overlapped letters
            # from forming a double exposure while the two layers separate.
            c.save()
            clip(c,0,664 if i else 315,1920,991 if i else 664)
            show.draw(c,color(WHITE,SILVER,p),angle=h*12)
            c.restore()
            incoming=whole.part(whole.text.split()[0 if key=="couplet" else 1])
        else:incoming=whole
        if t>=1588:
            count=len(incoming.text)
            for k,letter in enumerate(incoming.letters()):
                rank=(k if key=="copied" else count-k-1)
                a=(1594 if shared else 1587)+i*2+rank*.77
                b=a+(11.25 if shared else 16.3)
                p=spine(t,a,b,.377,2.25,3.03)
                if p<=0:continue
                origin_y=incoming.center[1]-sign*87
                z=math.sin(p*PI)
                bright=math.sin(.5*PI*p)
                dx=(32 if key!="copied" else -24)*(1-p)
                letter.draw(c,color(WHITE,SILVER,p),smooth(p,0,.23),
                    dx=dx,dy=origin_y*(1-p)+incoming.center[1]*p-incoming.center[1],
                    sx=1-.08*z,sy=bright,angle=sign*5*z,origin=incoming.center)


def under(c,t,key):
    led(c,t,mode="C")
    if t>=1583:title_fill(c,t,True)
    for i in range(2):stated(c,t,i,key)
    origin_pair(c,t,key)


@lru_cache(maxsize=18)
def skin_tag(s,sz):
    imp=words(s,sz,0,0,TAG)
    l,u,r,d=imp.box
    x=math.floor(l-6)
    y=math.floor(u-6)
    scale=1.6
    w,h=math.ceil((r+6-x)*scale),math.ceil((d+6-y)*scale)
    field=np.zeros((h,w,4),np.uint8)
    scene=skia.Surface(field,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=scene.getCanvas()
    c.scale(scale,scale)
    c.translate(-x,-y)
    imp.draw(c,NAVY)
    return x,y,w,h,scale,as_paint(field)


def printed_tag(c,q,base,n,radius):
    """An ink line appearing on the opposite face of a still rolling sheet."""
    x,y,w,h,k,paint=skin_tag(q.text,q.size)
    x+=q.center[0]
    y+=q.center[1]
    # The top of the printed line follows the curve of the moving stock.
    lo=x-960
    hi=lo+w/k
    if max(lo*n[0],hi*n[0])+(y-base+h/k)*n[1]+radius<0:
        q.draw(c,NAVY)
        return
    if min(lo*n[0],hi*n[0])+(y-base)*n[1]>1.1:return
    col=1+math.ceil(w/k/5.5)
    row=1+math.ceil(h/k/4.7)
    a=np.linspace(x,x+w/k,col,dtype=np.float32)[None,:]
    b=np.linspace(y,y+h/k,row,dtype=np.float32)[:,None]
    d=(a-960)*n[0]+(b-base)*n[1]+radius
    z=np.clip(d/radius,0,1)
    theta=z+(PI/2-1)*z*z
    shift=radius*(np.sin(theta)-np.maximum(d/radius,0))
    xy=np.empty((row,col,2),np.float32)
    xy[:,:,0]=a+shift*n[0]
    xy[:,:,1]=b+shift*n[1]
    light=np.rint(255*(1.-.49*np.sin(theta)**3)).astype(np.uint32)
    tint=np.uint32(0xff000000)+(light<<16)+(light<<8)+light
    draw_grid(c,xy,paint,tint.ravel().tolist(),w,h)


def printed(c,t,key,i):
    q=plate(i)
    a,b=((1651,1679),(1672,1720))[i]
    p=spine(t,a,b,.50,2.1,2.4)
    h=math.sin(PI*phase(t,b-1,b+24))**2
    if key in PAIRS:
        tag(key,t,i).draw(c,NAVY)
        q=q.moved(left(key,t,i)-q.box[0])
    die(c,q,p,h*1.62,"A")


def material(c,t,key):
    if t<1601:return under(c,t,key)
    if t>=1668:
        c.clear(argb(PAPER))
        heading(c,t,key)
        for i in range(2):printed(c,t,key,i)
        return
    if key in PAIRS:under(c,t,key)
    else:old(c,t,"C")
    y,n,lhs,rhs,radius=stock_pose(t)
    outline=path([(-6,-8),(1926,-8),(1926,rhs),(-6,lhs)])
    cast=linear((960,y),(960+n[0]*117,y+n[1]*117),[(0,0,.68),(.18,0,.36),(.44,0,.124),(1,0,0)])
    c.drawPath(path([(-6,lhs),(1926,rhs),(1926,rhs+145),(-6,lhs+145)]),cast)
    floor=linear((960-n[0]*radius,y-n[1]*radius),(960,y),
        [(0,PAPER),(.17,0xF9F8F5),(.48,0xFFFFFF),(.74,0xF1EFEB),
         (.91,0xD6D1CA),(.971,0xC4BDB3),(1,0x9E988D)])
    c.save()
    c.clipPath(outline,skia.ClipOp.kIntersect,True)
    rect(c,-4,-4,W+4,H+4,floor)
    if key in PAIRS or t<1653:pressed_title(c,t,"A",y,n,radius,"bind")
    else:heading(c,t,key)
    for i in range(2):
        dx=0.
        if key in PAIRS:
            printed_tag(c,tag(key,t,i),y,n,radius)
            dx=left(key,t,i)-plate(i).box[0]
        c.save()
        c.translate(dx,0.)
        # Rotating the actual printed row about the same physical seam
        # requires moving its local intercept as well as translating its ink.
        around(c,t,i,"A",y-n[0]*dx/n[1],n,radius)
        c.restore()
    c.restore()
    lip(c,y,n,lhs,rhs,"shine")


def panel2(c,t,side,key):
    lower=side>0
    p=spine(t,1736+lower*3,1789-lower*6,.39,2.4,3.83)
    if p>=.999:return
    g=664
    h=g+side*(552 if lower else 754)*p
    lift=math.sin(PI*p)
    bend=side*33*lift
    skew=24*lift
    edge=sheet_edge(h,bend,skew)
    contact=spine(t,1727,1740) if t<1740 else 1-smooth(t,1774,1784)
    if contact>.002:
        c.save()
        for j,gain in ((34,.025),(17,.047),(7,.071)):
            k=lift*(.29+lift)
            c.translate(0,-side*j*.11*k)
            c.drawPath(edge,ink(0x371F18,gain*contact*j/34,j*k+1,j*.16*lift))
        c.restore()
    far=1233 if lower else -85
    boundary=skia.Path(edge)
    boundary.lineTo(1964,far)
    boundary.lineTo(-44,far)
    boundary.close()
    c.save()
    c.clipPath(boundary,skia.ClipOp.kIntersect,True)
    rect(c,-3,-3,W+3,H+3,ink(PAPER))
    c.translate(0,h-g+side*31*lift)
    if not lower:heading(c,t,key)
    printed(c,t,key,int(lower))
    c.restore()
    if contact>.002:
        c.drawPath(edge,ink(0xB4ACA0,.62*contact,1.22+3.1*lift))
        at(c,0,side*(1.54+1.6*lift))
        c.drawPath(edge,ink(WHITE,.93*contact,1.2+1.4*lift))
        c.restore()


def depart(c,t,key):
    c.clear(argb(SNOW))
    p=spine(t,1740,1787,.43)
    q=line_up().moved(0,122*(1-p))
    q.part("Type those").draw(c,INK)
    q.part("three").draw(c,REG)
    q.part("letters.").draw(c,INK)
    panel2(c,t,-1,key)
    panel2(c,t,1,key)

def heading(c,t,key):
    if key in PAIRS or t<1653:return title_fill(c,t,False)
    if key in transfer.TURNS:return transfer.title(c,t,key)
    old=plate(2)
    new=words("Most recent first.",149,960,255,TITLE,1515)
    piece=old.part("fi")
    target=new.part("fi")
    if t<=1679:
        p=spine(t,1653,1679,.493,2.1,2.84)
        flight=piece.toward(target,p)
        arc=math.sin(PI*p)
        if t<1667:
            u=spine(t,1653,1667,.48,2.8,2.15)
            c.save()
            clip(c,0,161,W,368)
            old.span(2,old.text.index("blanks")).draw(c,INK,dy=209*u)
            old.part("blanks.").draw(c,REG,dy=209*u)
            c.restore()
        for i,tok in enumerate(("Most","recent","rst.")):
            a=1659+3*i
            reveal(c,new.part(tok),t,a,a+14,INK if i<2 else REG,1,1.4,.03)
        flight.draw(c,color(INK,REG,p),dy=-129*arc,angle=-12*math.sin(PI*2*p),sx=1+.25*arc,sy=1+.25*arc)
    else:
        new.part("Most recent").draw(c,INK)
        new.part("first.").draw(c,REG)


def draw(c,t,key="couplet"):
    if key=="approved" or t<(1572 if key in PAIRS else 1653) or t>=1789:
        return signature_film(c,t,mode="leaflet")
    if key not in (*PAIRS,"first",*transfer.TURNS):raise ValueError(key)
    c.clear(argb(BLACK))
    if t<1727:return material(c,t,key)
    return depart(c,t,key)
