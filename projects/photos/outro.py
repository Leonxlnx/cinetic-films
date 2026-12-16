"""From the landing into the recorded result, ready to share. Nothing is sent."""
from edit import *
import flight

SAVE=2299
SHARE=2364
LINK=F(189)
COPY=F(191)
RESOLVE=F(192)
def controls(p,f):
    """The lower row belongs to the saved video, the upper row to the editor."""
    seen=out(f,2320,2343,3.4)
    if not seen:return
    b=motion_press(f,SHARE)
    y=938+142*(1-seen)
    for i,(name,icon) in enumerate((
        ('Share','share'),('Edit','tune'),('Add to','add'),('Trash','delete'))):
        cx=331+419*i
        with p.scope(cx,y,1-.06*b*int(i==0)):
            p.glyph(icon,0,-36,77,INK,0,410,seen)
            p.label(name,0,53,46,INK,486,.5,seen)
    p.tap(331,y-13,f,SHARE,4,74,BLUE,.14)

def preview(p,f):
    p.clear()
    frame=min(f,END-1)
    k,v=flight.uv_for(frame)
    enter=quint(f,2227,2277)
    saved=glide(f,2306,2337,1.58)
    w=1920-610*enter+610*saved
    h=w*9/16
    x=(1920-w)*.5
    y=lerp(176*enter,-314,saved)
    with p.scope():
        p.clip(x,y,w,h,62*enter*(1-saved))
        flight.image(p,k,v,x,y,w,h)
    # The same frame remains on the screen when the edit becomes a playable file.
    if f<2325:
        g=out(f,2261,2277)*(1-ease(f,2304,2311))
        if g:
            button(p,1553,96,'Save',None,263,112,motion_press(f,SAVE),True,g,48)
            p.tap(1553,96,f,SAVE,4,68,0xb6d5ff,.31*g)
            p.glyph('close',346,96,72,INK,a=g)
            transport(p,960,y+h+92,1397,f,9,9,f<END,g,True)
    if saved:
        saved=ease(f,2324,2338)*(1-ease(f,2365,2369))
        # Video transport at its genuine duration. No fictitious export notification.
        cx=960
        cy=419
        p.dot(cx,cy,85,0x141619,.51*saved)
        p.glyph('replay',cx,cy,90,WHITE,a=saved)
        p.grad(0,574,1920,192,[(0x09131f,0),(0x09131f,.44*saved)])
        p.label('0:09',145,695,42,WHITE,478,.5,saved)
        p.line(261,695,1640,695,11,WHITE,.9*saved)
        p.dot(1640,695,17,WHITE,saved)
        p.glyph('volume_up',1778,695,59,WHITE,1,a=saved)
        controls(p,f)

def sharing(p,f):
    """Reframe the same clip, now checked in the Android share sheet."""
    p.clear()
    g=glide(f,2368,2401,1.78)
    warm=out(f,2389,2457,2.1)
    a=out(f,2390,2406)*(1-ease(f,2434,2450))
    if f<2379:
        with p.scope(0,206*ease(f,2368,2379)):controls(p,f)
    w=1920-797*g+57*warm
    h=w*9/16
    x=960-w/2
    y=lerp(-314,178,g)-19*warm-99*out(f,LINK+4,LINK+38,2.4)
    k,v=flight.uv_for(END-1)
    with p.scope():
        p.clip(x,y,w,h,35*g)
        flight.image(p,k,v,x,y,w,h)
        # Standard upper-left check, lower-right edit and a play target in the preview.
        if a:
            xx=x+74
            yy=y+70
            p.dot(xx,yy,40,WHITE,a)
            p.glyph('check',xx,yy,57,INK,1,500,a)
            p.dot(960,y+.50*h,68,0x0d1520,.55*a)
            p.glyph('play_arrow',968,y+.50*h,85,WHITE,1,a=a)
            p.dot(x+w-77,y+h-74,47,0x14171c,.62*a)
            p.glyph('edit',x+w-77,y+h-74,58,WHITE,a=a)
    p.glyph('close',238,89,65,INK,a=a)
    p.label('Share',960,89,55,INK,505,.5,a)
    rise=out(f,2379,2403,3.4)
    yb=lerp(1086,944,rise)
    with p.travel(f,lambda t:142*out(t,2379,2403,3.4),.266,(176,yb-100,1550,200)):
        for j,(icon,label,cx,w) in enumerate((
            ('link','Create link',471,451),('add','Add to album',978,505),('content_copy','Copy',1426,330))):
            push=motion_press(f,LINK,4,16) if j==0 else 0
            button(p,cx,yb,label,icon,w,125,push,False,rise,48)
        p.tap(471,yb,f,LINK,6,71,BLUE,.14)

def sharing_link(p,f):
    """Top of Android's link preview. Never generate a URL or contact list."""
    sharing(p,f)
    t=out(f,LINK+4,LINK+32,3.1)
    if not t:return
    drift=ease(f,2462,2526)
    p.box(0,0,1920,1080,0,0x0b121e,.39*t)
    def edge(u):return lerp(1096,438,out(u,LINK+4,LINK+32,3.1))-23*ease(u,2462,2526)
    top=edge(f)
    x=960
    factor=4.23+.055*drift
    with p.travel(f,edge,.31,(0,top-75,1920,1020)),p.scope(x,top,factor,206,0):
        body=0xeff3fa
        p.box(0,0,412,417,27,body)
        p.box(*C(206,10,64,4),2,0xc0c7d0)
        p.label('Sharing link',16,39,17.4,INK,415,0)
        p.box(16,68,380,72,12,0xe1e7f0)
        photo(p,130,24,76,56,56,7)
        p.label('Google Photos',96,94,12.9,INK,490,0)
        # A domain without a token is enough to identify the destination.
        p.label('https://photos.app.goo.gl/…',96,114,12.8,SUB,410,0)
        b=motion_press(f,COPY,5)
        p.glyph('content_copy',369,104,21-1.6*b,INK,0,397)
        p.tap(369,104,f,COPY,5,16,BLUE,.14,.67)
        p.box(16,158,380,.45,0xc0c7d0)

def signature(p,f):
    # The closing sheet reveals the unmodified Google Photos signature.
    p.clear()
    rise=out(f,2520,2580,2.7)
    settle=out(f,2560,2628,2.58)
    h=90+5*rise+1.6*settle
    p.brand(960,544-4*rise,h)
def scene(p,f):
    if f<2227:flight.scene(p,f)
    elif f<2369:preview(p,f)
    elif f<2506:sharing_link(p,f)
    else:
        signature(p,f)
        if f<2547:
            exit=quint(f,2506,2547)
            with p.travel(f,lambda t:1090*quint(t,2506,2547),.295),p.scope(0,1090*exit):
                p.clip(0,0,1920,1080)
                sharing_link(p,f)

