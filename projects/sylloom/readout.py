"""An audible cue gives up three of its actual letters to the next thought."""
from take import *
import pressure

@lru_cache(maxsize=2)
def thought():return phrase('You can still read the beat',128,477,-.035)
@lru_cache(maxsize=2)
def coda():return phrase('with the sound off.',149,477,-.035)

def destination(index):
    r=thought()
    k=r.L.text.index('read')
    p=tx(r.L.slice(k+index,k+index+1),*r.origin())
    z=p.computeTightBounds()
    return p,z

@lru_cache(maxsize=1)
def start():return swell(1941)

def orbit(t):
    # l o u d e r -> r e a d. A high arc, the guide and a low arc.
    # The d passes underneath the e and the r passes above both. The
    # midpoint is a real clearance, not a dip to a transparent letter.
    out=[]
    for j,k,h,t0,t1 in ((5,0,-250,1942,1982),(4,1,-7,1947,1982),(3,3,226,1945,1982)):
        first=start()[j]
        end,z=destination(k)
        rx=z.width()/first.path.computeTightBounds().width()
        q=u(t,t0,t1)
        progress=biased(t,t0,t1,.38)
        x=lerp(first.x,z.centerX(),q)
        if k==0:x+=49*beat(t,1951,9,10)-26*beat(t,1975,9,7)
        if k==3:x-=51*beat(t,1957,9,11)-19*beat(t,1977,8,5)
        y=lerp(first.y,z.centerY(),q)+h*sin(pi*q)**.84
        s=lerp(first.size,rx,progress)
        out.append(Placed(first.path,x,y,s))
    return out

def cast(c,t):
    ph=thought()
    if t<1988:
        # Separate the three letters that can make the new thought.
        for j,k in enumerate([1940,1944,1948]):
            m=start()[j]
            q=biased(t,k,k+16,.55)
            if q>=1:continue
            # These leaves turn over below their own baseline. Even their
            # last exposure shows complete contours, never clipped slivers.
            z=m.whole()
            b=z.computeTightBounds()
            x=b.centerX()
            pivot(c,z,x,b.bottom(),-76*q,85*q,1-.21*q,cos(.5*pi*q),
                  alpha=1-q**2,col=blend(INK,LILAC_INK,q))
        for i,k in enumerate(orbit(t)):
            # r and e are still an audible pair when their paths part.
            # The d is already dry. All three settle to the same ink.
            col=blend(INK,LILAC_INK,last_stress(t) if i<2 else 0.)
            k.draw(c,col)
        a,_=destination(2)
        breath(c,a,t,1985,INK,LILAC_INK,1)
    else:
        p=tx(ph.am[3].path,*ph.origin())
        if t<2020:strips(c,p,t,2008,INK,LILAC_INK,11)
        else:paint(c,p,INK)
    with local(c,*ph.origin()):
        for i,element in enumerate(ph.am):
            if i==3:continue
            frame=(1967,1972,1977,1985,1989,1993)[i]
            if i==5 and t>2002:
                kick(c,element.path,t,f(70),INK,LILAC_INK,1,True)
            else:
                breath(c,element.path,t,frame,INK,LILAC_INK,[1,0,4,0,4,1][i])

def dissolve_surface(c,t,p):
    # The mix loses bass, mids and air to a moving high pass. Track those
    # losses in the curvature of this one sheet as it unrolls to paper.
    if t<f(72):wash(c,LILAC);return
    lo,body,bright,high=p
    move=1-(.31*lo+.25*body+.25*bright+.19*high)
    base=lerp(1400,-295,move)
    knee=315*(body-lo)+115*(high-bright)
    follow=186*(bright-body)
    x=960+240*body
    y=base
    q=curve((-25,base+follow),(.32*x,base+follow,.53*x,y-knee,x,y-knee),
            (x+.26*(1920-x),y-knee,x+.58*(1920-x),base+follow*.3,1945,base+follow*.3),
            (1945,1130),(-25,1130),None)
    wash(c,LILAC)
    paint(c,q,PAPER)

def envelope(c,t,z,p):
    lo,body,bright,high=p
    # Let that same motion run down the *inside* of the actual letters.
    l,y,r,b=box(z)
    y0=lerp(y-18,b+19,1-.34*body-.42*bright-.24*high)
    paint(c,z,INK)
    if high>.005:
        w=r-l
        z1=curve((l-6,y0),(l+w*.23,y0+55*lo,l+w*.46,y0-44*body,l+w*.62,y0),
                 (l+w*.75,y0+34*bright,l+w*.87,y0-29*high,r+6,y0),
                 (r+6,b+4),(l-6,b+4),None)
        with mask(c,z):paint(c,z1,LILAC_INK,u(high,0,.4))

def bridge_word(c,t,p):
    src=thought()
    dst=coda()
    a=src.am[4]
    b=dst.am[1]
    q=u(t,2068,2094)
    sx,sy=src.origin()
    tx_,ty=dst.origin()
    x=lerp(sx+a.cx,tx_+b.cx,q)
    y=lerp(sy+a.cy,ty+b.cy,q)
    s=lerp(1,149/128,q)
    current=a.w*s*.5
    gap=30
    if t<2076:
        # Keep every word intact as its ink folds back from the central
        # hinge. Partial words on either side would change the sentence.
        for i,k in ((0,2061),(1,2062),(2,2063),(3,2064),(5,2063)):
            piece=src.am[i]
            turn=u(t,k,k+11)
            if turn>.997:continue
            v=pi*.5*turn
            offset=(1 if i==5 else -1)*95*turn
            with local(c,sx+piece.cx+offset,sy+piece.cy-20*turn,1-.12*turn,cos(v)):
                paint(c,place(piece.path),blend(INK,LILAC_INK,turn),1-turn**3)
    with local(c,x,y,s):paint(c,place(a.path),INK)
    if t>2075:
        with local(c,tx_,ty):breath(c,dst.am[0].path,t,2092,INK,LILAC_INK,1)
    if t>2084:
        with crop(c,x+current+gap,200,1970,890,True):
            p0=tx(dst.am[2].path,tx_,ty)
            rising=1-u(t,2085,2101)
            if t<2101:
                b=p0.computeTightBounds()
                with crop(c,180,200,1770,620,True):
                    mod(c,p0,0,73*rising,1,.84+.16*(1-rising),col=LILAC_INK,alpha=1-rising)
            else:envelope(c,t,p0,p)
        # Keep the stop with its word at every point.
        off=tx(dst.am[3].path,tx_,ty)
        breath(c,off,t,2110,INK,MULBERRY,1)

def hush(c,t):
    if t<2056:
        wash(c,LILAC)
        cast(c,t)
    else:
        z=pressure.loss(t)
        dissolve_surface(c,t,z)
        bridge_word(c,t,z)

if __name__=='__main__':still(lambda c:hush(c,int(sys.argv[1])),f'hush-{sys.argv[1]}.png')
