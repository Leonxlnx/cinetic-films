"""The revised words become a styled caption.

The right-side Captions command and the preset search are documented
controls. The thumbnails demonstrate example treatments of our own three
words. These are our masks, our style choices and an editorial close-up.
"""
from words import *
import lamps,cut,script_ui as ui
import splice

ACCENT=ui.ACTIVE
FRAME=0xff357dff
LEAF=0xffc7ff9f
SHEET=0xfff5f4f4
THUMB=0xff302a30
COMMAND='Add captions'
NEXT='that match the new cut.'
OLD='Sound and all.'
COMMAND_SIZE=124
NEXT_SIZE=119
TILE_FONT=56
GUTTER=196
BLADE=600
PANEL_TOP=0
PANEL_BOTTOM=815
BAR=946
UI_LEFT=W-GUTTER
RAIL_X=UI_LEFT+GUTTER*.5

@lru_cache(maxsize=32)
def phrase(order,size,weight=475):
    """Use one shaped line for the shadow, highlight and every word."""
    return run(' '.join(order),size,weight,-.008,True)

def caption(c,order,active,x,y,size,*,style=1,selected=0,a=1,reveal=1,frame=0):
    """An authored single line. Its changing word never changes its metrics."""
    if a<.002 or reveal<.005:return
    v=phrase(order,size,490)
    line=' '.join(order)
    w,h=inkdim(v)
    y0=y
    with posed(c,x,y0):
        with clipped(c,center(0,0,w+size*.7,(h+.58*size)*reveal)):
            p=paint(BLACK,.72*a,soft=size*.039)
            if style==2:
                box(c,center(0,0,w+size*.44,size*1.22),BLACK,.13*size,.82*a)
            # Contrast survives the illuminated deck behind the text.
            with posed(c,0,.03*size):draw(c,v.path,p)
            draw(c,v.path,BLACK,.86*a,width=size*.068)
            for i,k in enumerate(order):
                ink=v.select(k)
                col=WHITE
                if k==active:
                    if style==1:col=LEAF
                    if style==2:col=0xfffcd364
                    if style==3:
                        l,t,r,b=ink.ink
                        box(c,bounds(l-size*.105,-.544*size,r+size*.105,.552*size),LAVENDER,
                            .094*size,a)
                        col=PLUM
                draw(c,ink.path,col,a)
        if selected>.001:
            wid=w+.8*size
            hgt=1.55*size
            box(c,center(0,0,wid,hgt),FRAME,2,selected,width=2.1)
            for i,j in [(-1,-1),(-1,1),(1,-1),(1,1),(0,-1),(0,1)]:
                dx,dy=i*.5*wid,j*.5*hgt
                disk(c,dx,dy+1,7.6,BLACK,.19*selected,soft=2.1)
                disk(c,dx,dy,6.5,WHITE,selected)
                disk(c,dx,dy,6.5,FRAME,.7*selected,width=1.4)

def closed_caption(c,x,y,size,col=UI,a=1):
    """An ordinary closed-caption control, outlined in one stroke."""
    with posed(c,x,y,size/70):
        box(c,center(0,0,66,47),col,7,a,width=4.4)
        for cx in (-12,12):
            p=sk.Path()
            p.moveTo(cx+7,-7)
            p.cubicTo(cx+1,-14,cx-8,-10,cx-8,0)
            p.cubicTo(cx-8,10,cx+1,14,cx+7,7)
            draw(c,p,col,a,width=4.5)

def icon(c,x,y,k,col=UI,a=1):
    """Small adjacent tools in the macro, drawn from elementary shapes."""
    with posed(c,x,y):
        if k=='Captions':closed_caption(c,0,0,64,col,a)
        elif k=='Media':
            box(c,center(0,4,50,37),col,4,a,width=3.35)
            draw(c,poly([(-4,-4),(9,4),(-4,12)]),col,a)
            seg(c,-20,-22,20,-22,col,3,a)
            seg(c,-14,-30,14,-30,col,3,a)
        elif k=='Text':
            seg(c,-19,-22,19,-22,col,3.8,a)
            for dx in (-19,19):seg(c,dx,-22,dx,-14,col,3.8,a)
            seg(c,0,-22,0,19,col,3.8,a)
            seg(c,-10,19,10,19,col,3.8,a)

def tool(c,f,x,y,k):
    primary=(k=='Captions')
    pre=out(f,1602,1617) if primary else 0
    q=out(f,1618,1629) if primary else 0
    tap=sin(pi*ease(f,1615,1627)) if primary else 0
    col=blend(UI,ui.ACTIVE,q)
    z=1-.054*tap
    with posed(c,x,y,z):
        if pre:
            box(c,center(0,0,159,153),blend(GHOST,LAVENDER,q),17,pre)
        icon(c,0,-21,k,col)
        label(c,k,0,40,31,col,520 if primary else 455,.5,track=-.006)

def rail(c,f,alpha=1):
    if alpha<.003:return
    box(c,rect(UI_LEFT,-3,GUTTER+4,PANEL_BOTTOM+6),WHITE)
    seg(c,UI_LEFT,0,UI_LEFT,PANEL_BOTTOM,BORDER,2)
    for k,y in [('Media',202),('Captions',406),('Text',610)]:
        tool(c,f,RAIL_X,y,k)

def tiles(c,f,p):
    """The preset being applied also determines the active color on the canvas."""
    if p<=0:return
    x0=UI_LEFT-BLADE
    # Open from the right edge. The search field and the examples keep their
    # real dimensions rather than being squeezed into the opening.
    with posed(c,x0+BLADE*(1-p),0):
        box(c,rect(0,-2,BLADE,PANEL_BOTTOM+2),WHITE)
        seg(c,0,0,0,PANEL_BOTTOM,BORDER,2)
        with save(c):
            label(c,'Captions',39,72,48,UI,530)
            for i in [-1,1]:seg(c,540-11,72-i*11,540+11,72+i*11,SMOKE,3.3)
            seg(c,0,133,BLADE,133,BORDER,2)
            label(c,'Presets',39,205,42,UI,490)
            box(c,rect(37,259,525,84),GHOST,15)
            disk(c,74,298,12,SMOKE,width=2.6)
            seg(c,83,307,94,318,SMOKE,2.7)
            label(c,'Search',119,302,35,SMOKE,425)
            for n in range(2):
                step=out(f,1629+n*2.7,1646+n*2.7)
                hover=gate(f,1652,1669,1673,1681) if n==1 else 0
                hit=ease(f,1671,1679) if n==1 else 0
                tap=press_scale(f) if n==1 else 1
                local_x=BLADE*.5
                local_y=467+192*n+24*(1-step)
                with posed(c,local_x,local_y,tap):
                    if hit+hover>.001:
                        box(c,center(0,0,541,174),ACCENT,17,max(.44*hover,hit),width=4.4)
                    box(c,center(0,0,525,157),THUMB,11,step)
                    # The moving type peels cleanly from its sample.
                    mask=ease(f,1697,1709) if n==1 and f>=1676 else 1
                    caption(c,cut.DOWN,'three',0,0,TILE_FONT,style=n,a=step,reveal=mask)

def press_scale(f):
    return 1-.041*sin(pi*ease(f,1668,1680))

def states(f):
    panel=ease(f,1620,1647)*(1-ease(f,1719,1750))
    reveal=ease(f,1554,1603)
    lift=ease(f,1725,1759)
    return panel,reveal,lift

@lru_cache(maxsize=5)
def shot(k,n,w):
    return lamps.sample(k,n,w)
def plate_rect(f):
    panel,reveal,lift=states(f)
    left=(UI_LEFT+GUTTER*lift-BLADE*panel)*.5
    width=mix(mix(1252,1328,lift),1040,panel)
    return center(left,PANEL_BOTTOM*.5,width,width*9/16)
def shot_state(f):
    # The paused opening frame is the first frame of the recut composition.
    # A muted look through the cut leads into the dry A/B voice comparison.
    return cut.locate(cut.DOWN,min(35,f-1798))
def on_canvas(c,f,r,alpha=1,style=1,edit=True,word_a=1):
    k,n=shot_state(f)
    scale=abs(c.getTotalMatrix().getScaleX())
    img=shot(k,int(n),1408 if scale>.69 else 864)
    with clipped(c,r,4):
        image(c,img,r,alpha)
        # A soft photographic falloff protects the caption without obscuring
        # any pool of light. This belongs to our authored lettering treatment.
        shade=max(word_a,ease(f,1684,1697))
        if shade>0:
            s=r.width()/W
            box(c,r,BLACK,0,.23*shade,shader=linear(0,r.top()+r.height()*.48,0,r.bottom(),
                [tint(BLACK,0),BLACK,tint(BLACK,.06)],[0,.69,1]))
        if word_a>0:
            caption(c,cut.DOWN,k,r.centerX(),r.top()+r.height()*.75,122*s,
                    style=style,selected=gate(f,1697,1705,1731,1745) if edit else 0,
                    a=word_a,frame=f)

def caption_trip(f):
    r=plate_rect(f)
    p=ease(f,1676,1697)
    x=mix(UI_LEFT-BLADE*.5,r.centerX(),p)
    y=mix(659,r.top()+r.height()*.75,p)-sin(pi*p)*86
    size=mix(TILE_FONT*press_scale(f),r.width()/W*122,p)
    return x,y,size
def peeled(c,f):
    if not 1676<=f<1697:return
    x,y,z=caption_trip(f)
    vx=velocity(lambda t:caption_trip(t)[0],f)
    vy=velocity(lambda t:caption_trip(t)[1],f)
    # This transfer is an editorial effect. The right position is the clicked
    # sample, the left position the corresponding words on the canvas.
    def project(d):
        caption(d,cut.DOWN,'three',x,y,z,style=1)
    splice.motion(c,center(x,y,z*8,2*z),project,vx,vy,.31)

def passing_plate(c,f):
    """Keep the moving crop, lamp and caption exposed through the same gate."""
    r=plate_rect(f)
    word=float(f>=1697)
    shutter=.243
    first=plate_rect(f-shutter*.5)
    last=plate_rect(f+shutter*.5)
    zoom=min(1.,abs(c.getTotalMatrix().getScaleX()))
    travel=max(abs(u-v) for u,v in zip(tuple(first),tuple(last)))
    count=max(1,ceil(travel*zoom/.89))
    if count<2:
        on_canvas(c,f,r,word_a=word)
        return
    # One source exposure is sufficient. The camera, with its moving
    # left and right limits, determines the separate aperture times.
    overscan=1.065
    sw=ceil(r.width()*zoom*overscan)
    sh=ceil(r.height()*zoom*overscan)
    s,d=layer(sw,sh)
    d.scale(sw/r.width(),sh/r.height())
    d.translate(-r.left(),-r.top())
    on_canvas(d,f,r,word_a=word)
    render=s.makeImageSnapshot()
    extent=bounds(r.left()-travel-2,r.top()-travel-2,
                  r.right()+travel+2,r.bottom()+travel+2)
    with exposure_surface(c,extent) as e:
        if e is None:return
        for i in range(count):
            t=f+((i+.5)/count-.5)*shutter
            exposure_sample(e,render,plate_rect(t),1/count)

def caption_ui(c,f):
    p,reveal,lift=states(f)
    fill(c,CANVAS)
    if f<1759:
        box(c,rect(-2,-3,W+4,PANEL_BOTTOM+4),blend(SHEET,CANVAS,lift))
        with clipped(c,rect(0,0,W,PANEL_BOTTOM+2)):
            with posed(c,GUTTER*lift,0):
                if p>0:
                    vx=velocity(lambda z:-BLADE*states(z)[0]+GUTTER*states(z)[2],f)
                    region=rect(UI_LEFT-BLADE*p-4,-3,BLADE+8,PANEL_BOTTOM+6)
                    splice.motion(c,region,lambda d:tiles(d,f,p),vx,0,.29)
                rail(c,f)
        seg(c,0,PANEL_BOTTOM,W,PANEL_BOTTOM,BORDER,1.65,1-lift)
    passing_plate(c,f)
    peeled(c,f)

def opening_caption(c,f):
    """The plum field of the preceding line closes into its new baseline."""
    if f<1554:
        splice.draw_splice(c,f)
        return
    caption_ui(c,f)
    q=cubic(f,1554,1605)
    y=mix(CY,BAR,q)
    h=mix(H+8,167,q)
    width=mix(W+12,tw(COMMAND,COMMAND_SIZE)+112,out(f,1573,1604,2.5))
    # A single intact clipping aperture becomes the backing of the title.
    r=center(CX,y,width,h)
    alpha=1-ease(f,1603,1627)
    if f<=1603:box(c,r,PLUM,16*q)
    if f<1589:
        p=ease(f,1565,1589)
        with clipped(c,center(CX,y,width,173)):
            move(c,run(OLD,146),CX,y-p*173,CANVAS,a=1-ease(f,1582,1589),
              vy=velocity(lambda z:mix(CY,BAR,cubic(z,1554,1605))-ease(z,1565,1589)*173,f))
    if f>=1565 and f<1723:
        t=ease(f,1565,1589)
        squash=ease(f,1709,1723)
        pos=y+(1-t)*173
        # The white-to-dark exchange crosses a moving hard boundary. Blending
        # the same two colors would briefly erase the entire sentence.
        v=run(COMMAND,COMMAND_SIZE)
        if f<=1603:
            with clipped(c,center(CX,y,width,173)):
                move(c,v,CX,pos,CANVAS,a=1-ease(f,1709,1720),
                    vy=velocity(lambda z:mix(CY,BAR,cubic(z,1554,1605))+(1-ease(z,1565,1589))*173,f))
        else:
            edge=mix(r.left(),r.right(),ease(f,1603,1627))
            if edge>r.left():
                with clipped(c,center(CX,y,width,157*(1-squash))):
                    move(c,v,CX,y,PLUM,a=1-ease(f,1714,1723))
            if edge<r.right():
                vx=velocity(lambda z:width*ease(z,1603,1627),f)
                c.saveLayer(r,None)
                box(c,r,PLUM,16)
                move(c,v,CX,y,CANVAS)
                through(c,edge,r.right()+2,vx,0,False)
                c.restore()

def underline_next(c,f):
    """The selected letter color carries across to the editorial copy."""
    if f<1723:return
    sentence(c,f,('that match','the new','cut.'),NEXT_SIZE,(1723,1744,1764),
             y=BAR,mode=('split','upper','wipe'),active=ACCENT,lead=10,slot=20,
             duration=(16,16,14))
def draw_cards(c,f):
    if f<1723:opening_caption(c,f)
    else:caption_ui(c,f)
    underline_next(c,f)

if __name__=='__main__':
    from stills import board
    board('cards',[1532,1565,1578,1585,1590,1607,1617,1621,1628,1639,1647,1658,
                   1672,1687,1692,1707,1722,1731,1741,1757,1778,1790,1830,1880],384,4)

