"""Editorial close-ups of script, canvas and transport behavior.

An original reconstruction with the left/right semantics documented in
Descript's editing guide. The same source sample drives script, playhead and
light count. No logo, captured application pixels or user identity.
"""
from words import *
import lamps,cut,signal_type as sound
from cut import FULL,TRIM,UP,DOWN,TAKES,SPF
from splice import motion
X=119.
Y_TAPE=787.
TAPE_W=1682.
TAPE_H=100.
WAVE_Y=947.
SCRIPT_LEFT=136.
SCRIPT_SIZE=64.
PAD=18.
VIDEO=rect(949,245,833,833*9/16)
BLUE_INK=0xff4a39bd
ACTIVE=0xff7730e6
PICK=0xffead9ff
WAVE=0xff6558d6
ACTION=0xff4639c8
PALE=0xfff6f5f8

def clip_groups():
    # The pickup before the last one and that word are one shot of light.
    return [('start',0,42),('next',42,82),('one',82,106),('two',106,120),('three',120,142),('four',142,169)]
def tstamp(frame):
    # The transport shows hundredths. All media still moves in exact frames.
    v=round(max(0,frame)*100/60)
    return f'{v//6000:02d}:{v//100%60:02d}.{v%100:02d}'
def counter(c,s,x,y,size=25,col=UI):
    # Fixed cell widths prevent changes in neighboring time digits.
    width=size*5.13
    total=0.
    for ch in s:
        w=size*(.325 if ch in ' .:/' else .623)
        label(c,ch,x+total+w*.5,y,size,col,460,.5)
        total+=w
    return total

def transport(c,x,y,loc,total,playing=True,scale=1,opacity=1,alt=False):
    with posed(c,x,y,scale):
        label(c,'1×',-148,-1,24,SMOKE,480,.5,opacity)
        # Standard previous, play, and next silhouettes. Stay in the strip.
        for r in [-1,1]:
            with posed(c,r*81,0,r,1):
                cmd=poly([(-8,-9),(6,0),(-8,9)])
                draw(c,cmd,UI,opacity,width=1.8)
                seg(c,9,-10,9,10,UI,1.9,opacity)
        if playing:
            for i in [-1,1]:box(c,center(6.7*i,0,6.6,24),UI,2,opacity)
        else:
            draw(c,poly([(-8,-13),(13,0),(-8,13)]),UI,opacity)
        if opacity>.005:
            d=counter(c,tstamp(loc),137,-1,24,tint(UI,opacity))
            seg(c,150+d,-10,144+d,10,SMOKE,1.4,opacity)
            counter(c,tstamp(total),165+d,-1,24,tint(SMOKE,opacity))

def head(c,x,y,h,col=UI,a=1):
    seg(c,x,y+5,x,y+h,col,2.4,a)
    draw(c,poly([(x-7.5,y),(x+7.5,y),(x+7.5,y+9),(x,y+16),(x-7.5,y+9)]),col,a)

@lru_cache(maxsize=3)
def strip(raster=1):
    """Contiguous filmstrip. Place samples at actual center times of their cells."""
    w=round(TAPE_W*raster)
    h=round(TAPE_H*raster)
    s,c=layer(w,h,WHITE)
    c.scale(raster,raster)
    for k,i,j in clip_groups():
        a=i*TAPE_W/169
        b=j*TAPE_W/169
        n=max(1,ceil((b-a)/(TAPE_H*16/9)))
        step=(b-a)/n
        for t in range(n):
            pos=(t+.5)*(j-i)/n+i
            plate=lamps.sample(k,round(pos),224)
            # Turn on the same duration boundary as the transport below.
            # Crop excess width symmetrically. Never stretch the lenses.
            left,right=round((a+t*step)*raster)/raster,round((a+(t+1)*step)*raster)/raster
            r=rect(left,0,right-left,TAPE_H)
            with clipped(c,r):
                tile_w=max(TAPE_H*16/9,r.width())
                image(c,plate,center(r.centerX(),r.centerY(),tile_w,tile_w*9/16))
            if t>0:seg(c,left,0,left,TAPE_H,WHITE,1,.28)
        if i:seg(c,a,0,a,TAPE_H,WHITE,2)
    return s.makeImageSnapshot()

def ribbon(c,x0=X,y=Y_TAPE,z=1,*,frame=0,mask=0,sel=0,alpha=1,collapse=0,trimmed=False,speed=0):
    """The selected region and the film boundary are on the same x coordinate."""
    if alpha<.004:return
    with posed(c,x0,y,z):
        trim=TAPE_W*cut.duration(TRIM)/cut.duration(FULL)
        width=trim if trimmed else TAPE_W
        qy=WAVE_Y-Y_TAPE
        r=rect(0,0,width,TAPE_H)
        with clipped(c,r,4):
            image(c,strip(1),rect(0,0,TAPE_W,TAPE_H),alpha)
        # Three measured cells per source frame. Cropping the take removes
        # 81 cells without moving or recombining any of the surviving bins.
        pitch=TAPE_W/(169*3)
        with clipped(c,rect(0,qy-49,width,98)):
            sound.wave(c,TRIM if trimmed else FULL,0,qy,width,35,WAVE,pitch,.71,alpha)
        if sel>0 and not trimmed:
            end=mix(trim,width,mask)
            if end>trim:
                box(c,rect(trim,-9,end-trim,qy+56),ACTIVE,0,.26*sel*alpha)
                with clipped(c,rect(trim,qy-48,end-trim,96)):
                    sound.wave(c,FULL,0,qy,TAPE_W,35,ACTIVE,pitch,.71,alpha)
                for x in (trim,end):
                    seg(c,x,-11,x,qy+48,ACTIVE,3,sel*alpha)
        # On the key contact both media and the green shot vanish completely.
        # Only the pale selection settles, with no residual picture or bars.
        if trimmed and collapse<1:
            span=(TAPE_W-trim)*(1-collapse)
            box(c,rect(trim,-9,span,qy+56),ACTIVE,0,.24*(1-collapse)**.86)
            seg(c,trim+span,-8,trim+span,qy+48,ACTIVE,2.6,.65*(1-collapse))
        hx=min(width,TAPE_W*frame/169)
        motion(c,rect(hx-12,-20,24,qy+80),lambda d:head(d,hx,-16,qy+66,INK,alpha),
               speed,0,.155)
def rows():
    return [('A one, a two,',[('start','A one,'),('next','a two,')]),
            ('a one two three four.',[('a','a'),('one','one'),('two','two'),('three','three'),('four','four.')])]

@lru_cache(maxsize=1)
def fast_groups():
    # Keep the real advances of the first grouped line. Its reading color
    # takes a second, independent cue inside each of these longer shots.
    v=run(rows()[0][0],SCRIPT_SIZE,440,-.008,True)
    return {
        'start':(v.select('A'),v.select('one,'),3770,6600),
        'next':(v.select('a'),v.select('two,'),34320,40400),
    }

@lru_cache(maxsize=8)
def typeset():
    body={}
    for i,(text,groups) in enumerate(rows()):
        v=run(text,SCRIPT_SIZE,440,-.008,True)
        a=v.ink[0]
        for k,sub in groups:
            ink=v.select(sub)
            x,y=ink.anchor()
            y0=439+99*i
            body[k]=(ink,SCRIPT_LEFT-a,y0-v.baseline)
    return body

def stage_layout(f):
    orig=center(CX,493,964,964*9/16)
    d=ease(f,484,518)
    return between(orig,VIDEO,d)

def surface(c,f):
    """White workstation grows out of the first playing frame."""
    p=out(f,469,527)
    if p>0:
        l=100*(1-p)
        r=rect(l,206+128*(1-p),W-2*l,H-(206+128*(1-p)))
        box(c,r,WHITE,0,p)
        seg(c,0,206,W,206,BORDER,1.5,p)
    if f<520:return
    z=ease(f,520,539)
    seg(c,884,206,884,728,BORDER,1.4,z)
    seg(c,0,731,W,731,BORDER,1.7,z)

def layout(c,f,opacity=1):
    script=typeset()
    g=ease(f,483,507)
    t=f-cut.RAW_PLAY
    active,src=cut.locate(FULL,t)
    if f>=720:active,src='three',141
    if f<438:active='start'
    focus=gate(f,652,675,719,720)
    select=out(f,668,695)
    # While the shot is running each word occupies its own script position.
    # Before the handoff the first two are part of the editorial foreground.
    label_p=ease(f,499,517)*opacity
    if label_p>0:
        label(c,'Narrator',SCRIPT_LEFT,336+20*(1-label_p),45,BLUE_INK,530,0,label_p)
    for k,position in script.items():
        ink,rx,ry=position
        l,btop,r,bbot=ink.ink
        u0,a0=ink.anchor()
        ax,ay=rx+u0,ry+a0
        if k in ('start','next'):
            first=k=='start'
            if t<TAKES[k].a:continue
            into=(cut.RAW_PLAY+TAKES[k].a)
            init=out(f,into,into+8,2.2)
            open_space=ease(f,469,486)
            left=mix(CX,CX-171,open_space) if first else CX+167
            y0=894 if first else 894+(1-init)*28
            scale=mix(1.57,1,g)
            x=mix(left,ax,g)
            y=mix(y0,ay,ease(f,494,517))
            vx=velocity(lambda z:mix(mix(CX,CX-171,ease(z,469,486)) if first else CX+167,
                                     ax,ease(z,483,507)),f)
            vy=velocity(lambda z:mix(894 if first else 894+(1-out(z,into,into+8,2.2))*28,
                                       ay,ease(z,494,517)),f)
            intensity=opacity
        else:
            if f<512:continue
            q=out(f,512,523)
            intensity=q*opacity
            x=ax;y=ay+26*(1-q)
            scale=1
            vx=0;vy=velocity(lambda z:(1-out(z,512,523))*26,f)
        if k=='four':
            if f>=720:continue
            if focus:
                box(c,rect(rx+l-6,ry+btop-17,(r-l+16)*select,bbot-btop+35),PICK,6,focus)
        if f<486 and k=='next':
            intensity*=out(f,480,486)
        with posed(c,x,y,scale):
            def stamp_ink(part,col):
                move(c,part,-u0,-a0,col,a=intensity,vx=vx/scale,vy=vy/scale,shutter=.31)
            if active==k and k in ('start','next'):
                article,number,start,arrival=fast_groups()[k]
                cue=(t+.5)*SPF
                normal=blend(PLUM,UI,g)
                current=blend(0xff9b2848,ACTIVE,g)
                # The color follows the article into the word on the same
                # baseline. An editorial color hands over to the editor.
                light=ease(cue,start-SPF,start+SPF)
                change=ease(cue,arrival-1.25*SPF,arrival+1.25*SPF)
                stamp_ink(article,blend(normal,current,light*(1-change)))
                stamp_ink(number,blend(normal,current,change))
            else:
                col=ACTIVE if active==k and f<607 else UI
                stamp_ink(ink,blend(PLUM,col,g) if k in ('start','next') else col)
    if f>=720:
        # The edit boundary is visible exactly where the old word began.
        ink,x,y=script['three']
        a=x+ink.ink[2]+8
        seg(c,a,y+ink.ink[1]-7,a,y+ink.ink[3]+7,BLUE_INK,3.8,
            gate(f,718,721,743,751)*opacity)

def play_position(f):
    if f<659:return min(max(f-cut.RAW_PLAY,0),169)
    return mix(169,142,ease(f,659,676))

def shot_window(f):
    r=stage_layout(f)
    prep=out(f,411,437,2.24)
    return center(r.centerX(),r.centerY(),r.width(),r.height()*prep)

def scan_position(f):
    gate=shot_window(f)
    return mix(gate.top(),gate.bottom(),out(f,411,437,2.24))

def place_camera(c,f,shot):
    a,b=shot_window(f-.5),shot_window(f+.5)
    speed=max(abs(q-p) for p,q in zip(a,b))
    if f<437:speed=max(speed,abs(velocity(scan_position,f)))
    r=stage_layout(f)
    def at(d,t):
        area=stage_layout(t)
        # The scan belongs to this shutter throughout its entire travel.
        # Even the first thin slice cannot leave a mark across the title.
        with clipped(d,shot_window(t),6):
            image(d,shot,area)
            if t<437:
                dy=scan_position(t)
                seg(d,area.left(),dy,area.right(),dy,CANVAS,5,1-ease(t,429,436))
    sample_change(c,f,rect(r.left()-8,r.top()-8,r.width()+16,r.height()+16),
                  at,speed,.275)

def playback(c,f):
    """A moving transcript, playing shot and sample-derived audio strip."""
    if f<411:return
    # A selection seeks to its own beginning. The paused preview scrubs
    # the exact four-light frame that lies under the playhead.
    stop=play_position(f)
    k,n=cut.locate(FULL,stop)
    total=169
    if f>=720:k,n='three',141;stop=142;total=142
    prep=out(f,411,437,2.24)
    if prep<.001:return
    surface(c,f)
    # One and only one source picture, even while the aperture changes.
    w=1008 if c.getTotalMatrix().getScaleX()>.61 else 608
    shot=lamps.sample(k,int(n),w)
    place_camera(c,f,shot)
    layout(c,f)
    if f>=483:
        alp=ease(f,486,518)
        y=mix(781,757,out(f,508,525))
        # The play command and times are on the transport, not detached buttons.
        transport(c,CX-65,y,stop,total,f<607,scale=.96,opacity=ease(f,508,523))
        base=Y_TAPE+212*(1-alp)
        def place_tape(d):
            ribbon(d,y=base,frame=stop,mask=out(f,670,695),sel=gate(f,660,679,718,728),
                   alpha=alp,collapse=out(f,719,736,2.15),trimmed=f>=720,
                   speed=TAPE_W/169*velocity(play_position,f))
        motion(c,rect(X-16,base-22,TAPE_W+32,250),place_tape,
               0,velocity(lambda z:212*(1-ease(z,486,518)),f),.27)

