"""Movement V. A real placeholder and the word that fits through its opening."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from editor import *


REG=0xD63E43
BRACES=0x67B6FF


@lru_cache(2)
def token(i):
    text=SNIPPET_LINES[i]
    q=words(text,122,960,611+183*i,UI_TEXT,1604,.5,True)
    lo,hi=text.index("{"),text.rindex("}")+1
    return q.span(0,lo),q.span(lo,hi),q.span(hi)


def led(c,t,old=True,mode="C"):
    if t<1511 and mode=="C":announced(c,t,mode)
    q=words("Let Clipboard History",126,960,267,TITLE,1618)
    if mode=="C" and t<1526:
        p=release(t,1501,1525,2.4)
        if p>0:
            c.save()
            clip(c,0,168,W,363)
            q.draw(c,WHITE,dy=206*(1-p))
            c.restore()
    elif t<1575:q.draw(c)
    elif t<1598:
        c.save()
        clip(c,0,163,W,367)
        for i,k in enumerate(("Let","Clipboard History")):
            p=push(t,1575+i*4,1591+i*4,2.1)
            q.part(k).draw(c,WHITE,1-smooth(p,.52,.73),dy=-203*p)
        c.restore()


def save_open(c,t):
    # The white rim catches the press and parts along the gap between the lines.
    if t<1498:
        return shift(c,t)
    if t>=1528:return
    p=spine(t,1498,1528,.28,2.6,3.8)
    ex=release(t,1498,1514)
    h=35*BUTTON.k
    w=144*BUTTON.k
    cy=662
    r=h/2
    for i,sign in enumerate((-1,1)):
        c.save()
        c.translate(0,sign*p*174)
        clip(c,0,0 if i==0 else cy,W,cy if i==0 else H)
        w0=w+(1720-w)*p
        l=960-w0/2
        y=cy-r
        rect(c,l,y,l+w0,y+h,ink(WHITE,.23*(1-ex)),r)
        rect(c,l,y,l+w0,y+h,ink(WHITE,.44*(1-ex),.87*BUTTON.k),r)
        if p<.4:
            BUTTON.enter(c)
            z=clamp(1-p*3.47)
            ui(c,"Save Snippet",12.23,611.79,449,WHITE,UI_TEXT,z)
            key(c,703,449,"cmd",.60*z)
            key(c,723,449,"return",.60*z)
            c.restore()
        c.restore()


def draw_token(c,q,color1=WHITE,color2=BRACES):
    n=len(q.text)
    q.span(0,1).draw(c,color2)
    q.span(1,n-1).draw(c,color1)
    q.span(n-1).draw(c,color2)


def syntax(c,t,i,method="cover"):
    a,q,z=token(i)
    arrive=spine(t,1504+4*i,1532+4*i,.41,2.38,3.29)
    if arrive<=.001 and method!='cover':return
    fixed=spine(t,1572+7*i,1603+7*i,.49,2.6,3.3)
    p=spine(t,1573+7*i,1610+5*i,.49)
    sign=1 if i else -1
    dy=sign*(1-arrive)*130
    c.save()
    if arrive<1:
        if method=="inside":
            center=662+sign*(116+108*arrive)
            radius=830*arrive
            clip(c,960-radius,662 if i else center-130,960+radius,center+130 if i else 662)
        else:
            # Printed lines are already waiting below the opening control.
            # Its two real edges expose them. Keep one clear line of lead.
            rise=spine(t,1498,1528,.28,2.6,3.8)
            throat=174*rise
            if method=="cover":
                dy=sign*22*(1-arrive)**1.55
                throat-=min(throat,28.*(1-smooth(t,1506,1517)))
            if throat<15.1:
                c.restore()
                return
            clip(c,0,677 if i else 662-throat,W,662+throat if i else 647)
    n=q.posed(cx=mix(q.center[0],960,p),cy=q.center[1]-dy,scale=1+.09*p)
    if fixed<.999:
        c.save()
        clip(c,0,421+183*i,W,654+183*i)
        for x in (a,z):
            x.draw(c,color(WHITE,0xC6C6C8,arrive),1-smooth(fixed,.03,.41),dy=-dy-203*fixed,dx=31*fixed)
        c.restore()
    draw_token(c,n)
    c.restore()


@lru_cache(3)
def plate(i):
    if i==2:return words("fill in the blanks.",149,960,255,TITLE,1515)
    return words(values()[1-i],(165,165)[i],960,558+207*i,TITLE,1580)


def die(c,q,p,height,variant):
    """The cut bears the same contours and countershapes as the actual punch.
    Cover words move below that surface until it is time to clear the aperture.
    """
    col=REG if variant=="A" else INK
    if p>=.999 and height<=.002:return q.draw(c,col)
    l,u,r,d=q.box
    throat=1-p
    depth=q.h*(.111*throat+.013)
    # The upper and lower edges sit physically on the surface.
    q.draw(c,0xFFFFFF,.89*throat,dx=1.6,dy=3.1)
    q.draw(c,0x9E9991,.96*throat,dx=-1.05,dy=-1.3)
    q.draw(c,paint=linear((l,u),(l,d),[(0,0x2F292A),(.54,0x514849),(1,0x2A2224)]))
    c.save()
    c.clipPath(q.screenpath(),skia.ClipOp.kIntersect,True)
    if variant=="A":
        # The same bronze-red letters move underneath the holes before rising.
        q.draw(c,paint=linear((l,u),(l,d),[(0,0x721B1C),(.6,0xC02628),(1,0x9F2327)]),
               dx=-.72*depth,dy=-.93*depth)
        k=mix(l-.77*q.h,r+2.29*q.h,p)
        c.save()
        facet(c,-3800,k,.88,q.center[1])
        reach=1.58*q.h/(1.+.88*.88)
        face=linear((k-reach,q.center[1]+.88*reach),(k,q.center[1]),
                      [(0,col),(.31,0xE04345),(.55,0xFF8F80),(.85,0xE84B4C),(1,0xC8343A)])
        q.draw(c,paint=face)
        c.restore()
    else:
        q.draw(c,0xB23C40,dx=.69*depth,dy=depth)
        # One incoming typographic plate exactly registers with its cut at contact.
        q.draw(c,col,dx=q.h*.82*throat,dy=q.h*1.1*throat)
    c.restore()
    if height>.001:relief(c,q,col,height)


def title_fill(c,t,dark):
    q=plate(2)
    colors=(WHITE,RED) if dark else (INK,REG)
    if t<1612:
        for i,k in enumerate(("fill in","the blanks.")):
            reveal(c,q.part(k),t,1583+4*i,1604+4*i,colors[0],1,1.26,.04)
        return
    q.part("fill in the").draw(c,colors[0])
    q.part("blanks.").draw(c,colors[1])


def old(c,t,mode):
    if t<1599:led(c,t,mode=mode)
    if t>=1583:title_fill(c,t,True)
    if t<1528:save_open(c,t)
    for i in range(2):syntax(c,t,i)


def stock(c,t,variant):
    rect(c,-2,-2,W+2,H+2,ink(PAPER))
    title_fill(c,t,False)
    for i in range(2):
        t0=(1625,1665)[i]
        t1=(1679,1720)[i]
        p=spine(t,t0,t1,.53,2.01,2.51)
        height=math.sin(PI*phase(t,t1-1,t1+24))**2
        q=plate(i)
        die(c,q,p,height*1.62,variant)


def blank(c,t,variant="A",mode="C",curved=True):
    if t<1498:return assignment(c,t,"anchor-fold" if mode=="C" else mode)
    c.clear(argb(BLACK))
    if curved and t>=1601:return paper(c,t,variant,mode)
    if t<=1601:return old(c,t,mode)
    if t>=1668:return stock(c,t,variant)
    # Material edge. A mild angle lets the earlier copy stay visible for longer.
    p=phase(t,1601,1668)
    y=mix(-351,1431,p)
    slope=.28
    lip=2.4+5.2*math.sin(PI*p)
    x0=-3
    x1=W+3
    y0=y-slope*960
    y1=y+slope*960
    old(c,t,mode)
    dx=-(y1-y0)/(x1-x0)
    reach=lip*3.6/(1+dx*dx)
    c.drawPath(path([(x0,y0),(x1,y1),(x1,y1+lip*3.6),(x0,y0+lip*3.6)]),
               linear((x0,y0),(x0+dx*reach,y0+reach),[(0,0,.46),(1,0,0)]))
    c.save()
    c.clipPath(path([(x0,-2),(x1,-2),(x1,y1),(x0,y0)]),skia.ClipOp.kIntersect,True)
    stock(c,t,variant)
    c.restore()
    line(c,x0,y0+lip*.39,x1,y1+lip*.39,0xB7ABA0,lip,.94)
    line(c,x0,y0-lip*.19,x1,y1-lip*.19,WHITE,1.5)


def pause_ink(c,i,variant):
    if i==2:return title_fill(c,1668,False)
    die(c,plate(i),0,0,variant)


@lru_cache(6)
def surface_skin(i,variant):
    q=plate(i)
    l,u,r,d=q.box
    x,y=math.floor(l-7),math.floor(u-7)
    w=math.ceil(r+7)-x
    h=math.ceil(d+7)-y
    factor=1.64
    W0,H0=math.ceil(w*factor),math.ceil(h*factor)
    surface=skia.Surface(W0,H0)
    target=surface.getCanvas()
    target.clear(0)
    target.scale(factor,factor)
    target.translate(-x,-y)
    pause_ink(target,i,variant)
    image=surface.makeImageSnapshot()
    shader=image.makeShader(skia.TileMode.kDecal,skia.TileMode.kDecal,skia.SamplingOptions(skia.FilterMode.kLinear))
    return W0,H0,x,y,factor,skia.Paint(Shader=shader,AntiAlias=True)


def around(c,t,i,variant,base,normal,radius,method='normal'):
    import numpy as np
    from leaf import draw_grid
    from curve_lens import focus
    width,height,left,top,k,shader=focus(c,i,variant,base,normal,radius,method)
    nx=3+math.floor(width/k/8)
    ny=3+math.floor(height/k/7.7)
    x=np.linspace(left,left+width/k,nx,dtype=np.float32)[None,:]
    y=np.linspace(top,top+height/k,ny,dtype=np.float32)[:,None]
    dist=(x-960)*normal[0]+(y-base)*normal[1]+radius
    if np.min(dist)>radius*1.58:return
    q=plate(i)
    t0,t1=((1651,1679),(1672,1720))[i]
    p=spine(t,t0,t1,.50,2.1,2.4)
    if np.max(dist)<.01:
        tap=math.sin(PI*phase(t,t1-1,t1+24))**2
        die(c,q,p,tap*1.62,variant)
        return
    angle=np.clip(dist/radius,0,PI/2)
    cp,sp=np.cos(angle),np.sin(angle)
    shift=sp*radius-np.maximum(dist,0)
    xy=np.empty((ny,nx,2),np.float32)
    xy[:,:,0]=x+normal[0]*shift
    xy[:,:,1]=y+normal[1]*shift
    light=np.clip(1.-.43*np.power(sp,2.73),0,1)
    alpha=np.clip((cp-.014)*6,0,1)
    white=np.rint(light*255).astype(np.uint32)
    tint=(np.rint(alpha*255).astype(np.uint32)<<24)|(white<<16)|(white<<8)|white
    draw_grid(c,xy,shader,tint.ravel().tolist(),width,height)


def pressed_title(c,t,variant,base,normal,radius,articulation,method='normal'):
    """Retain the baseline on the dark and light sides of the contact.

    At the lip of an ordinary roll the surface travels farther than its
    projection. The transfer variant contracts the printed part of the upper
    letters just enough to meet the lower ones precisely at that lip.
    """
    if articulation=="flat":return title_fill(c,t,False)
    import numpy as np
    from leaf import draw_grid
    from curve_lens import focus
    width,height,left,top,k,shader=focus(c,2,variant,base,normal,radius,method,articulation)
    nx=3+math.floor(width/k/7.37)
    ny=3+math.floor(height/k/4.15)
    x=np.linspace(left,left+width/k,nx,dtype=np.float32)[None,:]
    y=np.linspace(top,top+height/k,ny,dtype=np.float32)[:,None]
    dist=(x-960)*normal[0]+(y-base)*normal[1]+radius
    if np.min(dist)>radius*1.58:return
    if np.max(dist)<.01:return title_fill(c,t,False)
    u=dist/radius
    if articulation=="roll":
        theta=np.clip(u,0,PI/2)
        cp,sp=np.cos(theta),np.sin(theta)
        shift=sp*radius-np.maximum(dist,0)
        alpha=np.clip((cp-.014)*6,0,1)
    else:
        z=np.clip(u,0,1)
        theta=z+(PI/2-1)*z*z
        cp,sp=np.cos(theta),np.sin(theta)
        shift=radius*(sp-z)
        if articulation=="half":shift*=.58
        alpha=np.ones_like(shift)
    light=np.clip(1.-.39*sp**3.1,0,1)
    xy=np.empty((ny,nx,2),np.float32)
    xy[:,:,0]=x+normal[0]*shift
    xy[:,:,1]=y+normal[1]*shift
    w=np.rint(light*255).astype(np.uint32)
    tint=(np.rint(alpha*255).astype(np.uint32)<<24)|(w<<16)|(w<<8)|w
    draw_grid(c,xy,shader,tint.ravel().tolist(),width,height)


def lip(c,y,n,lhs,rhs,response="line"):
    """Grazing reflectance of the 1 px paper edge and the tinted reverse."""
    if response in ("line","silk"):
        small=response=="silk"
        c.drawLine(-6,lhs+2.6,1926,rhs+2.6,ink(0x4F4842,.74,4.7,.5*float(small)))
        c.drawLine(-6,lhs+.3,1926,rhs+.3,ink(0xF7F1EC,1.,1.08,.565*float(small)))
        return
    if response=="milk":
        table=((-2,0xF7F1EC,0),(-1.32,0xF7F1EC,0),(-.38,0xF7F1EC,.38),
               (.17,0xF7F1EC,.68),(.62,0xE6DFD5,.63),(1.2,0x736C66,.72),
               (1.72,0x4F4842,.74),(3.8,0x4F4842,.74),(4.5,0x4F4842,.56),
               (5.22,0x4F4842,.14),(6.1,0x4F4842,0))
    else:
        table=((-2,0xF7F1EC,0),(-1.45,0xF7F1EC,.07),(-.54,0xF8F3EC,.58),
               (.0,0xF7F1EC,1.),(.35,0xF1E9DD,1.),(1.,0x877F78,.81),
               (1.69,0x4F4842,.74),(3.8,0x4F4842,.74),(4.5,0x4F4842,.56),
               (5.22,0x4F4842,.14),(6.1,0x4F4842,0))
    stops=[((k+2)/8.1,v,a) for k,v,a in table]
    edge=linear((960-2*n[0],y-2*n[1]),(960+6.1*n[0],y+6.1*n[1]),stops)
    c.drawPath(path([(-6,lhs-7),(1926,rhs-7),(1926,rhs+11),(-6,lhs+11)]),edge)


def stock_pose(t):
    p=phase(t,1601,1668)
    u=math.sin(PI*p)
    lean=.213+.077*u-.182*math.sin(PI*p*2.08)
    norm=math.hypot(lean,1)
    n=(-lean/norm,1/norm)
    y=mix(-305,1431,p)+48*math.sin(PI*p)**2
    radius=63+112*u
    lhs=y-966*lean
    rhs=y+966*lean
    return y,n,lhs,rhs,radius


def paper_title(c,t):
    from recent import title
    return title(c,t)


def paper(c,t,variant,mode,articulation="bind",response="shine"):
    if t<1601:return old(c,t,mode)
    if t>=1668:
        rect(c,-2,-2,W+2,H+2,ink(PAPER))
        paper_title(c,t)
        for i in range(2):
            t0,t1=((1651,1679),(1672,1720))[i]
            p=spine(t,t0,t1,.50,2.1,2.4)
            tap=math.sin(PI*phase(t,t1-1,t1+24))**2
            die(c,plate(i),p,tap*1.62,variant)
        return
    y,n,lhs,rhs,radius=stock_pose(t)
    old(c,t,mode)
    outline=path([(-6,-8),(1926,-8),(1926,rhs),(-6,lhs)])
    # The curled part of the sheet has thickness, a narrow rim and a soft cast.
    cast=linear((960,y),(960+n[0]*117,y+n[1]*117),[(0,0,.68),(.18,0,.36),(.44,0,.124),(1,0,0)])
    c.drawPath(path([(-6,lhs),(1926,rhs),(1926,rhs+145),(-6,lhs+145)]),cast)
    floor=linear((960-n[0]*radius,y-n[1]*radius),(960,y),
        [(0,PAPER),(.17,0xF9F8F5),(.48,0xFFFFFF),(.74,0xF1EFEB),
         (.91,0xD6D1CA),(.971,0xC4BDB3),(1,0x9E988D)])
    c.save()
    c.clipPath(outline,skia.ClipOp.kIntersect,True)
    rect(c,-4,-4,W+4,H+4,floor)
    if t<1653:pressed_title(c,t,variant,y,n,radius,articulation)
    else:paper_title(c,t)
    for i in range(2):
        around(c,t,i,variant,y,n,radius)
    c.restore()
    lip(c,y,n,lhs,rhs,response)
