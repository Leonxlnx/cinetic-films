"""The two surfaces of the playing control return as the actual r and i in .riv."""
from motion import *

def active(f):
    return 2363.2<f<2488.8

def window(f):
    return smooth(f,2363,2370)*(1-smooth(f,2476,2489))

def notes(f):
    lo,hi=feed(f)
    # A gentle noise floor on the treble avoids movement between separate attacks.
    return lo,smooth(hi,.205,.95)

@memo(1)
def source(line):
    p=dict(line.pieces())
    top=bounds(p[15])[1]
    bot=line.base
    return line,p,top,bot

def basis(line,original):
    xx,yy,z=original
    l,_,r,_=bounds(line.part('.riv'))
    return xx,yy,z,xx+l*(z-1),xx+r*(z-1)

# Span the true letter stems with the twelve cubic sections of the play control.
# All caps sit at Inter's x-height. Its baseline and the i's tittle stay registered.
def stem(side,amp,lo,hi,h):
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
    # Limit the combined response when kick and snare overlap.
    bass=(.40 if side<0 else .44)*lo
    pinch=.665*hi*(1-.26*lo)
    w=(25+5*lo+3*hi) if side<0 else (27+6*lo+5*hi)
    a=RB+(RL-RB)*bass+(RT-RB)*pinch
    a[:,0]=side*(a[:,0]-74)*(w/276)
    a[:,1]=(a[:,1]-a[0,1])*h/(a[24,1]-a[0,1])
    return mix(rect,a,amp)

def leftarm(a,amp,lo,hi):
    # The upper counter starts at the same quadratic shoulder as Inter's r.
    # The outer edge and lower lip are the left pause surface, continuously joined.
    p=sidepath(a[:28])
    stretch=1+(.15+.23*lo+.06*hi)*amp
    thickness=1+(.12+.18*lo)*amp
    hook=amp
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

def double(line,f):
    """Two uprights become a playing control, retaining the actual r shoulder."""
    line,p,top,bot=source(line)
    u=window(f)
    lo,hi=notes(f)
    left=stem(-1,u,lo,hi,bot-top)
    right=stem(1,u,lo,hi,bot-top)
    first=leftarm(left,u,lo,hi)
    second=rawpath(right)
    shoulder=bounds(first)[2]
    base_left=-bounds(first)[0]
    base_right=bounds(second)[2]
    pairgap=shoulder+10.96+(2+3*hi)*u
    d,r,i,v=[p[j] for j in (12,13,14,15)]
    delta=base_left+base_right+pairgap-(1268.56-1188.5)
    front=(-.2-3.8*lo)*u
    back=(-.2-3.2*lo)*u
    delta+=front+back
    dx=delta*.5
    i0=1188.5+base_left+front-dx
    i1=i0+pairgap
    dot=intersect(i,rect(1200,400,120,85))
    dot=mapxy(dot,i1+mix(9.66,.47*base_right,u)-1258.9,0)
    return dict(front=mapxy(d,-dx,0),left=mapxy(first,i0,top),
           right=mapxy(second,i1,top),mark=dot,tail=mapxy(v,dx,0)),dx,[
           left+np.array((i0,top)), right+np.array((i1,top))]

def crease(c,glyph,arcs,u,hi):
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

def draw(c,f,line,original,impression):
    """Preserve the approved baseline and the registered entrance into the title."""
    xx,yy,z,x0,x1=basis(line,original)
    u=window(f)
    lo,hi=notes(f)
    parts,dx,surfaces=double(line,f)
    field(c,PAPER)
    shift=z*dx
    shift+=u*z*(3+11*notes(f-.60)[0]-4*hi)
    # One word passes its shift to the next. Baseline, punctuation and counters stay put.
    word=5+7*notes(f-1.6)[0]+3*notes(f-1.6)[1]
    word*=u*z
    for part,offset in [('ship',2*word),('in',word),('one',0)]:
        line.draw(c,INK,part=part,dx=x0-shift-offset)
    line.draw(c,INK,part='file.',dx=x1+shift+.56*word)
    with tx(c,xx,yy,z):
        path=union(*parts.values())
        impression(c,f,line,shape=path)
        # Reveal the original control pigment only on the two responsive strokes.
        for side,key,arcs in zip((-1,1),('left','right'),surfaces):
            sh=parts[key]
            l,t,r,b=bounds(sh)
            grad=linear((.5*l+.5*r,t),(.5*l+.5*r,b),
                ['#FFA72D','#FF6227','#F1094A','#971345'] if side<0 else
                ['#FF7630','#FE3C32','#CE0945','#861243'],[0,.34,.7,1])
            fill(c,sh,grad,u)
            crease(c,sh,arcs,u,hi)
            if side<0:
                span=31+10*lo
                arm=sk.GradientShader.MakeLinear([(r-span,t+9),(r,t+5)],
                    [ink('#FF7530',0),ink('#FE482E',.64),ink('#F1173E',.94),ink('#D3084A')],
                    [0,.38,.72,1])
                fill(c,sh,arm,u)
