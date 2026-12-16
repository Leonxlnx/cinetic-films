"""Private ending test.  Draw the new letter connections where the file listens."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
# The selected ending is now part of the production project. Load the preserved
# A modules first so the comparison remains reproducible on its original base.
BASE=EX.parent/'earlier'
sys.path[:0]=[str(BASE),str(BASE.parents[1])]
import desk
desk.ROOT=BASE.parents[2]
sys.path.insert(0,str(BASE))
from motion import *
import finale,film

def window(f,cut='tight'):
    if cut=='tight':
        return smooth(f,2363,2370)*(1-smooth(f,2476,2489))
    return smooth(f,2346,2355)*(1-smooth(f,2474,2489))

def notes(f):
    lo,hi=feed(f)
    # A gentle noise floor on the treble avoids movement between separate attacks.
    return lo,smooth(hi,.205,.95)

@memo(1)
def source():
    _,_,line,mark=finale.texts()
    p=dict(line.pieces())
    top=bounds(p[15])[1]
    bot=line.base
    return line,p,top,bot
def basis(f):
    line,p,yt,yb=source()
    if f<2362:
        k=smooth(f,2295,2350);t=out(f,2330,2361,2.4)
        l,_,_,bottom=bounds(p[13])
        z=exp((1-k)*math.log(132))
        xx=mix(CX,l+9.3,k)-(l+9.3)*z
        yy=mix(CY,bottom-38,k)-(bottom-38)*z
        l,t0,r,b=bounds(line.part('.riv'))
        x0=xx+l*(z-1)-97*(1-t)
        x1=xx+r*(z-1)+72*(1-t)
        return xx,yy,z,x0,x1,s(f,2339,2353)
    xx,yy,z=finale.lockup(f,line,finale.texts()[3])[0]
    l,_,r,_=bounds(line.part('.riv'))
    return xx,yy,z,xx+l*(z-1),xx+r*(z-1),1.

# Span the true letter stems with the twelve cubic sections of the play control.
# All caps sit at Inter's x-height. Its baseline and the i's tittle stay registered.
def stem(f,side,amp,lo,hi,cut):
    line,p,yt,yb=source()
    h=yb-yt
    # Match the upright rectangular Inter stem exactly before opening the corners.
    w0=19.321 if side>0 else 19.330
    rect=np.array([
       [0,0],[.3333,0],[.6667,0],[1,0],
       [1,0],[1,0],[1,0],[1,.0833],[1,.1667],[1,.25],
       [1,.3333],[1,.4167],[1,.5],[1,.5833],[1,.6667],[1,.75],
       [1,.8333],[1,.9167],[1,1],[1,1],[1,1],[1,1],
       [.6667,1],[.3333,1],[0,1],[0,1],[0,1],[0,1],
       [0,.8333],[0,.6667],[0,.5],[0,.3333],[0,.1667],[0,0],
       [0,0],[0,0],[0,0]],'f8')*np.array([side*w0,h])
    # Cap the sum only when a kick and a snare attack simultaneously.
    bass=.57*lo
    pinch=.76*hi*(1-.36*lo)
    w=29+10*lo+6*hi
    if cut=='tight':
        bass=(.40 if side<0 else .44)*lo
        pinch=.665*hi*(1-.26*lo)
        w=(25+5*lo+3*hi) if side<0 else (27+6*lo+5*hi)
    a=RB+(RL-RB)*bass+(RT-RB)*pinch
    a[:,0]=side*(a[:,0]-74)*(w/276)
    a[:,1]=(a[:,1]-a[0,1])*h/(a[24,1]-a[0,1])
    return mix(rect,a,amp)

def leftarm(a,amp,lo,hi,cut):
    # The upper counter starts at the same quadratic shoulder as Inter's r.
    # The outer edge and lower lip are the left pause surface, continuously joined.
    p=sidepath(a[:28])
    stretch=1+(.15+.23*lo+.06*hi)*amp
    thickness=1+(.12+.18*lo)*amp
    hook=amp if cut=='tight' else 0
    stretch+=.085*hook
    thickness+=.05*hook
    def point(x,y):
        corner=5.4*hook*s(y,494,508)*(1-s(y,508,528))
        return (x-1207.83)*stretch - 3.2*hook*(1-s(x,1207.36,1220))*(1-s(y,509,532)),y-491.81+corner
    def under(x,y):
        s1=1-s(y,509,532)
        return (x-1207.83)*stretch,(y-491.81)*(1+(thickness-1)*s1)
    x,y=point(1207.83,531.85)
    shift=min(7,-a[30,0]*.55)
    p.cubicTo(*a[28],x-shift,y+9,x,y)
    for m,n,u,v in [(1207.83,523.74,1210.55,518.51),(1213.27,513.28,1217.88,510.75),
                    (1222.48,508.21,1227.95,508.21),(1231.41,508.21,1234.30,508.56),
                    (1237.18,508.92,1238.28,509.15)]:
        p.quadTo(*under(m,n),*under(u,v))
    p.lineTo(*point(1238.28,491.03))
    for m,n,u,v in [(1237.14,490.87,1235.26,490.72),(1233.38,490.56,1231.14,490.56),
                    (1221.76,490.56,1215.91,495.11),(1210.07,499.66,1207.36,507.69)]:
        p.quadTo(*point(m,n),*point(u,v))
    p.lineTo(*point(1207.02,507.69))
    p.lineTo(*point(1207.02,491.81))
    p.close()
    return p

def double(f,cut='tight'):
    """Two uprights become a playing control, retaining the actual r shoulder."""
    line,p,top,bot=source()
    u=window(f,cut)
    lo,hi=notes(f)
    left=stem(f,-1,u,lo,hi,cut)
    right=stem(f,1,u,lo,hi,cut)
    first=leftarm(left,u,lo,hi,cut)
    second=rawpath(right)
    shoulder=bounds(first)[2]
    base_left=-bounds(first)[0]
    base_right=bounds(second)[2]
    pairgap=shoulder+10.96+(2+3*hi)*u
    d,r,i,v=[p[j] for j in (12,13,14,15)]
    delta=base_left+base_right+pairgap-(1268.56-1188.5)
    if cut=='tight':
        front=(-.2-3.8*lo)*u
        back=(-.2-3.2*lo)*u
    else:
        front=(1+1*lo)*u
        back=(1+2*lo)*u
    delta+=front+back
    dx=delta*.5
    i0=1188.5+base_left+front-dx
    i1=i0+pairgap
    dot=intersect(i,rect(1200,400,120,85))
    dot=mapxy(dot,i1+mix(9.66,.47*base_right,u)-1258.9,0)
    return dict(front=mapxy(d,-dx,0),left=mapxy(first,i0,top),
           right=mapxy(second,i1,top),mark=dot,tail=mapxy(v,dx,0)),dx,[
           left+np.array((i0,top)), right+np.array((i1,top))]

def angle(f):
    """The two sides of the v take the low end and pinch on the treble."""
    line,p,top,bot=source()
    u=window(f,'angle');lo,hi=notes(f)
    d,r,i,v=[p[j] for j in (12,13,14,15)]
    l,t,right,b=bounds(v)
    x=(l+right)/2
    h=b-t
    w=(right-l)*.5
    # Converge to one basin with a clean central cut and a common baseline.
    tall=77.28
    halfbase=w+(12+21*lo+3*hi)*u
    foot=10.2+(5+7*lo+3*hi)*u
    inside=w-20.54+(4+5*lo+1*hi)*u
    vessel=tall-(2+7*lo+1*hi)*u
    outer=(11*lo-10*hi)*u
    inner=(-3*lo+5.5*hi)*u
    def half(side,ramp=1):
        sh=sk.Path()
        sh.moveTo(0,h)
        bot=foot*ramp
        top=mix(inside,halfbase,ramp)
        sh.lineTo(side*bot,h)
        sh.quadTo(side*(.5*top+.5*bot+2*mix(inner,outer,ramp)),h*.5,side*top,0)
        sh.lineTo(side*inside,0)
        sh.quadTo(side*(.5*inside+2*inner),vessel*.5,0,vessel)
        sh.close()
        return sh
    a=half(-1);b=half(1)
    pth=sk.Op(a,b,sk.PathOp.kUnion_PathOp)
    gap=(3+4*lo+2*hi)*u
    dx=(halfbase-w+gap*.5)
    mark=mapxy(pth,x+gap*.5,t)
    strips=[mapxy(half(side,strength),x+gap*.5,t) for strength in (.73,.46,.23) for side in (-1,1)]
    return dict(front=mapxy(d,-dx,0),left=mapxy(r,-dx,0),right=mapxy(i,-dx,0),tail=mark),dx,strips

def crease(c,glyph,arcs,u,hi,side):
    l,t,r,b=bounds(glyph)
    with masked(c,glyph):
        palette=[
            ['#FFAC2C','#FF6726','#F3204B','#8B1048'],
            ['#FFD368','#FF8A28','#F1343E','#BC0E4A'],
            ['#FFA72D','#FF6227','#F1094A','#971345']]
        for i,k in enumerate((.74,.47,.22)):
            cross=sect(arcs,k+.14*hi*(1-k))
            strip=slice_(np.r_[cross,arcs[25:]])
            rise=(0,.36+.11*i,.76,1)
            shade=linear((.5*l+.5*r,t-3),(.5*l+.5*r,b+2),palette[i],rise)
            fill(c,strip,shade,.88*u)

def draw(c,f,kind='tight'):
    if not window(f,kind) or kind=='approved' or (kind=='tight' and (f<=2363.2 or f>=2488.8)):
        finale.show(c,f)
        return
    line,p,top,bot=source()
    xx,yy,z,x0,x1,alpha=basis(f)
    u=window(f,kind)
    lo,hi=notes(f)
    parts,dx,surfaces=double(f,kind) if kind!='angle' else angle(f)
    field(c,PAPER)
    shift=z*dx
    if kind=='tight':
        shift+=u*z*(3+11*notes(f-.60)[0]-4*hi)
    # One word passes its shift to the next. Baseline, punctuation and counters stay put.
    word=5+7*notes(f-1.6)[0]+3*notes(f-1.6)[1]
    word*=u*z
    for part,offset in [('ship',2*word),('in',word),('one',0)]:
        line.draw(c,INK,part=part,dx=x0-shift-offset)
    line.draw(c,INK,alpha,part='file.',dx=x1+shift+.56*word)
    with tx(c,xx,yy,z):
        path=union(*parts.values())
        class Expanded:
            def part(self,key):return path
        finale.impression(c,f,Expanded())
        # Only the re-shaped strokes reveal the opening control's two surfaces.
        if kind!='angle':
            for side,key,arcs in zip((-1,1),('left','right'),surfaces):
                sh=parts[key]
                l,t,r,b=bounds(sh)
                grad=linear((.5*l+.5*r,t),(.5*l+.5*r,b),
                    ['#FFA72D','#FF6227','#F1094A','#971345'] if side<0 else
                    ['#FF7630','#FE3C32','#CE0945','#861243'],[0,.34,.7,1])
                fill(c,sh,grad,u)
                crease(c,sh,arcs,u,hi,side)
                if kind=='tight' and side<0:
                    span=31+10*lo
                    arm=sk.GradientShader.MakeLinear([(r-span,t+9),(r,t+5)],
                        [ink('#FF7530',0),ink('#FE482E',.64),ink('#F1173E',.94),ink('#D3084A')],
                        [0,.38,.72,1])
                    fill(c,sh,arm,u)
        else:
            sh=parts['tail'];l,t,r,b=bounds(sh)
            grad=linear((l+20,t-2),(r-40,b+10),['#FFA72D','#FF6227','#F1094A','#971345'],[0,.34,.7,1])
            fill(c,sh,grad,u)
            with masked(c,sh):
                palette=[
                    ['#FFAC2C','#FF6726','#F3204B','#8B1048'],
                    ['#FFD368','#FF8A28','#F1343E','#BC0E4A'],
                    ['#FFA72D','#FF6227','#F1094A','#971345']]
                for j,strip in enumerate(surfaces):
                    i=j//2
                    shade=linear((l,t-4),(l+12,b+3),palette[i],[0,.36+.11*i,.76,1])
                    fill(c,strip,shade,.88*u)
