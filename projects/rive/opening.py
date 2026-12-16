"""Question to proof. One counter in one letter is the door into the film."""
from motion import *
@memo(1)
def line_one():
    r=Type('What if play listened back?',144)
    a,cut,x,y=tapped_p(r)
    p=union(a,r.part('lay'))
    return r,r.part('What if'),p,cut,x,y
@memo(1)
def play_parts():
    line,*_=line_one()
    p=tapped_p(line)[0];tail=line.part('lay')
    return p,tail,bounds(tail)[0]
def pigment_front(f):
    a=s(f,68,136);l=527+264*a
    return linear((l-113,457),(l+263,632),[RUBY,RED,HONEY,RED,RUBY],[0,.24,.46,.66,1])
def early(c,f):
    word,first,tinted,cut,px,py=line_one()
    markx=middle(tinted)[0]
    pivot=middle(first)
    t=smooth(f,27,51)
    travel=smooth(f,51,70)
    x=mix(mix(CX,markx,t),px-1,travel)
    h=knots(f,(0,552),(5,482),(12,647,rushout),(23,3310,q),(29,3200),(47,154,q),(53,198,rushout),(69,49,q),(78,0,q))
    gap=knots(f,(0,0),(7,0),(14,39),(23,159),(29,187),(34,229),(49,0,q))
    light=knots(f,(0,.07),(13,.69),(25,.24),(43,.34),(52,0),(68,.25))
    material=Voice(hover=tri(f,1,11,21)*.47,spread=gap,
        open=light,sheen=light*.34,skin=2,detail=1-.7*t,squash=.13*tri(f,0,5,12))
    size_a=mix(1.47,1,t)
    x_a=mix(CX,pivot[0],t)
    y_a=mix(CY,pivot[1],t)
    def phrase(v):
        stretch(c,first,v,*pivot,size_a,size_a,dx=x_a-pivot[0],dy=y_a-pivot[1])
    if 15<=f<32:phrase(WHITE)
    if f>=41:
        for i,k in enumerate(('listened','back?')):
            start=41+8*i
            p=word.part(k)
            u=out(f,start,start+19)
            with win(c,word.left-20,430,word.w+55,160):
                fill(c,mapxy(p,60*(1-u),126*(1-u)),PAPER,s(f,start,start+6))
    xv=x+31*(1-t)
    yv=mix(CY+11*bump(f,8,31),py,travel)-14*bump(f,51,70)
    def main():
        stage(c,material,xv,yv,h)
    if f<59:main()
    else:
        u=trail(f,59,76,1.0,7.4)
        p,tail,start=play_parts()
        # 'lay' travels on the tip of the play sign, arriving at exactly the
        # shaped advance when it reaches the counter. Never bury the l.
        join=xv+R0[12,0]*h/960+9
        lead=mix(px,start,u)
        dx=4.5*math.log1p(exp((join-lead)/4.5))*(1-s(f,67,72))
        grade=pigment_front(f);alpha=s(f,59,65)
        stretch(c,p,grade,px,py,u,u,a=alpha)
        stretch(c,tail,grade,px,py,u,u,dx=dx,a=alpha)
        main()
        if f>64:
            fill(c,triangle(h/960,xv+18.5*h/960,yv),INK,s(f,64,72))
    if f>=32:
        phrase(color(WHITE,PAPER,s(f,32,49)))
        if f<=48:
            p=mapxy(folds(material,-1),xv,yv,h/960)
            with masked(c,p):phrase(INK)
def name(c,f,aperture=9999):
    u=unit(f,157,236)
    em=261-23*rushout(u)-62*(1-s(f,151,167))
    txt=Type('In Rive,',em,CX-45*(1-s(aperture,400,1280)),CY,maximum=aperture*.595)
    txt.draw(c,WHITE,s(aperture,122,326))
def portal(c,f):
    r,prefix,p,cut,x,y=line_one()
    t=smooth(f,133,173)
    sx=math.exp(math.log(106)*t)
    xx=mix(x,CX,s(f,123,154));yy=mix(y,CY,s(f,128,157))
    with tx(c,xx,yy,sx):
        c.translate(-x,-y)
        fill(c,prefix,PAPER)
        fill(c,r.part('listened back?'),PAPER)
        fill(c,p,pigment_front(f))
    if f>=147:
        hole=mapxy(cut,xx-x*sx,yy-y*sx,sx)
        extent=size(hole)[0]
        if extent>1950:name(c,f,extent)
        else:
            with win(c,0,380,W,320),masked(c,hole):name(c,f,extent)
@memo(1)
def interactive():
    r=Type('design interactive animation',134)
    p0=r.part('design')
    p1=r.part('interactive')
    p2=r.part('animation')
    join=(bounds(r.part('inter'))[2]+bounds(r.part('active'))[0])/2
    return r,p0,p1,p2,join
def hovering(c,f):
    r,p0,p1,p2,join=interactive()
    if f<259:
        t1=s(f,229,247)
        t2=s(f,240,258)
        q0=bounds(p0)[2]
        q1=bounds(p1)[2]
        dx=.5*((q1-q0)*(1-t1)+(r.right-q1)*(1-t2))
        fill(c,mapxy(p0,dx,0),INK)
        partial(c,mapxy(p1,dx,0),t1,INK)
        partial(c,mapxy(p2,dx,0),t2,INK)
    else:
        # A single stylus pass, independent from the drums. The text is
        # shaped once, then the same advances respond to the pointer.
        fx=knots(f,(252,1420),(279,1103,q),(288,1062),(309,649),(325,join),(332,join))
        fy=knots(f,(252,1165),(279,552,q),(294,545),(314,551),(326,538))
        contact=hold(f,266,281,320,337)
        press=smooth(f,325,356)
        displacement=press*1290+128*sin(pi*press)
        fill(c,mapxy(p0,-displacement),INK)
        fill(c,mapxy(p2,displacement),INK)
        for i,path in r.pieces():
            if not (7<=i<18):continue
            xm,ym=middle(path)
            amount=contact*math.exp(-((xm-fx)/164)**2)
            v=color(INK,RUBY,amount)
            delta=displacement if i>=12 else -displacement
            stretch(c,path,v,xm,r.base,1,1+.091*amount,dx=delta,dy=-30*amount)
        if f<=340:cursor(c,fx,fy,1.58,1-s(f,328,335),tri(f,319,326,337))
def app(c,f,maximum=None,x=CX):
    r=Type('for your app.',177+26*out(f,337,373),x,CY,maximum=maximum)
    r.draw(c,PAPER)
def show(c,f):
    field(c,INK)
    if f<78:early(c,f)
    elif f<174:portal(c,f)
    elif f<246:name(c,f)
    if 205<=f<356:
        t=smooth(f,208,246)
        if t>=1:field(c,PAPER);hovering(c,f)
        elif t>0:
            swatch(c,t,PAPER)
            with win(c,0,393,W,294),masked(c,front(mix(-770,2420,t),164)):hovering(c,f)
    if f>=325:
        u=smooth(f,325,356)
        if u>=1:
            field(c,INK)
            app(c,f)
        else:
            x=interactive()[-1]
            aperture=x+1290*u
            wave=330*(sin(pi*u)**1.35)
            left=front(x-1290*u,wave)
            right=front(x+1290*u,-wave)
            with masked(c,left,True),masked(c,right):
                field(c,INK)
                inner=2580*u-wave*.96-56
                if f>=331 and inner>2:app(c,f,inner,mix(x,CX,s(f,338,349)))
                fill(c,s_curve(aperture,-wave),RUBY,1,wave*.36)
                fill(c,s_curve(x-1290*u,wave),HONEY,1,wave*.24)
