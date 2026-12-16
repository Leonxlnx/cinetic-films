"""What happens to the *inside* of a held syllable.

Taking a cut through the live type gives a list of intervals. Each interval
is a standing stroke. Spreading the two halves of the glyph also stretches
this interval into a ribbon. The holes and the stroke widths come from the
font, including the counter of the a and g. A momentary twist exchanges the
depth order of neighboring strokes while both ends stay welded to the type.
"""
from stage import *
from dataclasses import dataclass

def roots(pts,cut):
    '''Horizontal intersections, half-open at the low end of each edge.'''
    p=[(v.x(),v.y()-cut)for v in pts]
    if len(p)==2:
        (x1,y1),(x2,y2)=p
        if (y1<=0<y2)or(y2<=0<y1):yield x1-y1*(x2-x1)/(y2-y1)
    if len(p)==3:
        (x1,y1),(x2,y2),(x3,y3)=p
        a,b,d=y1-2*y2+y3,2*(y2-y1),y1
        if abs(a)<1e-8:
            ts=[-d/b] if abs(b)>1e-8 else []
        elif b*b-4*a*d>0:
            s=sqrt(b*b-4*a*d)
            ts=[(-b-s)/(2*a),(-b+s)/(2*a)]
        else:ts=[]
        for t in ts:
            if 0<t<1 or (t==0 and b>0)or(t==1 and 2*a+b<0):
                yield (1-t)**2*x1+2*t*(1-t)*x2+t*t*x3

def cross_section(path,y):
    crossings=[]
    for verb,v in path:
        if verb in [sk.Path.kMove_Verb,sk.Path.kClose_Verb]: continue
        crossings.extend(roots(v,y))
    xs=sorted(crossings)
    if len(xs)%2:raise ValueError((y,xs))
    out=[(a,b) for a,b in zip(xs[::2],xs[1::2]) if b-a>.01]
    return out

@lru_cache(maxsize=60)
def part(word,size,wght,track,hcut=.20):
    run=shape(word,size,wght,track)
    descross=-hcut*size+.004
    half=cross_section(run.full,descross)
    return run,descross,half

def points(x,y):
    return [sk.Point(float(a),float(b)) for a,b in zip(x,y)]
def poly(x1,y1,x2,y2):
    out=sk.Path()
    out.addPoly(points(x1,y1)+points(x2[::-1],y2[::-1]),True)
    return out

def strip(c,rail0,rail1,p,u,coats,stops=None):
    a0,b0=rail0
    a1,b1=rail1
    x=a0+p*(a1-a0)
    y=b0+p*(b1-b0)
    x1=a0+u*(a1-a0)
    y1=b0+u*(b1-b0)
    face=poly(x,y,x1,y1)
    if isinstance(coats,(str,int)):
        paint(c,face,coats)
    else:
        z0=(float((x[0]+x1[0])*.5),float((y[0]+y1[0])*.5))
        z1=(float((x[-1]+x1[-1])*.5),float((y[-1]+y1[-1])*.5))
        c.drawPath(face,grad(c,z0,z1,coats,stops))

def ink_strand(c,x,y,width,key,depth,dark_a,tone,twist,flare=0,stitch=True):
    '''Depth shading follows the face. Keep the silhouette crisp while
    rotating only the internal weave, so the top and bottom match exactly.'''
    t=np.linspace(0,1,len(y))
    w=width/2
    ax,ay=x-w,y
    bx,by=x+w,y
    dark=blend(tone,dark_a,.38)
    light=blend(tone,SNOW,.51)
    sheen=.045*sin(twist*pi*1.6)+.02*flare
    spots=[0,.05,.22+sheen,.53-sheen,.76+sheen,.93,1]
    aa=blend(tone,dark_a,depth)
    bb=blend(tone,light,.57)
    key2=blend(tone,dark_a,.31)
    colors=[dark_a,tone,aa,bb,key2,tone,dark_a]
    if key%2==1:colors=[dark_a,tone,bb,aa,bb,tone,dark_a]
    r0=(ax,ay);r1=(bx,by)
    strip(c,r0,r1,0,1,colors,spots)
    # The loom's two light ribs come back to the edge of the source glyph.
    if min(width)>10 and stitch:
        p0=.13+.067*np.sin(2*pi*(t+twist))*np.sin(pi*t)
        p1=.81-.087*np.sin(2*pi*(t-twist))*np.sin(pi*t)
        strip(c,r0,r1,p0,p0+.068,[dark_a,tone,light,tone,dark,light,dark_a],spots)
        strip(c,r0,r1,p1,p1+.085,[dark_a,tone,key2,light,tone,aa,dark_a],spots)

def draw_gates(c,path,y,gap,xshift,tint):
    # The two original half-glyphs retain the kerning and counters
    # of the uncut text. Only the space *between* them is new.
    above=-gap/2
    below=gap/2
    with local(c,-xshift/2,above):
        with crop(c,-2800,-1800,3000,y+.42):
            paint(c,path,tint)
    with local(c,xshift/2,below):
        with crop(c,-2800,y-.42,3000,1800):
            paint(c,path,tint)

def wave1(p):
    # zero slope and curvature at both ends, largest twist in the center
    return (np.sin(pi*p))**2

def standing(intervals,y,gap,twist,wave,shear,spread,style=0):
    n=min(101,max(27,round(gap/5)))
    t=np.linspace(0,1,n)
    # The endpoint overshoot hides fractional device-pixel cracks at small sizes.
    y0=y-gap/2-.65
    y1=y+gap/2+.65
    sy=y0+(y1-y0)*t
    nt=t*t*(3-2*t)
    cross=wave1(t)
    count=len(intervals)
    xs=[(a+b)/2 for a,b in intervals]
    center=(xs[0]+xs[-1])/2
    pressure=clamp((gap-2)/88)
    front=[]
    for i,(l,r) in enumerate(intervals):
        v=i/(count-1) if count>1 else .5
        a=-1 if i%2 else 1
        base=xs[i]
        other=i+a
        d=xs[other]-base if 0<=other<count else -41
        bend=cross*(d*twist*(1+.11*sin(i+pi*wave))+(base-center)*(spread-1))
        # A long, common amplitude with smaller ripples at each crossing.
        ripple=cross*np.sin((1.42+(.18*i))*pi*t-.8*v+wave*2.7)*gap*.118
        roll=cross*np.sin(2*pi*t+v*2.1+wave*2*pi)*gap*.092
        x=base+shear*(nt-.5)+pressure*(bend+ripple+.5*roll)
        w=(r-l)*(1-.33*cross*np.sin(1.7*pi*t+wave+4*v)**2+.31*(spread-1)*cross)
        tone=[VIOLET,LILAC,YOLK,CLAY,BUTTER,MIST,PURPLE][(2*i+style)%7]
        # Alternate depth within each pair at opposite crossings.
        # The switch happens only where the strands have already parted.
        front.append((i,x,w,tone))
    return sy,front,pressure

def fabric(c,path,intervals,y,gap,tint,twist=0,wave=0,shear=0,spread=1,highlight=0,style=0):
    if gap<=1.05:
        paint(c,path,tint)
        return
    sy,front,pressure=standing(intervals,y,gap,twist,wave,shear,spread,style)
    def ribbon(i,x,w,tone):
        ink_strand(c,x,sy,w,i,.52*pressure,tint,blend(tint,tone,pressure),wave,highlight)
    def shadow(x,w,y,opacity):
        edge=poly(x-w*.5-5,y,x+w*.5+5,y)
        paint(c,edge,DEEP,opacity)
    # Keep one depth order throughout the lifetime of a contacting pair.
    # Alternate which side is nearer for each adjacent pair. Switching the
    # foreground stroke midway through the gap can produce a false flash.
    for j in range(0,len(front),2):
        if j+1==len(front):
            ribbon(*front[j]);break
        i,jx=(j,j+1) if j%4 else (j+1,j)
        _,x,w,tone=front[i]
        o,z,h,other=front[jx]
        ribbon(i,x,w,tone)
        if pressure>.02:
            with mask(c,poly(x-w*.5,sy,x+w*.5,sy)):
                shadow(z,h,sy,.29*pressure)
        ribbon(o,z,h,other)
    draw_gates(c,path,y,gap,shear,tint)

def spool(c,word,size,x,y,tint,gap,twist,phase,shear=0,spread=1,style=0):
    run,cut_y,sections=part(word,size,488,-.032)
    with local(c,*run.origin(x,y)):
        fabric(c,run.full,sections,cut_y,gap,tint,twist,phase,shear,spread,style=style)

def study(c):
    wash(c,INK)
    spool(c,'gain',222,1349,540,SNOW,468,.94,.18,0,1.42,0)
    say(c,'Play it a',620,540,222,SNOW,488,-.032)

if __name__=='__main__':still(study,'weave-study.png')
