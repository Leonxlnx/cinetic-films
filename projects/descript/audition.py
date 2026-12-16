"""Two auditions, the intervening musical figure and the reversal.

Word positions come from the complete caption at both ends. In the
intervening beat the two ends of the clip turn like adjacent faces of
a rotating marquee. The central 'two' never changes its place.
"""
from words import *
import lamps,cut,script_ui as ui,cards
from splice import motion

UP=cut.UP
DOWN=cut.DOWN
TITLE0='Count-in'
TITLE1='Countdown'
BACK=PLUM
HEAD=138
TITLE_Y=133
AW=1328.
TOP=252.
AH=AW*9/16
AY=TOP+AH*.5
BASE=center(CX,AY,AW,AH)
SPLIT_X=53.
GAP=12.
BAY=(W-SPLIT_X*2+GAP)/3
P_W=BAY-GAP
P_H=536.
P_Y=247.
P_FOOT=922.
H_MAT=P_FOOT-P_Y+85
FLASH=1974
CLOSE=2056

def render_width(c):
    return 1344 if abs(c.getTotalMatrix().getScaleX())>.70 else 816

def moment(order,t):
    k,n=cut.locate(order,t)
    return k,math.floor(n)

def use_plate(c,k,n,r,w=None,focus=None,brightness=1,a=1,shade=True):
    """Cover, preserving aspect. 'focus' is normalized in the source picture."""
    asset=lamps.sample(k,n,w or render_width(c))
    wi=max(r.width(),r.height()*16/9)
    h=wi*9/16
    if focus is None:focus=.5
    x=max(r.right()-wi,min(r.left(),r.centerX()-wi*focus))
    with clipped(c,r):
        image(c,asset,rect(x,r.centerY()-h*.5,wi,h),a)
        if brightness<1:box(c,r,BLACK,0,1-brightness)
        if shade:
            box(c,r,BLACK,0,.23*a,shader=linear(0,r.top()+r.height()*.48,0,r.bottom(),
                [tint(BLACK,0),BLACK,tint(BLACK,.06)],[0,.69,1]))

def card(c,order,t,r=BASE,alpha=1,caption_a=1):
    k,n=moment(order,t)
    with clipped(c,r,4):
        use_plate(c,k,n,r,a=alpha)
        if caption_a>0:
            cards.caption(c,order,k,r.centerX(),r.top()+r.height()*.75,r.width()/W*122,
                     a=alpha*caption_a)
def opening(c,f):
    """Open the retained words with breathing room for the original count."""
    if f<1842:
        cards.draw_cards(c,f)
        return
    q=ease(f,1846,1903)
    y=mix(cards.PANEL_BOTTOM*.5,AY,q)
    r=center(CX,y,AW,AH)
    fill(c,CANVAS)
    # Matte follows the entering top edge and runs down both sides. The
    # outgoing editorial line leaves before the lower edge reaches it.
    if f<1884:
        dy=ease(f,1844,1871)
        with clipped(c,center(CX,cards.BAR,W,154)):
            move(c,run(cards.NEXT,cards.NEXT_SIZE),CX,cards.BAR+dy*170,PLUM,
                vy=velocity(lambda z:ease(z,1844,1871)*170,f),a=1-ease(f,1861,1870))
    p=ease(f,1842,1886)
    box(c,rect(-3,-8,W+6,(H+20)*p),BACK)
    if f>=1878:
        v=run(TITLE0,HEAD)
        # Tighten into the slit as the paper reaches the top of the clip.
        e=out(f,1878,1908,2.1)
        dy=(1-e)*154
        with clipped(c,bounds(0,-2,W,r.top()-13)):
            move(c,v,CX,TITLE_Y+dy,CANVAS,vy=velocity(lambda z:(1-out(z,1878,1908,2.1))*154,f),
                 soft=2.1*(1-e),a=e)
    # Direct both beams to the wings as the matte reverses its color.
    z=u(f,1846,1882)
    vy=velocity(lambda g:mix(cards.PANEL_BOTTOM*.5,AY,ease(g,1846,1903)),f)
    w=render_width(c)
    if z==0:im=lamps.sample('two',119,w)
    elif z==1:im=lamps.sample('one',86,w)
    else:im=lamps.render('two',119,w,transition=z)
    def layer0(d):
        with clipped(d,r,4):
            image(d,im,r)
            box(d,r,BLACK,0,.23,shader=linear(0,r.top()+r.height()*.48,0,r.bottom(),
                [tint(BLACK,0),BLACK,tint(BLACK,.06)],[0,.69,1]))
            before=f<1864
            frac=1-ease(f,1840,1854) if before else out(f,1879,1897)
            cards.caption(d,DOWN if before else UP,'two' if before else 'one',CX,
                          r.top()+r.height()*.75,r.width()/W*122,reveal=frac,a=frac)
    motion(c,r,layer0,0,vy,.26)

def slot(i):return SPLIT_X+.5*P_W+i*BAY
def cyc_mark(f):
    """An opaque, pressure-driven overwrite within the matching word."""
    first=run(TITLE0,HEAD)
    second=run(TITLE1,HEAD)
    old=first.select('Count')
    new=second.select('Count')
    a=first.select('-in')
    b=second.select('down')
    x0,y0=old.anchor();x1,y1=new.anchor()
    q=ease(f,1993,2037)
    x=CX+mix(x0,x1,q)
    y=TITLE_Y+mix(y0,y1,q)
    shift=velocity(lambda g:mix(x0,x1,ease(g,1993,2037)),f)
    return old,new,a,b,x-x0,y-y0,x-x1,y-y1,shift
def title(c,f):
    if f<1993:
        write(c,TITLE0,CX,TITLE_Y,HEAD,CANVAS)
        return
    if f>=2037:
        write(c,TITLE1,CX,TITLE_Y,HEAD,CANVAS)
        return
    old,new,a,b,x0,y0,x1,y1,shift=cyc_mark(f)
    q=ease(f,2002,2028)
    # The first word makes room. The suffix moves in the direction of the
    # outer frames, using a local aperture, while the beginning stays put.
    move(c,old,x0,y0,CANVAS,vx=shift)
    l,t,r,d=b.ink
    l0,t0,r0,d0=a.ink
    h=146
    vy=velocity(lambda g:ease(g,2002,2028)*h,f)
    with clipped(c,center(CX,TITLE_Y,W,h)):
        if q<1:move(c,a,x0,y0-h*q,CANVAS,vx=shift,vy=-vy,a=1-ease(q,.60,.96))
        if q>0:move(c,b,x1,y1+h*(1-q),blend(cards.LEAF,CANVAS,ease(f,2016,2042)),
                    vx=shift,vy=-vy,a=ease(q,.035,.23))

def position(f,k):
    """The stills here are taken from the same few frames as the playback.

    The outside amber frames are the exact last and first samples. Pan within
    that take across the musical pickup, so the dry voices cut cleanly.
    """
    t=cut.TAKES[k]
    if k=='three':
        return round(mix(t.b-1,t.a,ease(f,1973,2052)))
    if k=='one':
        return round(mix(t.a,t.b-1,ease(f,1980,2053)))
    if k=='two':
        return round(mix(t.a,t.b-1,ease(f,1980,2053)))

def segment(c,f,k,x,y,w=P_W,h=P_H,col=WHITE,size=106,brightness=1,focus=.5,a=1,n=None):
    left=x-w*.5
    r=rect(left,y,w,h)
    n=position(f,k) if n is None else n
    use_plate(c,k,n,r,w=1056,focus=focus,a=a,shade=False,brightness=brightness)
    ink=cards.phrase((k,),size,490)
    # The shared baseline gives each outside term a proper place when it
    # emerges from the old caption.
    baseline=cards.phrase(('three',),size,490).baseline
    with posed(c,x,y+P_FOOT-P_Y+baseline-ink.baseline):
        draw(c,ink.path,blend(BACK,col,brightness**.44),a)

TURN_FOCAL=1158.
@lru_cache(maxsize=14)
def plane_image(k,n,col,scale):
    w=round(P_W*scale)
    h=round(H_MAT*scale)
    s,c=layer(w,h)
    c.scale(w/P_W,h/H_MAT)
    segment(c,0,k,P_W*.5,0,col=col,n=n)
    return s.makeImageSnapshot()

def hinge(t,sign):
    phase=ease(t,2001,2031)
    angle=pi*.5*phase
    ca,sa=cos(angle),sin(angle)
    cy=P_Y+H_MAT*.5
    # Perspective compresses each far lip. Compensating the pivot keeps the
    # silhouette inside a fixed envelope, including both words at every turn.
    h0=H_MAT*ca/(1+H_MAT*sa/TURN_FOCAL)
    h1=H_MAT*sa/(1+H_MAT*ca/TURN_FOCAL)
    return cy+(h1-h0)*sign*.5,angle,ca,sa

def rotating(c,f,i):
    akey,bkey=(UP[i],DOWN[i])
    x=slot(i)
    p=ease(f,2001,2031)
    if i==1:
        segment(c,f,'two',x,P_Y,col=CANVAS)
        return
    if p<=0 or p>=1:
        segment(c,f,akey if p<=0 else bkey,x,P_Y,
                col=cards.LEAF if (p<=0 and i==2) or (p>=1 and i==0) else CANVAS)
        return
    sign=-1 if i==2 else 1
    # Integrate only the two moving optical planes. Continuous exposure in
    # 16-bit premultiplied samples prevents dark seams and stepping.
    zoom=max(.25,min(1.,abs(c.getTotalMatrix().getScaleX())))
    source=(plane_image(akey,position(f,akey),cards.LEAF if i==2 else CANVAS,zoom),
            plane_image(bkey,position(f,bkey),cards.LEAF if i==0 else CANVAS,zoom))
    speed=abs(velocity(lambda z:hinge(z,sign)[0],f))
    exposure=.29
    N=max(2,min(22,ceil(speed*zoom*exposure/.88)))
    with exposure_surface(c,rect(x-P_W*.5-5,P_Y-16,P_W+10,H_MAT+32)) as d:
        if d is None:return
        for j in range(N):
            time=f+((j+.5)/N-.5)*exposure
            pivot_y,angle,ca,sa=hinge(time,sign)
            for side in [0,1]:
                term=sa if side else ca
                if term<.033:continue
                tilt=sign*(angle-pi*.5 if side else angle)
                offset=sign*H_MAT*.5*(-1 if side else 1)
                with save(d):
                    d.concat(fold_matrix(x,pivot_y,0,pitch=degrees(tilt),fl=TURN_FOCAL))
                    exposure_sample(d,source[side],center(0,offset,P_W,H_MAT),
                                    ease(term,.035,.18)*term**.45/N)

def slots(f):
    """The time strips stay adjacent through the contraction and reopening."""
    entering=f<2015
    q=ease(f,1974,2000) if entering else 1-ease(f,2032,2056)
    hold=2 if entering else 0
    items=[]
    for i in range(3):
        collapsed=(BASE.left() if entering else BASE.right())
        l=BASE.left() if i==hold else collapsed
        r=BASE.right() if i==hold else collapsed
        items.append(between(bounds(l,BASE.top(),r,BASE.bottom()),
                              center(slot(i),P_Y+.5*P_H,P_W,P_H),q))
    return q,items

def marker(f,order,k,i,xa,ya):
    q,_=slots(f)
    # Descend below the light pool early and travel on an independent baseline.
    progress=out(f,1974,1991,2.1) if f<2015 else out(2056-f,0,16,2.1)
    x=mix(CX+xa,slot(i),q)
    z=mix(1,106/(AW/W*122),q)
    dest=cards.phrase(('three',),106,490).baseline
    baseline=cards.phrase((k,),106,490).baseline
    y=mix(TOP+.75*AH+ya,P_FOOT+dest-baseline,progress)
    return x,y,z

def beam_samples(c,f,order,hold):
    """Expose the apertures, not just the centers of the lamps.

    On the closing side the two lips of a window can travel in opposite
    directions at more than 50 px/frame relative speed. Adjacent clips
    therefore integrate on *the same* shutter. The source clock of each
    held frame is independent of the optical path.
    """
    q,areas=slots(f)
    zoom=max(.125,min(1.,abs(c.getTotalMatrix().getScaleX())))
    source=[]
    for i,k in enumerate(order):
        w=render_width(c) if k=='three' else 1056
        im=lamps.sample(k,position(f,k),w)
        if i==hold and q<1:
            s,d=layer(im.width(),im.height())
            d.drawImage(im,0,0)
            h=im.height()
            box(d,rect(0,0,im.width(),h),BLACK,0,.23*(1-q),
                shader=linear(0,h*.48,0,h,[tint(BLACK,0),BLACK,tint(BLACK,.06)],[0,.69,1]))
            im=s.makeImageSnapshot()
        source.append(im)
    shutter=.243
    left=slots(f-shutter*.5)[1]
    right=slots(f+shutter*.5)[1]
    travel=max(abs(u-v) for a,b in zip(left,right) for u,v in zip(tuple(a),tuple(b)))
    samples=max(1,min(19,ceil(travel*zoom/.88)))
    radius=4*(1-q)
    def draw_pass(d,rs,weight):
        for r,im in zip(rs,source):
            if r.width()<.03:continue
            wi=max(r.width(),r.height()*16/9)
            with clipped(d,r,radius):
                target=center(r.centerX(),r.centerY(),wi,wi*9/16)
                if weight<1:exposure_sample(d,im,target,weight)
                else:image(d,im,target)
    if samples==1:
        draw_pass(c,areas,1)
        return
    window=bounds(min(a.left() for a in left+right)-3,
                  min(a.top() for a in left+right)-3,
                  max(a.right() for a in left+right)+3,
                  max(a.bottom() for a in left+right)+3)
    with exposure_surface(c,window) as d:
        if d is None:return
        for j in range(samples):
            t=f+((j+.5)/samples-.5)*shutter
            draw_pass(d,slots(t)[1],1/samples)

def open_windows(c,f):
    """Move the measured caption down while the stage opens into shots."""
    entering=f<2015
    order=UP if entering else DOWN
    hold=2 if entering else 0
    q,_=slots(f)
    old=cards.phrase(order,AW/W*122,490)
    kw={'one':CANVAS,'two':CANVAS,'three':cards.LEAF}
    beam_samples(c,f,order,hold)
    for i,k in enumerate(order):
        piece=old.select(k)
        xa,ya=piece.anchor()
        def mark(t):return marker(t,order,k,i,xa,ya)
        x,y,z=mark(f)
        vx=velocity(lambda t:mark(t)[0],f)
        vy=velocity(lambda t:mark(t)[1],f)
        edge=1-ease(q,.12,.65)
        def place_ink(d):
            with posed(d,x,y,z):
                with posed(d,-xa,-ya):
                    if edge:
                        em=AW/W*122
                        with posed(d,0,.03*em):
                            draw(d,piece.path,BLACK,.72*edge,soft=em*.039+3*sin(pi*q))
                        draw(d,piece.path,BLACK,.86*edge,width=em*.068)
                    draw(d,piece.path,blend(WHITE,kw[k],q) if k!='three' else cards.LEAF)
        motion(c,center(x,y,inkdim(piece)[0]*z+40,155),place_ink,vx,vy,.26)

def reversal(c,f):
    fill(c,BACK)
    title(c,f)
    if f<2000 or f>=2032:
        open_windows(c,f)
    else:
        for i in [0,2,1]:
            rotating(c,f,i)

def draw_audition(c,f):
    if f<1907:
        opening(c,f)
    elif f<FLASH:
        fill(c,BACK)
        title(c,f)
        card(c,UP,f-cut.UP_PLAY)
    elif f<CLOSE:
        reversal(c,f)
    else:
        fill(c,BACK)
        title(c,f)
        card(c,DOWN,f-cut.DOWN_PLAY)
if __name__=='__main__':
    from stills import board
    import stills
    other=stills.mode_fn
    stills.mode_fn=lambda mode:draw_audition if mode=='audition' else other(mode)
    board('audition',[1848,1867,1876,1888,1905,1929,1941,1958,
             1978,1986,1993,1999,2008,2013,2016,2022,2029,2034,2041,2050,
             2058,2086,2098,2114],400,4)

