"""The leading bristles, pressure wave and moving edge of the first impression."""
from stroke import *
MATERIAL='letterpress-alt'
PX,PY=1120.,336.
HALF,HALF_Y=PX*.5,PY*.5
def pick(f):return ease(f,35.,54.,(.562,.022,.28,1.))
def front_x(f):return lerp(-537.,535.,pick(f))
def blade(f,y):
    # The pickup straightens to an insertion bar as it leaves the sheet.
    x=front_x(f)
    t=smooth(f,35.,41.)*(1.-smooth(f,47.,53.))
    return x+t*(-.103*y+7.5*sin(y*.039+.1)+1.4*cos(y*.213)+.75*sin(y*.469+.7))
def blade_path(f):
    path=sk.Path().moveTo(blade(f,-206.),-206.)
    for y in range(-204,207,3):path.lineTo(blade(f,y),y)
    return path
def aperture(f,tip):
    # Build the two moving faces in material space. First the irregular
    # pressure of individual tufts and then one clean pull across the name.
    lead=tip+44.+194.*smooth(f,7.,16.)
    path=sk.Path()
    top,bottom=-201.,201.
    if f<17.:
        path.moveTo(-581.,bottom)
        path.lineTo(-581.,top)
        for y in range(-201,203,2):
            s=y-26.
            turn=31.*exp(-(s/81.)**2)-11.*cos(s*.023)
            hairs=9.*sin(s*.128)-5.8*cos(s*.331)+3.*sin(s*.95)+3.6*sin(s*.76)
            path.lineTo(lead+turn-.15*y+hairs,y)
    else:
        path=blade_path(f)
        path.lineTo(580.,bottom).lineTo(580.,top)
    return path.close(),lead
def press_mesh(c,f,lead):
    # The contour around a letter stays in register. The edges of the film
    # and the loose hairs continue for a few frames after the wet contact.
    main,shader=medium(MATERIAL)
    glint,lit=medium(MATERIAL+'-shine')
    wet=(1.-smooth(f,9.,31.))*.61+.076
    loading=1.-smooth(f,12.,19.)
    opening=smooth(f,34.,42.)*(1.-smooth(f,48.,55.))
    leave=front_x(f)
    n,m=34,12
    points=[]
    uv=[]
    for u in coords(n):
        X0=(u-.5)*PX
        pressure=exp(-((X0-lead+32.)/103.)**2)*loading
        jaw=exp(-((X0-leave-1.)/67.)**2)*opening
        # Only the edges of the wet film can move very far. The resist
        # is fixed on the paper in the central band of the print.
        t=max(0.,f-1.6-10.*u)
        twist=sin(.343*t)*exp(-t*.146)
        flex=(.132*pressure+.127*jaw+.058*twist)
        for v in coords(m):
            y=(v-.5)*PY
            edge=smooth(abs(y),45.,126.)
            clear=.088+.912*edge
            dyn=flex*(y-.06*PY)*clear
            splay=(1.74*sin(v*13.8+u*4.77)+.89*cos(v*21.+u*2.7))
            x=X0+(pressure*8.+jaw*(14.+.072*y))*clear
            x+=splay*.074*dyn
            y+=dyn+(1.6*pressure-2.6*jaw)*splay*clear
            points.append((x,y))
            uv.append((u*main.width(),v*main.height()))
    mesh(c,points,uv,n,m,shader)
    if wet>.002:mesh(c,points,uv,n,m,lit,wet)
@memo(None)
def haircuts():
    # A few long tips extend from the pressed edge with the velocity of the
    # brush. Their bases follow its dry bands, with no free-floating marks.
    rng=random.Random(451)
    hairs=[]
    for j in range(63):
        y=rng.uniform(-92.,78.)
        d=rng.uniform(12.,44.)*(.52+.58*rng.random())
        v=rng.uniform(-3.,2.)
        col=rng.choice((0x304774,0x263E68,0x365583,0x20345B)) if y<67 else 0xC84A11
        hairs.append((y,d,v,rng.uniform(.31,1.4),col,rng.uniform(.35,.8)))
    return tuple(hairs)
def fray(c,f,lead):
    k=1.-smooth(f,7.8,10.65)
    if k<=.01:return
    for y,d,v,width,col,a in haircuts():
        y0=y+sin(f*.24+y*.21)*.89
        x=lead-.15*y+11.
        q=sk.Path().moveTo(x-42.,y0)
        q.quadTo(x+d*.48,y0+v*.63,x+d*k,y0+v)
        c.drawPath(q,stroke(col,width,a*k))
def whisk(c,f):
    if not 35.<f<56.:return
    rise=smooth(f,35.,42.)*(1.-smooth(f,46.,51.5))
    load=sin(pi*pick(f))
    path=sk.Path()
    span=101.+9.*load
    path.moveTo(blade(f,-span),-span)
    for y in range(-99,101,3):path.lineTo(blade(f,y),y)
    path.lineTo(blade(f,span),span)
    # The thin warm lower boundary is taken up into the same wet edge.
    c.drawPath(path,stroke(0x233E67,4.35,rise))
    if load>.002:
        rim=sk.Path().moveTo(blade(f,19.)+.81,19.)
        for y in range(20,103,2):rim.lineTo(blade(f,y)+1.63,y)
        c.drawPath(rim,stroke(0xC54711,1.25,load*rise*.9))
def lay(c,f,p,title,head,size,x,y,k):
    c.save()
    c.translate(x,y)
    c.scale(k,k)
    origin=(-head.cx*size,-head.cy*size)
    tip=(p.x-x)/k
    edge,lead=aperture(f,tip)
    reveal=title.words[0].ink[2]*size+origin[0]+8.
    end=lerp(reveal,354.,progress(f,.1,9.87))
    if f<10.:end=min(end,tip-14.)
    if f>=34.:title.stamp(c,origin,size,DARK,part=head)
    if f<54.:
        press=f<16. or f>=35.
        if press:c.saveLayer(sk.Rect.MakeLTRB(-581.,-199.,581.,199.),None)
        press_mesh(c,f,lead)
        c.save()
        clip(c,-590.,-191.,end+590.,395.)
        title.stamp(c,origin,size,PAPER,part=head)
        c.restore()
        if press:
            edge.setFillType(sk.PathFillType.kInverseWinding)
            c.drawPath(edge,sk.Paint(BlendMode=sk.BlendMode.kClear,AntiAlias=True))
            c.restore()
    fray(c,f,lead)
    whisk(c,f)
    c.restore()
def imbibe(c,title,part,org,size,dx,dy,f,a,b):
    # Indigo comes through the actual second half of the same headline.
    # An ochre line runs behind the leading wet front. The finished line
    # returns to the fixed charcoal as the colored load runs out.
    q=ease(f,a,b,(.47,.02,.19,1.))
    if q<.001:return
    alpha=smooth(q,.015,.59)
    u=org[0]+dx
    v=org[1]+dy
    title.stamp(c,(u,v),size,DARK,alpha,part)
    flow=smooth(f,a+1.6,b-4.)*(1.-smooth(f,b-2.,b+5.))
    if flow<.005:return
    left=u+part.ink[0]*size
    right=u+part.ink[2]*size
    top=v+part.ink[1]*size
    bottom=v+part.ink[3]*size
    l=left-64.
    w=right-left+128.
    y=lerp(top-24.,bottom+22.,ease(f,a+1.6,b+4.,(.45,.018,.29,1.)))
    c.save()
    c.translate(u,v)
    c.scale(size,size)
    c.clipPath(part.path,doAntiAlias=True)
    c.scale(1./size,1./size)
    c.translate(-u,-v)
    clip(c,l,y-5.,w,216.)
    ink=medium('lapis')[0]
    paste(c,ink,l,top-29.,w,bottom-top+75.,.91*flow*alpha)
    trail=pcurve((l,y+2.,7.),(l+.31*w,y+6.,11.),(l+.63*w,y-6.,13.),(l+w,y-2.,7.))
    swipe(c,'oxide',trail,opacity=.89*flow*alpha,steps=17,bands=3)
    c.restore()
