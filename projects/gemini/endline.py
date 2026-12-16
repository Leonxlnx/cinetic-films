"""Title studies and closing typography. All lettering is set from local sans faces."""
from instrument import *
from interface import planar
from timing import LENGTH
CUT=0x121628
BLUE=0x1440FE
RED=0xFF4921
GREEN=0x04985D
MINT=0xCFFF94
INK=0x17181B
IVORY=0xFFF9E6
BG=0xF9FAFE
@cache
def lockup():
    src=(D/'source/lockup.svg').read_text('utf8')
    # The official inline lockup is drawn in the page text color. The
    # spark uses an alpha mask. Both hidden paths are opaque.
    src=src.replace('fill="black"', 'fill="white"').replace('fill="url(#paint0_linear_10859_4895)"','fill="white"')
    src=src.replace('currentColor','#1f1f1f')
    dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream(src.encode('utf8')))
    p,c=sheet(288.,65.,7.)
    dom.render(c)
    return p.makeImageSnapshot()
def seal(c,t):
    c.clear(color(W))
    width=852.+24.6*step(42.203,LENGTH,t)
    blit(c,lockup(),-.5*width,-width*32.5/288.,width)
def glyphshape(text,w,h,style,slant=.0):
    family,weight,tracking,width=style
    outline,em,advance=shape(text,family,weight,tracking,width)
    b=outline.computeTightBounds();sx=w/b.width();sy=h/b.height()
    m=sk.Matrix.MakeAll(sx,slant*sy,-b.centerX()*sx-slant*b.centerY()*sy,
                        .0,sy,-b.centerY()*sy,.0,.0,1.)
    out=sk.Path();outline.transform(m,out)
    return out
STUDY=((ANTON,700,.001,100),(WIDE,832,-.026,106),(WIDE,879,-.024,100),(UI,629,-.023,100))
def headline(c,t,mode=0):
    c.clear(color(BG))
    q=ee(39.222,40.272,t)
    y=mix(-8.,-175.,q)
    h=mix(392.,218.,q) if mode in (0,2) else mix(319.,224.,q)
    w=mix(1676.,1571.,q) if mode in (0,2) else mix(1654.,1568.,q)
    phrase='THREE ACTS.' if mode==0 else 'Three acts.'
    sub='ONE SHEET.' if mode==0 else 'One sheet.'
    args=STUDY[mode]
    first=glyphshape(phrase,w,h,args,-.03 if mode==0 else .0)
    second=glyphshape(sub,1571.,218. if mode in (0,2) else 224.,args)
    tick=math.sin((t-38.744)*3.66)
    c.save();c.translate(.0,y)
    if mode==1:
        for i,col in enumerate((BLUE,GREEN,RED)):
            a=(3-i)*(.876+.066*tick)
            c.save();c.translate(10.5*a,10.7*a)
            c.drawPath(first,paint(col));c.restore()
        c.drawPath(first,paint(CUT))
    elif mode==3:
        for i,col in enumerate((BLUE,GREEN,RED)):
            a=(3-i)*(1.+tick*.029)
            c.save();c.translate(a*9.24,a*13.39)
            c.drawPath(first,paint(col,1.,3.31));c.restore()
        c.drawPath(first,paint(CUT))
    else:
        c.save();c.clipPath(first,doAntiAlias=True)
        for i,col in enumerate((RED,GREEN,BLUE)):
            u=(i-1)*h/3.
            c.save();c.translate((i-1)*15.,u)
            height=h/3.;off=-height*.5
            c.clipRect(rect(-1002.,off,2004.,height+.56))
            rr(c,-1002.,off,2004.,height+1.,.0,col)
            if mode==2:
                if i==0:
                    for k in range(25):
                        a=TAU*k/25.+t*.17
                        b=a+.121
                        tri=sk.Path();tri.moveTo(163.,31.)
                        tri.lineTo(163.+1512.*math.cos(a),31.+1512.*math.sin(a))
                        tri.lineTo(163.+1512.*math.cos(b),31.+1512.*math.sin(b))
                        tri.close();c.drawPath(tri,paint(0xFF8C11))
                elif i==1:
                    for k in range(36):
                        points=[(x,-160.+k*9.+33.*math.cos(t*2.7+.011*x+.088*k)) for x in range(-970,976,21)]
                        path(c,points,1.74,0x8AFF9A)
                else:
                    for k in range(5):
                        c.save();c.translate((-k-1)*12.,-(k+1)*11.-u)
                        c.drawPath(first,paint(0x58DEFF,1.,1.97));c.restore()
            c.restore()
        c.restore()
    c.restore()
    if q>.001:
        c.save();c.translate(.0,151.+(1.-q)*199.);c.scale(1.,q);c.drawPath(second,paint(INK));c.restore()
if __name__=='__main__':
    dest=Image.new('RGB',(912,4*258),0)
    for k in range(4):
        for j,t in enumerate((38.997,40.934)):
            p,c=sheet(1920.,1080.,.2375)
            c.translate(960.,540.);headline(c,t,k)
            dest.paste(Image.fromarray(pixels(p)),(456*j,k*258))
    dest.save(D/'cache/lines2.png')
