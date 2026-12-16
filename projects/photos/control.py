"""Android Photos controls measured from Play, the Photos launch clip and Viewer."""
from plates import *

def motion_press(f,hit,hold=4,tail=12):
    return ease(f,hit-4,hit+1)*(1-out(f,hit+hold,hit+hold+tail,2.4))

def heading(p,f,alpha=1,dy=0):
    h=211
    y=103
    favorite=433
    more=484
    star=1586
    dots=1789
    with p.scope(0,dy):
        p.box(0,0,1920,h+1,0,WHITE,alpha)
        p.glyph('arrow_back',111,y,77,INK,a=alpha)
        p.label('Oct 5, 2021',960,y-36,53,INK,470,.5,alpha)
        p.label('6:09 AM • Cappadocia, Türkiye',960,y+39,43,SUB,414,.5,alpha)
        # Star fills center-out on release, then settles into the menu's place.
        size=.92+(.08*(1-motion_press(f,favorite,1)))+.24*(out(f,favorite+2,favorite+9)-ease(f,favorite+8,favorite+23))
        fill=out(f,favorite+1,favorite+13,1.9)
        p.tap(star,y,f,favorite,3,69,BLUE,.14*alpha)
        p.glyph('star',star,y,91*size,INK,0,417,alpha)
        if fill:
            with p.scope():
                if fill<.999:p.clip(*C(star,y,104*fill,104*fill),48*fill)
                p.glyph('star',star,y,91*size,INK,1,417,alpha)
        p.tap(dots,y,f,more,4,70,BLUE,.12*alpha)
        p.glyph('more_vert',dots,y,80-5*motion_press(f,more),INK,0,440,alpha)

def lens(p,x,y,s,c,a=1):
    # Lens's interrupted lower-right corner.
    with p.scope(x,y,s/24):
        p.box(-9,-9,18,18,5.6,c,a,2)
        p.box(-2,-11,4,4,0,DUSK,a)
        p.box(-10.9,-2,3.8,4,0,DUSK,a)
        p.box(7.1,-2,3.8,13,0,DUSK,a)
        p.box(-2,7.2,12.6,3.8,0,DUSK,a)
        p.dot(-.1,-.1,3.65,c,a)
        p.dot(7,7,2.7,c,a)

def overflow(p,f):
    """First lines of the single-image More menu in light mode."""
    a=out(f,486,499,2.1)*(1-ease(f,550,559))
    if a<.002:return
    g=out(f,486,506,3.25)
    w=910
    h=2190
    xx=1858-45*out(f,486,523,2.56)
    yy=68+28*(1-g)-123*ease(f,550,564)
    q=1-.12*(1-g)
    with p.scope(xx,yy,q,w,0):
        width=lerp(195,w,g)
        height=lerp(0,1325,out(f,486,510,2.3))
        p.shadow(w-width,0,width,min(h,height),25,.20*a,25,11)
        p.box(w-width,0,width,min(h,height),25,DUSK,a)
        with p.scope():
            p.clip(w-width,0,width,min(h,height),25)
            steps=[
              ('info','About',120),
              ('lens','Google Lens',303),
              ('brush','Create',486),
              ('shopping_cart','Order photo',741),
              ('open_in_new','Use as',903),
              ('slideshow','Slideshow',1107)
            ]
            for i,(name,s,y) in enumerate(steps):
                op=a*out(f,488+i*1.5,500+i*1.5)
                if i==2:
                    v=motion_press(f,548,4,13)
                    p.box(0,y-91,w,182,0,BLUE,.105*v*op)
                    p.tap(321,y,f,548,4,70,BLUE,.125*op)
                if name=='lens':
                    if op>.01:lens(p,110,y,78,SUB,op)
                else:p.glyph(name,110,y,81,SUB,0,395,op)
                p.label(s,220,y,57,INK,411,0,op)
            p.box(0,613,w,2,0,0xc0c7d2,a)

def clapper(p,x,y,d,c=INK,a=1):
    # The current maker mark adds a glint inside an interrupted slate.
    with p.scope(x,y,d/24):
        p.glyph('movie',0,0,24,c,0,407,a)
        p.box(.15,.3,10.5,10,0,WHITE,a)
        path=sk.Path()
        path.moveTo(6.,.2)
        path.cubicTo(5.5,3.65,4.0,5.35,.2,6.)
        path.cubicTo(3.9,6.6,5.4,8.35,6.,11.8)
        path.cubicTo(6.6,8.35,8.1,6.6,11.8,6.)
        path.cubicTo(8.,5.35,6.5,3.65,6.,.2)
        p.c.drawPath(path,paint(c,a))

def options(p,f,x,y,w,z,action,hit,shownew=False,rows=4):
    """Create menu, in local measured portrait dp × 3. Album is the first row."""
    names=['Album','Video maker','Collage','Cinematic photo']
    glyphs=['photo_album','movie','auto_awesome_mosaic','switch_video']
    with p.scope(x,y,z):
        p.shadow(0,0,w,1640,94,.12,21,6)
        p.box(0,0,w,1640,94)
        p.label('Create',65,126,56,INK,497,0)
        for i,(name,glyph) in enumerate(zip(names,glyphs)):
            if i>=rows:break
            h=291+i*181
            b=motion_press(f,hit)
            if i==action:
                p.box(19,h-87,w-38,174,60,BLUE,b*.073)
                p.tap(444,h,f,hit,4,77,BLUE,.15)
            if glyph=='movie':clapper(p,118,h,78)
            else:p.glyph(glyph,118,h,76,INK,0,409)
            lab=p.label(name,235,h,54,INK,400,0)
            if i==1 and shownew:
                px=235+lab+94
                p.box(*C(px,h,108,52),26,0xb3261e)
                p.label('New',px,h,36,WHITE,488)
        return x+444*z,y+(291+action*181)*z

def pale_save(p,x,y,f,hit,w=305,h=139,a=1,legend=1):
    push=motion_press(f,hit,4,11)
    with p.scope(x,y,1-.054*push):
        p.box(*C(0,0,w,h),h/2,mix(0xa8c7fa,0xd3e3fd,push),a)
        if w>188:
            p.label('Save',0,0,61,0x062e6f,508,.5,a*legend)
        p.tap(0,0,f,hit,3,73,INK,.13*a)

