"""The active call and affirmative opt-in. Coordinates in illustrated desktop points."""
from studio import *
from team import avatar,NAMES,CHIPS
from channel import ROOM,CHANNEL,View,channel,arrow_at,FIRST_CLICK
from controls import icon,joinvalue,arrow,pencil,lamps,END,CHROME,BORDER,DARK
from voice import say,AZURE,ORANGE
from opening import PULP,VIOLET
from reflow import rolling
from transfer import row

RW,RH=756,432
BAR=376
RB=0x42094D
RBB=0x531450
RR=12.4
TOP=33.0
STATUS_LEFT=17
STATUS_TOP=47.
STATUS_WIDTH=126
STATUS_HEIGHT=29.
NOTES_ON=550
OFF=(456,460)
CHOOSE=(490,494)
START=(544,548)
# The body is a close-up of a huddle. Only depicted controls have animation.
def frame_bg(c,notes=True):
    # Use one solid aubergine for the chrome around the call.
    box(c,0,0,RW,RH,RB,RR)
    lamps(c,17,TOP*.5,18.75,5.69)
    ui(c,ROOM,RW*.5,TOP*.5+.15,13,700,WHITE,'center')

def call_control(c,cx,cy,key,extra=False,selected=0,disabled=False,hover=0,weight=1.48):
    width=50 if extra else 38
    fill=blend(0x743B76,0x925B95,hover)
    ink=blend(WHITE,VIOLET,selected)
    if disabled:fill=0x602867;ink=0xB593BC
    box(c,cx-width/2,cy-19,width,38,blend(fill,WHITE,selected),10)
    icon(c,key,cx-7 if extra else cx,cy,19,ink,weight)
    if extra:icon(c,'up',cx+14,cy,10.6,ink,2.4)

# These target points remain valid for the call and the enlarged screen.
def controls_at():
    return dict(levels=(33,403),person=(79,403),mic=(233,403),off=(291,403),screen=(343,403),
                hand=(395,403),canvas=(447,403),thread=(493,403),vertical=(539,403),
                leave=(RW-53,403))
def controls(c,selected=None,over='',hover=0,press=0):
    if selected is None:selected={}
    for key,(x,y) in controls_at().items():
        val=selected.get(key,0)
        if key=='leave':
            color=blend(END,0xC4154C,hover if over=='leave' else 0)
            tone=blend(color,0x9E134B,press if over=='leave' else 0)
            box(c,x-36,y-19,72,38,tone,7)
            ui(c,'Leave',x,y+.2,14.4,700,WHITE,'center')
        else:
            call_control(c,x,y,key,key in ('mic','off','hand'),val,False,hover if key==over else 0)

def reddot(c,x,y,r=6,alpha=1.):
    disc(c,x,y,r,0xF3114C,alpha,.78)
    disc(c,x,y,r*.456,0xF3114C,alpha)
def status(c,t,x=STATUS_LEFT,y=STATUS_TOP,scale=1,always=False):
    at=1 if always else ease(t,NOTES_ON-1,NOTES_ON+4)
    hover=ease(t,443.7,449.7)*(1-ease(t,463,469))
    hit=joinvalue(t,*OFF)
    with save(c,x,y,scale):
        wi=STATUS_WIDTH
        ht=STATUS_HEIGHT
        box(c,0,.8,wi,ht,0x110B28,ht*.49,.10,blur=1.8)
        box(c,0,0,wi,ht,blend(blend(WHITE,0xF4F2F1,hover),0xEAE6EB,hit),ht*.49)
        shift=ease(t,457.,463.)*(1-ease(t,492,497))
        if at<1:
            icon(c,'memo',16.6,ht*.5,15.8,blend(0x4D244F,WHITE,at),1.69)
        if at>0:reddot(c,16.6,ht*.5,6.12,at)
        label='AI notes: On' if at>.5 else 'AI notes: Off'
        ui(c,label,30.5,ht*.5+.2,12.7,700,DARK)
        with save(c,wi-15,ht*.5,1,180*shift):icon(c,'down',0,0,11.3,DARK,2.25)
def badge(c,id,x,y,live=False,active=1,dark=False):
    l=interface(NAMES[id],11,700)
    wid=l.w+19+(12.7 if live else 0)
    bg=0x271A30 if dark else WHITE
    fg=WHITE if dark else UI
    box(c,x,y-9,wid,18,bg,9,a=.84 if dark else 1)
    if live:
        for i,k in enumerate([2,4.63,3.8,5.4,2.4]):
            dis=k*active
            line(c,(x+6.6+i*2.15,y-dis),(x+6.6+i*2.15,y+dis),GREEN if not dark else WHITE,1.26)
    l.draw(c,x+(21 if live else 9.4),y,fg,'left')
def field_drawing(c):
    box(c,3.5,TOP,RW-7,BAR-TOP,linear((0,0),(724,422),[0x97D6F5,0xCCDCFA,0xDCCBE3,0xFBCFC7]))
    box(c,3.5,TOP,RW-7,BAR-TOP,grad_rad(590,0,514,[(0xBEA9E9,.55),(0xB194E1,0)]))
    box(c,3.5,TOP,RW-7,BAR-TOP,grad_rad(392,500,351,[(0xF7E5BE,.47),(0xF7E5BE,0)]))

@lru_cache(maxsize=1)
def field():
    from area import Stock
    s,c=page(RW-7,BAR-TOP,1.,None)
    c.translate(-3.5,-TOP)
    field_drawing(c)
    return Stock(s.makeImageSnapshot(),RW-7,BAR-TOP)

def gradient(c):
    # The call background is a pale blue to rose field like the public huddle demo.
    with save(c):
        crop(c,3.5,TOP,RW-7,BAR-TOP,6.17)
        if not field().paint(c,3.5,TOP):field_drawing(c)

def people(c,t):
    join=swing(t,378.,401.,.43,2.24,2.65)
    left=RW*.5-108-115*join
    size=216.
    with save(c):
        crop(c,4,TOP,RW-8,BAR-TOP,6)
        for k,xx in ((0,left),(1,RW*.5+7)):
            if k and t<382:continue
            u=out(t,382,403,3.6) if k else 1
            r=size*(.81+.19*u)
            l=xx+size*.5-r*.5
            top=98.+size*.5-r*.5
            if u<1:l+=137*(1-u)
            at=ease(t,390,400)*(1-ease(t,406,416)) if k==1 else 1-ease(t,390,400)+ease(t,406,416)
            if t>447:at=1 if k==0 else 0
            border=WHITE if at>0 else None
            if u<1:
                c.save()
                crop(c,l,top,r*u,r,.103*r)
            avatar(c,k,l,top,r,.103,border=border,st=.02*at)
            speech=.62+.25*sin(t*.4)+.09*sin(t*.813)
            badge(c,k,l+9,top+r-18,at>.5,speech,at<.5)
            if u<1:c.restore()

def menu(c,t):
    amt=ease(t,459,465)*(1-ease(t,494,497))
    if amt<=.002:return
    q=1-amt
    x=STATUS_LEFT;y=STATUS_TOP+STATUS_HEIGHT+5.25
    w=192;h=44
    hot=ease(t,471.7,477.7)
    with save(c,x,y,1-.06*q):
        crop(c,-13,-13,w+26,(h+26)*amt,9)
        box(c,0,3,w,h,0x17121D,8,.21,blur=5.8)
        box(c,0,0,w,h,WHITE,8)
        box(c,0,0,w,h,0x141017,8,.12,s=.7)
        hi=blend(ACCENT,0x075485,joinvalue(t,*CHOOSE))
        box(c,0,8,w,28,blend(WHITE,hi,hot))
        icon(c,'memo',21,h/2,16,blend(SUB,WHITE,hot))
        ui(c,'Start AI notes',37.4,h*.5+.1,15,400,blend(UI,WHITE,hot))

def confirm(c,t):
    p=ease(t,495,502)*(1-ease(t,548,553))
    if p<=.001:return
    hot=ease(t,528.4,534.4)
    state=joinvalue(t,*START)
    from exposure import darken_when_covered
    if not darken_when_covered(c,RW,RH,RR,p*.57,BLACK):
        with save(c):
            crop(c,0,0,RW,RH,RR)
            box(c,0,0,RW,RH,BLACK,0,p*.57)
    w=498.;h=73.
    with save(c,RW*.5,RH*.5+(1-p)*9,.982+.018*p,origin=(w/2,h/2)):
        if p<.995:c.saveLayerAlpha(None,round(p*255))
        box(c,0,2,w,h,BLACK,7,.16,blur=9.)
        box(c,0,0,w,h,WHITE,7.44)
        ui(c,'Everyone ready to start Slack AI notes?',20.5,36.73,15.,700)
        box(c,314,20.5,78,32,0x929192,5.3,s=.9)
        ui(c,'Cancel',353,36.5,14.5,700,UI,'center')
        box(c,401,20.5,77,32,blend(blend(GREEN,0x148567,hot),0x006444,state),5.3)
        ui(c,'Start',439.5,36.5,14.5,700,WHITE,'center')
        if p<.995:c.restore()
def body(c,t):
    frame_bg(c);gradient(c);people(c,t)
    status(c,t)
    controls(c)
    menu(c,t);confirm(c,t)

def off_position(t):
    return STATUS_LEFT+72.,STATUS_TOP+17.
def menu_position(t):
    return STATUS_LEFT+96.,STATUS_TOP+STATUS_HEIGHT+31.
def yes_position(t):
    return RW*.5+193.5,RH*.5+5.7

def point(t):
    # During a camera move the pointer has a screen-space trajectory of its
    # own. Transform back to application space for the actual press and draw.
    a=off_position(t)
    b=menu_position(t)
    d=yes_position(t)
    q=window(t)
    def local(pos):
        x,y=pos
        return (x-q.x)/q.z,(y-q.y)/q.z
    if t<459:
        f=swing(t,416,451,.413,1.85,2.27)
        return local(cubic((1280.,765.),(1063.,790.),(603.,708.),window(451.).p(*a),f))
    if t<494:
        f=swing(t,461,484,.43,1.7,2.23)
        return cubic(a,(a[0],93),(b[0]+5,b[1]-3),b,f)
    # The menu and pointer stand still together from press through release.
    # Arc under the dialog while the camera turns towards the confirmation.
    if t<533.:
        start=window(494.).p(*b)
        stop=window(533.).p(*d)
        f=swing(t,494.,533.,.47,1.77,2.1)
        return local(cubic(start,(805.,771.),(1494.,780.),stop,f))
    return d
def pointer(c,t):
    if t<416 or t>=554:return
    a=out(t,416,423,2.83)*(1-ease(t,547,554))
    if a<.004:return
    pulse=sum(joinvalue(t,*k) for k in (OFF,CHOOSE,START))
    x,y=point(t)
    arrow(c,x,y,20.3*a,pulse)

def window(t):
    q=swing(t,361,388,.34,2.2,3.42)
    target=2.18
    startxy=(1344.,611.)
    z=mix(.39,target,q)+.021*oscill(t,388,14,9)
    xx,yy=vblend(startxy,(CX,CY+2),q)
    orig=(xx-z*RW*.5,yy-z*RH*.5)
    zoom=swing(t,401.,435.,.39,2.2,2.82)
    focus=swing(t,494.,516.,.45,1.87,2.54)
    lock=swing(t,548.,578.,.37,2.,2.83)
    z=mix(z,3.35,zoom)
    x,y=vblend(orig,(188,352),zoom)
    # Let the confirmation occupy the full phone-safe area. The old status
    # chip clears the upper edge and the toolbar stays below the frame.
    modal_scale=3.64
    z=mix(z,modal_scale,focus)
    x=mix(x,CX-modal_scale*RW*.5,focus)
    y=mix(y,500.-modal_scale*RH*.5,focus)
    z=mix(z,7.56,lock)
    x=mix(x,145.,lock);y=mix(y,56.,lock)
    return View(x,y,z)

def title(c,t):
    h=say('Turn on AI notes.',143)
    if not 408.<t<502:return
    z=ease(t,490,502)
    phrase=h.parts('Turn on','AI notes.')
    with save(c,CX,168-102*z,1,0,zy=1-z):
        for j,run in enumerate(phrase):
            s=414.+j*7.75
            f=out(t,s,s+12,2.83)
            y=-h.cy
            if f>.005:
                col=blend(0x1465A5,VIOLET,ease(t,s+4,s+21)) if j else VIOLET
                rolling(c,run,-h.cx+run.cx,y,f,col,-1,0x99BCDB)
def paint(c,t,style=0):
    if t<396:
        channel(c,t,style)
        if t>=381:
            box(c,0,0,W,H,PULP,a=ease(t,381,396))
    else:box(c,0,0,W,H,PULP)
    if t>361:
        q=window(t)
        with q.draw(c):
            fade=out(t,361,369)
            if fade<.998:c.saveLayerAlpha(None,round(fade*255))
            box(c,0,6,RW,RH,0x291832,12,.132,blur=15.)
            body(c,t)
            pointer(c,t)
            if fade<.998:c.restore()
    title(c,t)

def test():
    moments=(369,395,428,451,481,509,541,557,591)
    s,c=page(W*3,3*H,.246,PULP)
    for i,t in enumerate(moments):
        with save(c,i%3*W,i//3*H):
            crop(c,0,0,W,H,0,False)
            paint(c,t)
    export(s,D/'cache'/'room-A.png')
if __name__=='__main__':test()
