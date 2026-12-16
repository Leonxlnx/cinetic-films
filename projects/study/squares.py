"""Give each unprinted unit exactly one half-turn."""
from ledger import *
PITCH_U=130.
TOP=(960.-3.5*PITCH_U,540.-3.5*PITCH_U)
FOLD=[(17.979,.402,.042),(18.272,.436,.045)]
REVEAL=19.092
RELEASE=19.16
SHUTTERS=[(0.,3,'9'),(3.,4,'16')]
def side(k):return (k+3)*PITCH_U
def state(t,k,i,j):
    start,w,d=FOLD[k]
    lag=(i+j)*d+.013*((j,i)[k])
    return ease(t,start+lag,start+lag+w,1.596)
def factor_ink(k):
    s=side(k)
    p=shape(('3 × 3','4 × 4')[k],'Semibold',-.018)[0]
    return fitted(p,s*.5,s*.5,h=s*.25,ax=.5,ay=.5)
def number_ink(k):
    s=side(k)
    return fitted(SHUTTERS[k][2],s*.5,s*.5,h=s*(.587 if not k else .451),k='Heavy',ls=-.009,ax=.5,ay=.5)
def stamp(c,q,n,answer=0.):
    u=PITCH_U
    c.drawPath(q,paint(BLACK))
    if answer>0.:
        setclip(c,q)
        for k in range(1,n):
            line0(c,(k*u,0.),(k*u,n*u),.011*u,WHITE,.398*answer)
            line0(c,(0.,k*u),(n*u,k*u),.011*u,WHITE,.398*answer)
        c.restore()
def tile(c,k,i,j,d,front,back):
    # The larger cutouts lift off the sheet. These little squares turn
    # inward instead, on a pin that goes down with the rearward edge.
    u=PITCH_U
    x=i*u;y=j*u
    dx=x+.5*u;dy=y+.5*u
    h=.024*u;F=4.37*u
    a=cos(pi*d)
    b=sin(pi*d)
    r=1. if a>0. else -1.
    face=abs(a)
    bias=h+.5*u*b
    c.save()
    c.clipRect(rect(x,y,u,u))
    # Along the pin use (l,s) = (x,y) on the first group and (-y,x)
    # on the other. The nearest edge is always l = -u/2.
    def xy(l,s=0.):return (dx+l,dy+s) if not k else (dx+s,dy-l)
    def pin(l,s,z):
        depth=bias+l*b-z*a
        p=1./(1.+depth/F)
        return xy((l*a+z*b)*p,s*p)
    edge=[pin(-.5*u,v,z) for v,z in [(-.5*u,-h),(.5*u,-h),(.5*u,h),(-.5*u,h)]]
    lift=ramp(b,.0,.19)
    floor=tint(WHITE,0xD5D5D6,lift)
    dep=tint(floor,0x404042,.381*lift)
    c.drawRect(rect(x,y,u,u),gradient([xy(-.5*u),xy(.5*u)],[dep,floor]))
    lip=-.5*u*a
    gap=.011*u+.302*u*b
    # The cast shadow travels with the lip, continuously through the
    # moment when the printing on the reverse becomes visible.
    for sign in (-1.,1.):
        poly=polygon([xy(lip,-.5*u),xy(lip,.5*u),xy(lip+sign*gap,.5*u),xy(lip+sign*gap,-.5*u)])
        colors=[color(BLACK,.568*b*b),color(BLACK,0.)]
        shine=sk.GradientShader.MakeLinear([sk.Point(*xy(lip)),sk.Point(*xy(lip+sign*gap))],colors)
        c.drawPath(poly,sk.Paint(AntiAlias=True,Shader=shine))
    # The front of a thick plate disappears just before 90° in a
    # perspective view. A cosine test alone briefly prints a reversed
    # sliver over its edge. The two conditions below are the signs of
    # the projected widths of the edge and the forward face.
    if b*(F+bias)>.5*u+.001:
        c.drawPath(polygon(edge),gradient([edge[0],edge[-1]],[0x0B0B0C,0x3D3E41,0x777779],[0.,.71,1.]))
        line0(c,edge[2],edge[3],u*.0098,WHITE,.76*b*ramp(b,.11,.265))
    if face*(F+bias)>h+.001:
        # L and normal change sign together at a quarter-turn. Draw each
        # glyph in the paper's coordinates, including when foreshortened.
        scale=1./(1.+(bias-h*face)/F)
        l=r*h*b*scale
        g=r*b/F*scale
        if not k:mat=(face*scale,0.,l,0.,scale,0.,g,0.,1.)
        else:mat=(scale,0.,0.,0.,face*scale,-l,0.,-g,1.)
        xf(c,dx,dy)
        c.concat(sk.Matrix.MakeAll(*mat))
        c.translate(-dx,-dy)
        c.clipRect(rect(x,y,u,u),doAntiAlias=True)
        bright=tint(WHITE,0xE2E2E3,b*b)
        dark=tint(WHITE,0x858688,b*b)
        c.drawRect(rect(x,y,u,u),gradient([xy(-.5*r*u),xy(.5*r*u)],[bright,dark]))
        c.drawPath(front if r>0 else back,paint(BLACK))
        c.restore()
    c.restore()
def hinge(c,t,k,i,j,d,front,back,style=0):
    if style==1:return tile(c,k,i,j,d,front,back)
    # The facing text is drawn in the material coordinate system.
    # All tiles are one unit square and their pivots are one pitch apart.
    u=PITCH_U
    x=i*u;y=j*u
    dx=x+.5*u;dy=y+.5*u
    p=pi*d
    a=cos(p)
    b=sin(p)
    depth=.037*b
    c.save()
    c.clipRect(rect(x,y,u,u))
    square(c,x,y,u,tint(WHITE,0xACADAE if style else 0x151515,clip(b*11.)))
    flip=a<0.
    perspective=(-1. if flip else 1.)*b/(u*5.012)
    sx,sy,gx,gy=(abs(a),1.,perspective,0.) if not k else (1.,abs(a),0.,-perspective)
    if a>-.997 and a<.997:
        idle=depth*u*(3.25 if style else 2.)
        metal=0x262628 if style else 0x888888
        if k:line0(c,(x,dy+.5*u*a),(x+u,dy+.5*u*a),idle,metal,.79)
        else:line0(c,(dx-.5*u*a,y),(dx-.5*u*a,y+u),idle,metal,.79)
    if abs(a)>.002:
        xf(c,dx,dy)
        c.concat(sk.Matrix.MakeAll(sx,0.,0.,0.,sy,0.,gx,gy,1.))
        c.translate(-dx,-dy)
        c.clipRect(rect(x,y,u,u),doAntiAlias=True)
        bright=tint(WHITE,0xC6C7C7,b*b*.62)
        dark=tint(WHITE,0x8B8C8D,b*b*.92)
        corners=[(x,y),(x+u,y+.19*u)] if not k else [(x+.11*u,y+u),(x,y)]
        c.drawPath(polygon([(x,y),(x+u,y),(x+u,y+u),(x,y+u)]),
                   gradient(corners,[dark,bright] if flip else [bright,dark]))
        c.drawPath(back if flip else front,paint(BLACK))
        c.restore()
    c.restore()
def face(c,t,k,style=0):
    offset,n,label=SHUTTERS[k]
    u=PITCH_U
    s=u*n
    a=arrival(t,17.423+.107*k,17.723+.121*k,3.588)
    f=FOLD[k]
    last=f[0]+f[1]+(n-1)*(2.*f[2]+.013)
    active=f[0]<=t<last
    xf(c,offset*u,offset*u)
    # One uninterrupted set of rulings, under the shadows of the four
    # large pieces. Only the faces in motion replace any paper. This
    # avoids momentarily doubling the grid when the first unit tips.
    fixed=[sk.Path(),sk.Path()]
    if active:
        front=factor_ink(k)
        back=number_ink(k)
        for j in range(n):
            for i in range(n):
                d=state(t,k,i,j)
                if 0.<d<1.:hinge(c,t,k,i,j,d,front,back,style)
                else:fixed[int(d>=1.)].addRect(rect(i*u,j*u,u,u))
    for j in range(1,n):
        line0(c,(u*j,0.),(u*j,s),.017*u,BLACK,.45)
        line0(c,(0.,u*j),(s,u*j),.017*u,BLACK,.45)
    if active:
        for cover,shape in zip(fixed,[front,back]):
            if cover.isEmpty():continue
            c.save()
            c.clipPath(cover,doAntiAlias=False)
            c.drawPath(shape,paint(BLACK))
            c.restore()
    elif t>=last:
        r=(1.-ramp(t,REVEAL-.135,RELEASE))*ramp(t,last,last+.056)
        stamp(c,number_ink(k),n,r)
    elif a>0.:
        rectclip(c,0.,s*.293,s,s*.411)
        translated(c,factor_ink(k),0.,s*.425*(1.-a),paint(BLACK))
        c.restore()
    c.restore()
def total(c,t,design=0):
    c.clear(color(PAPER))
    xf(c,*TOP)
    def imprint(board):
        face(board,t,0,design);face(board,t,1,design)
    register(c,PITCH_U,.0,.0,.0,(t-24.)*1.263,0.,0,0.,0.,0.,imprint=imprint)
    c.restore()
