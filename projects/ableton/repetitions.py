"""The second idea. The newly added snare is softened and given four repeats.
The number of filled cells feeds a 4-key material study at the same film gate.
"""
from rhythms import *
from sync import attack,tail,onsets

STEPX=U0+DX*12
STEPY=V0+2*DY
START=Gate(MID_X,MID_Y,.881)
DETAIL=Gate(1250.,300.,1920./745.)
BIG=pin((STEPX,STEPY),(960.,594.),6.175)

def one(c,b,gate):
    restore=1.-soft(b,36.,36.42)
    energy=.46*(1.-soft(b,39.72,40.06))
    for i in range(4):
        for j in range(span(display_beat(b),i)):
            cell(c,b,i,j,GX+j*DX+2,GY+i*DY+3,flat=restore,hot=energy*attack(b,i,j))
def snare_gate(b):
    q=arrival(b,36.,36.84,2.4)
    wider=smooth(b,38.93,40.06,1.97)
    launch=pin((MID_X,MID_Y),(960.,mix(540.,705.,q)),mix(.881,.838,q))
    return travel(launch,DETAIL,wider),wider
def snare(c,b):
    # The whole machine flattens to its four rows at b36, then attention
    # follows the first two clicks in the snare row.
    gate,wider=snare_gate(b)
    if wider>.0:
        layer(c,smooth(wider,.02,.78))
        gate.place(c);live(c,b);c.restore();c.restore()
    gate.place(c)
    one(c,b,gate)
    c.restore()
    if wider<.24:
        now=attack(b,2,None,.256)
        def recoil(j,n,ink,o):
            r=arrival(b,36.073+j*.043,36.64+j*.043,2.65)
            t=soft(b,38.84+j*.034,39.27+j*.034)
            return 0.,(1.-r)*48.-t*101.,1.+.037*now,1.-.084*now,0,tint(ink,YELLOW,now*.24),o*r*(1.-t)
        kerned(c,'Snare',960.,291.,248.,PAPER,'Jost620',-.028,1.-smooth(wider,.01,.224),recoil)
    finger(c,b,gate.map(interaction(b)),1.+.097*gate.z)

def rush_gate(b):
    start=43.74;end=45.01
    t=smooth(b,start,end,1.71)
    if t<.0000001:return DETAIL,0.
    if t>.9999999:return BIG,1.
    x1,y1=DETAIL.map(interaction(start))
    x2,y2=BIG.map(interaction(end))
    x=mix(x1,x2,t)-81.*sin(t*pi)
    y=mix(y1,y2,t)-121.*sin(t*pi)
    weight=soft(t,.625,1.)
    z=DETAIL.z*(BIG.z/DETAIL.z)**weight
    return pin(interaction(b),(x,y),z),t
def rush(c,b):
    # Five complete parameter labels fit at this exact width. The centre
    # then moves with the pointer to the next edited cell.
    gate,q=rush_gate(b)
    gate.place(c)
    rail=1.-soft(q,.741,.977)
    dark=smooth(b,40.06,40.44)*(1.-soft(b,41.72,42.68))
    row=smooth(b,43.72,44.38)
    dim=(1.-.571*dark)*(1.-row)
    if dim>.001:
        layer(c,dim)
        live(c,b)
        c.restore()
    if dark>.0:
        # Preserve the selected step and Velocity tab through the softer note.
        cell(c,b,2,4,GX+4*DX+2,GY+2*DY+3)
        c.save();c.clipRect(rect(887,433,146,33))
        tabs(c,b);c.restore()
    if .0<row<1.:
        c.save();c.clipRect(rect(1326,433,144,33))
        layer(c,1.-soft(row,.52,1.))
        tabs(c,b);c.restore();c.restore()
    if row>0. and rail>.001:
        for j in range(16):
            if j!=12:cell(c,b,2,j,GX+j*DX+2,GY+2*DY+3,factor=rail)
    cell(c,b,2,12,STEPX-DX*.5+2,STEPY-35.)
    c.restore()
    if b>44.21:
        t=arrival(b,44.21,44.94,2.4)
        n=repeat(display_beat(b),2,12)
        tick=1.-arrival(b,max(44.78,45.11+(n-1)*.52),45.37+(n-1)*.52,2.3)
        title(c,'Repeat',960.,207+34*(1.-t),135+2.*tick,PAPER,'Jost620',-.013,.5,t)
    finger(c,b,gate.map(interaction(b)),min(1.47,1.+.097*gate.z))

# The four full-width black stripes begin at the exact coordinates of the
# repeat subdivisions inside the selected step. Each one becomes a solid key.
BAR_PITCH=356.
BAR_WIDTH=259.
BAR_HEIGHT=484.
BAR_GATE=5.222
def stamp_mask(c,image):
    # Repeat stays stationary while the active key passes under the letters.
    # Split the glyph on the exposed image, where it actually changes tone.
    h,w=image.shape[:2]
    band=image[:round(h*.31),w//2,:3].astype('f')
    luminance=np.dot(band,np.array([.0722,.7152,.2126],'f'))
    edge=np.flatnonzero(luminance>=129.)
    split=int(edge[0])*1920./w if len(edge) else 1080.
    for y,depth,ink in ((0.,split,PAPER),(split,1080.-split,BG)):
        if depth<.001:continue
        c.save();c.clipRect(rect(0.,y,1920.,depth))
        title(c,'Repeat',960.,207.,135.,ink,'Jost620',-.013,.5,1.)
        c.restore()

def stamps(c,b,post_mask=False):
    q=smooth(b,47.0625,48.36,1.81)
    z=BIG.z*4.47**q
    a=1.-q
    pw=(DX-4)*z
    ph=70.*z
    step=((DX-4)-16.)/8.*z
    bw=step-2.*z
    bh=12.*z
    y0=594.+21.*BIG.z
    left0=960.-(DX-4)*BIG.z*.5+8.*BIG.z
    center=left0+1.5*((DX-4-16.)/8.*BIG.z)+((DX-4-16.)/8.-2)*BIG.z*.5
    x=mix(center,960.,q)
    y=mix(y0,705.,q)
    xleft=x-(1.5*step+bw*.5)-8.*z
    top=y-21.*z-ph*.5
    reveal=smooth(b,47.93,48.56)
    padcolor=YELLOW
    rr(c,0,0,1920,1080,0,tint(BG,YELLOW,reveal))
    rr(c,xleft,top,pw,ph,4.*z,VELOCITY,1.-reveal)
    yy=top+(1.-111./127.)*68.*z
    rr(c,xleft,yy,pw,top+ph-yy,4.*z,padcolor)
    rr(c,xleft,yy,pw,6.*z,0,padcolor)
    # Keep one word readable as the top of the selected step passes through it.
    if b<51.51 and not post_mask:
        t=soft(b,48.2,49.29)
        out=soft(b,50.25,51.47)
        size=mix(135.,175.,t)
        ty=207.-75.*out
        for dark in (False,True):
            c.save()
            if dark:
                c.clipRect(rect(xleft,top,pw,ph))
            else:
                c.clipRect(rect(0,-195.,1920,max(.0,top+195)))
            ink=BG if dark else PAPER
            title(c,'Repeat',960.,ty,size,ink,'Jost620',-.013,.5,1.-out)
            c.restore()
    lock=smooth(b,48.24,49.87,1.71)
    leave=soft(b,50.39,52.)
    wp=mix(bw,BAR_WIDTH,lock)
    hp=mix(bh,BAR_HEIGHT,lock)
    pitch=mix(step,BAR_PITCH,lock)
    for j in range(8):
        if j>=4 and b>47.95:continue
        pos=x+(j-1.5)*pitch
        v=0.
        for when in (47.+j*.0625,51.+j*.0625):
            if b>=when:
                v+=1.-arrival(b,when,when+.58,2.1)
        alpha=(1.-soft(b,47.12,47.93)) if j>=4 else 1.
        # The four quick notes arrive at their source sample, not the next video beat.
        high=hp+v*(.14*hp)
        yy=mix(y,642.-102.*leave,lock)-.12*hp*v
        col=0xC59819 if j>=4 else tint(0x201400,BG,q)
        rr(c,pos-wp*.5,yy-high*.5,wp,high,11.3*lock,col,alpha)
def ghost(c,b,post_mask=False):
    rr(c,0,0,1920,1080,0,BG)
    if b<40.06:snare(c,b)
    elif b<46.86:rush(c,b)
    else:stamps(c,b,post_mask)

