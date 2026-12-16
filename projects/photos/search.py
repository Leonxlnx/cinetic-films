"""Cold open. The product masthead becomes the app header, then the search action."""
from control import *
import cinema

SEARCH=107
LETTERS=(147,157,165,171,187,194,203,220)
SUBMIT=240
QUERY='balloons'
MEMORIES=((107,'Highlights'),(105,'5 years ago'),(112,'Cappadocia'))

def opening(p,f):
    """The first arc of the pinwheel stays untransformed until the app owns it."""
    hero=out(f,-4,40,2.2)
    launch=quint(f,38,77)
    slide=glide(f,57,90,1.66)
    glow=out(f,4,43,3.8)
    y=lerp(169,136,launch)
    h=85+3*hero
    a=1-ease(f,41,58)
    w=h*175/28
    ph=h*1.14
    xmark=960-(h*.39+w)/2
    wordx=xmark+ph/2+h*.39
    wmem=lerp(805,623,launch)
    hmem=lerp(910,780,launch)
    top=lerp(379-76*hero,268,launch)
    p.clear()
    d=1545*slide
    with p.travel(f,lambda t:1545*glide(t,57,90,1.66),.271),p.scope(0,-d):
        if slide<.28:
            if a>.002:
                with p.layer((wordx-9,y-h,1.05*w,h*2),a):
                    with p.scope(wordx,y-h/2,h/28):
                        vector('wordmark.svg').render(p.c)
            # Brand and application pinwheels are the same Play texture at the same white point.
            logo(p,lerp(xmark,128,launch),y,lerp(ph,109,launch))
            for j,(xx,icon) in enumerate([(1439,'add'),(1614,'notifications')]):
                enter=out(f,47+j*3,67+j*3)
                p.glyph(icon,xx,y+35*(1-enter),75,SUB,a=enter)
            av=out(f,52,71)
            if av>.002:
                with p.layer((1684,y-70,205,172),av):
                    account(p,1791,y+35*(1-av),106)
        if slide<.82:
            for i,(k,title) in enumerate(MEMORIES):
                step=out(f,(-1,4,9)[i],(26,39,44)[i],2.65)
                x=960+(i-1)*(wmem+28)
                yy=top+(1-step)*(49,18,79)[i]
                ang=(i-1)*.025
                # Preserve the horizon, but travel over real imagery at different distances.
                xx=x-wmem*.5
                with p.scope():
                    p.clip(xx,yy,wmem,hmem,.159*wmem)
                    sh=1-step
                    photo(p,k,xx,yy,wmem,hmem,ax=(.51,.515,.93)[i],ay=(.42,.12,.19)[i],
                          z=1.008+(.101,.078,.139)[i]*sh+.022*slide,
                          dx=ang*sh)
                    # Memory titles use the original chrome's lower safety area.
                    fade=out(f,17+2*i,35+2*i)
                    p.grad(xx,yy+hmem*.45,wmem,hmem*.56,
                       [(0x041120,0),(0x041120,.185*fade),(0x07121f,.64*fade),(0x07121f,.74*fade)],
                       [0,.28,.66,1])
                    laby=yy+hmem*(.73+.11*launch)+19*(1-fade)
                    legible=(max(0,xx)+min(1920,xx+wmem))/2
                    p.label(title,legible,laby,57-6*launch,WHITE,487,.5,fade)
        if slide>.035:
            # One downward trip from Memories to Photos. The destination contains
            # enough of the actual day to orient the search gesture.
            top2=top+hmem+120
            datebar(p,top2-42,'Tue, Oct 5, 2021')
            g=6
            w=(1920-g*2)/3
            dy=55*out(f,84,108,2.1)
            y0=top2+54-dy
            for i,k in enumerate((130,125,124,117,115,112,109,108,107)):
                xx=(i%3)*(w+g)
                yy=y0+(i//3)*(w+g)
                photo(p,k,xx,yy,w,w,z=1.015)
    if f>58:
        edge=lambda t:801+400*(1-out(t,60,90,3.4))-5*ease(t,88,107)
        yy=edge(f)
        with p.travel(f,edge,.314,(160,yy-220,1610,440)):
            x,y=nav(p,f,yy,push=motion_press(f,SEARCH,4))
            p.tap(x,y,f,SEARCH,4,65,BLUE,.14)

def turn(p,f):
    """The separate Search action opens into the active search field."""
    opening(p,f)
    t=glide(f,108,136,1.57)
    u=quint(f,109,147)
    a=out(f,109,129)
    # Anchor the wipe to the Search circle rather than the edge of frame.
    x=lerp(1561,960,u)
    y=lerp(796,133,t)
    w=lerp(202,1600,u)
    h=lerp(202,173,u)
    r=lerp(101,86,u)
    if f>108:
        radius_fn=lambda t:lerp(80,1891,out(t,110,145,2.02))
        radius=radius_fn(f)
        travel=(radius_fn(f+.141)-radius_fn(f-.141)) if p.motion else 0
        if travel>1:
            edge=radius+travel*.5
            iris=sk.GradientShader.MakeRadial((1561,796),edge,
                [rgba(WHITE),rgba(WHITE),rgba(WHITE,0)],
                [0.,1-travel/edge,1.])
            p.c.drawCircle(1561,796,edge,sk.Paint(Shader=iris,AntiAlias=True))
        else:p.dot(1561,796,radius,WHITE)
        if t<.997:
            with p.travel(f,lambda k:lerp(796,133,glide(k,108,136,1.57)),.247):
                p.box(*C(x,y,w,h),r,mix(SKY,PALE,t),1-ease(f,121,132))
                p.glyph('search',x-w*.5+h*.5,y,88-13*t,SUB,a=1-ease(f,117,127))
        field(p,f,a=ease(f,125,138))

def key(p,x,y,w,h,val,attack=None,icon=None,special=False,search=False):
    a=attack or 0
    fill=0xabd5ff if search else 0xd7e3f7 if special else WHITE
    color=0x143859 if search else INK
    p.box(*C(x,y+3*a,w-5*a,h-5*a),h*.46 if search else h*.24,mix(fill,0x82b4ed,a))
    if icon:p.glyph(icon,x,y+3*a,58 if search else 51,color,weight=405)
    else:
        size=42 if special else 39 if len(val)>1 else 58
        p.label(val,x,y-5+4*a,size,color,409)
def keyboard(p,f):
    """English Gboard. A continuous row press and prediction response, at landscape scale."""
    settled=out(f,114,143,3.1)
    exit=glide(f,SUBMIT+2,269,1.68)
    if not settled or exit>.999:return
    def edge(t):return 351+758*(1-out(t,114,143,3.1)+glide(t,SUBMIT+2,269,1.68))
    top=edge(f)
    with p.travel(f,edge,.302,(153,top-66,1612,953)):
        board_content(p,f,top)

def board_content(p,f,top):
    x0=190
    width=1540
    stride=150
    kh=112
    rowh=128
    p.box(x0,top,width,835,75,0xe9eff8)
    n=sum(f>=a for a in LETTERS)
    predictions=[
        ('','',''),('b','be','but'),('ba','back','baby'),
        ('bal','ball','balance'),('ball','balloon','balls'),
        ('ballo','balloon','balloons'),('balloo','balloon','balloons'),
        ('balloon','balloons','ballooning'),('balloons','balloon','ballooning')
    ][n]
    p.dot(278,top+84,46,0xd3e3fd)
    p.glyph('grid_view',278,top+84,48,SUB)
    p.dot(1642,top+84,46,WHITE)
    p.glyph('mic',1642,top+84,48,SUB,1)
    if n:
        for i,v in enumerate(predictions):
            p.label(v,960+(i-1)*424,top+84,40,INK,443)
        for x in (746,1174):p.box(x,top+62,2,43,0,0x9ca5b4,.63)
    else:
        for i,ic in enumerate(('emoji_emotions','gif_box','content_paste','settings','palette')):
            p.glyph(ic,960+(i-2)*244,top+84,46,SUB)
    for row,text in enumerate(('qwertyuiop','asdfghjkl','zxcvbnm')):
        y=top+213+row*rowh
        for j,c in enumerate(text):
            x=960+(j-(len(text)-1)/2)*stride
            hit=max((motion_press(f,i,1,7) for i,l in zip(LETTERS,QUERY) if l==c),default=0)
            key(p,x,y,stride-13,kh,c,hit)
    key(p,315,top+469,204,kh,'',icon='shift',special=True)
    key(p,1605,top+469,204,kh,'',icon='backspace',special=True)
    key(p,315,top+597,204,kh,'?123',special=True)
    key(p,499,top+597,138,kh,',')
    key(p,649,top+597,138,kh,'',icon='language')
    key(p,974,top+597,484,kh,'English')
    key(p,1301,top+597,138,kh,'.')
    key(p,1548,top+597,324,kh,'',motion_press(f,SUBMIT,3,7),'search',search=True)
    p.tap(1548,top+597,f,SUBMIT,2,52,BLUE,.115)

def field(p,f,a=1):
    if a<.002:return
    shift=quint(f,SUBMIT,261)
    y=lerp(152,124,shift)
    start=lerp(223,188,shift)
    x=lerp(367,308,shift)
    size=lerp(75,73,shift)
    p.glyph('arrow_back',start,y,82,SUB,a=a)
    count=sum(f>=k for k in LETTERS)
    text=QUERY[:count]
    textw=advance(text,size,418)
    if not count:
        p.label('Search your photos',x+9,y,69,SUB,400,0,a*.73)
    else:p.label(text,x,y,size,INK,418,0,a)
    if f<=SUBMIT+4:p.box(x+textw+4,y-43,4,86,2,BLUE,a)
    p.glyph('close' if count else 'mic',1691,y,77,SUB,a=a*(1-ease(f,SUBMIT,SUBMIT+8)))
    if shift:
        p.glyph('cast',1525,y,84,SUB,a=a*ease(f,SUBMIT+7,SUBMIT+20))
        p.glyph('more_vert',1726,y,78,SUB,a=a*ease(f,SUBMIT+7,SUBMIT+20))
    p.box(173,y+117,1574,2,1,0xc0c6d0,.67*a*(1-shift))

def scene(p,f):
    if f<108:opening(p,f)
    elif f<245:
        if f<=141:turn(p,f)
        else:
            p.clear()
            field(p,f)
        keyboard(p,f)
    elif f<266:
        p.clear()
        cinema.result_tiles(p,f)
        if f<261:
            p.box(0,0,1920,225,0,WHITE)
            field(p,f)
        keyboard(p,f)
    else:cinema.scene(p,f)

