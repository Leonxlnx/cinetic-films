"""Anchor each incoming term to its own opening."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from crossing import *
import crossing,recall

def sign(c,t,ink,x,k):
    if k<=.004:return
    xf(c,472.,539.,k,x)
    rr(c,-66.,-15.,132.,30.,0,ink)
    rr(c,-15.,-66.,30.,132.,0,ink)
    c.restore()
def moving(c,t,ink,mode):
    if mode>=4:
        return registration(c,t,ink,mode)
    a=ease(t,.872,1.399,2.38)
    b=ease(t,1.009,1.526,2.28)
    h=292.
    x,y,u,theta=point(t)
    left=x-3.5*u
    r=arrival(t,.193,.496)
    for j in range(2):
        duration=((-.153,.171),(.07,.478))[j]
        walk=ease(t,*duration,1.593)
        s=arrival(t,*duration,2.757)
        home=226. if not j else 753.
        row=y+(-2. if not j else 1.5)*u
        to=539.+(835.*b if j else -863.*a)
        if mode==1:
            # One origin per label, on the line through its square's centre.
            k=mix(h*(.69 if not j else .78),h,walk)
            power(c,j+3,mix(left+188.,home,walk),mix(row,to,s*s),k,ink)
        elif mode==2:
            # Edge rolls and settles at the same time as the corresponding
            # pitch in the score.
            curve=ease(t,*duration,1.371)
            angle=86.*(1.-curve)
            sx=mix(left+48.,home,curve)
            sy=mix(row,to,s)
            rx=radians(angle)
            xf(c,sx,sy)
            c.concat(sk.Matrix.MakeAll(cos(rx),0,0,0,1,0,sin(rx)/737.,0,1))
            power(c,j+3,0.,0.,h,ink)
            c.restore()
        elif mode==3:
            # Front of the written term and its exponent share a fold.
            h*=1.
            exp=h*.381
            if j:
                p=four()
            else:
                p=textshape('3','Heavy',-.015)
            x0,y0,w0,h0=boxshape(p)
            w=h*w0/h0
            tx=home-.5*(w+.045*h+.62*exp)
            low=164.-78.*j
            sy=to+((996.-low) if not j else -(996.-low))*(1.-s)
            text(c,p,tx,sy,h,ink,ax=0.,ay=.5)
            split=arrival(t,duration[0]+.043,duration[1],3.294)
            tx=tx+w+.045*h+.62*exp
            x=mix(left+95.,tx,split)
            y=mix(row,to-h*.52,split)
            text(c,'2',x,y,exp,ink,'Strong',-.015,1.,.0)
    sign(c,t,ink,a*90.,r*(1.-a))
def term(c,k,left,y,h,angle,ton):
    phi=radians(angle)
    xf(c,left,y)
    c.concat(sk.Matrix.MakeAll(cos(phi),0,0,0,1,0,sin(phi)/968.,0,1))
    power(c,k,0.,0.,h,ton)
    c.restore()
def registration(c,t,ink,mode,inverse=False):
    a=ease(t,.872,1.399,2.38)
    b=ease(t,1.009,1.526,2.28)
    x,y,u,theta=point(t)
    left=x-3.5*u
    r=arrival(t,.194,.489)
    m=ease(t,-.153,.184,1.66)
    n=ease(t,-.104,.126,1.58)
    r3=mix(left+149.,226.,m)
    if not inverse:
        term(c,3,r3,mix(y-2.*u,539.-863.*a,n),mix(213.,292.,m),
             (1.-m)*(62. if mode!=4 else .0),ink)
        sign(c,t,ink,a*90.,r*(1.-a))
    elif t>.391:return
    p=ease(t,.046,.379,1.428)
    q=ease(t,.221,.473,1.83)
    r4=mix(left+3.*u+147.,753.,p)
    y4=mix(y+1.5*u,539.+835.*b,q)
    h=mix(213.,292.,q)
    angle=(1.-p)*(67 if mode!=4 else 0.)
    if inverse:
        rectclip(c,left,y-.5*u,3.*u,4.*u)
        if mode==6:
            cover=sk.Path()
            c.clipRect(rect(left,y-.5*u,3.*u,4.*u))
            tx=mix(3.*u,0.,p)
            c.clipPath(polygon([(left-3.*u,y), (left+tx+165.,y-220.),(left+tx+165.,y+5.*u),(left-3.*u,y+5.*u)]),doAntiAlias=True)
    term(c,4,r4,y4,h,angle,ink)
    if inverse:c.restore()
def render(c,value):
    mode,q=value
    f=crossing.equation
    if mode:crossing.equation=lambda dest,t,i:moving(dest,t,i,mode)
    if q<.088:recall.return_to(c,24.+q,2)
    else:crossing.turn(c,q)
    crossing.equation=f
    if mode>=4:registration(c,q,WHITE,mode,True)
if __name__=='__main__':
    rows=[]
    for mode in (0,1,4,5):
        row=[]
        for t in [-.032,.128,.173,.206,.245,.288,.365,.475]:
            guard.budget(PROJECT)
            s,c=sheet(512)
            render(c,(mode,t))
            image=cv.resize(pixels(s),(252,142),interpolation=cv.INTER_AREA)
            row.append(cv.copyMakeBorder(image,1,1,1,1,cv.BORDER_CONSTANT,value=(53,53,52)))
        rows.append(np.hstack(row))
    encode(S/'formula-b.png',np.vstack(rows))
