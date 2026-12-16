"""One letter-accurate change between the two endings.

Nine ribbons connect nine intersections of the source to nine intersections of
its replacement. The upper and lower sections feed independently in the time
the bass phrase sustains. At maximum pull only the nine strokes are in view.
"""
from song import bar
from stage import *
from weave import cross_section,strip,poly,wave1

@dataclass(frozen=True)
class Nine:
    text:str
    path:sk.Path
    cut:float
    x:np.ndarray
    width:np.ndarray
    @property
    def left(self):return self.x[0]-self.width[0]*.5

@lru_cache(maxsize=10)
def ending(first,tail,size):
    actor=bar(first,tail,size)
    L=actor.line
    p=tx(L.slice(len(first)+4),-L.cx,-L.cy)
    y=-.206*size-L.cy+.002
    marks=cross_section(p,y)
    assert len(marks)==9,(first,tail,len(marks))
    x=np.array([.5*(a+b)for a,b in marks])
    w=np.array([b-a for a,b in marks])
    return Nine(tail,p,y,x,w)

def layout(t):
    # Local time in frames. The whole envelope lives between the held
    # last stress and the next kick. The width change leads the word.
    top=704*plateau(t,4,23,31,53)
    low=711*plateau(t,8,24,29,55)
    tx=u(t,20,30)
    bx=u(t,24,34)
    air=plateau(t,0,20,33,57)
    return top,low,tx,bx,air

def pulled(left,right,t):
    top,low,qt,qb,air=layout(t)
    span=top+low
    # Four short contacts in each direction and a soloist at either edge.
    # Partners switch at a place where all lanes return to their own x.
    n=2*min(91,max(24,ceil(span/15)))+1
    v=np.linspace(0,1,n)
    mid=n//2
    z=v*v*(3-2*v)
    th=unit(t,4,55)
    press=u(span,10,667)
    pulse=u(span,36,290)
    bottom=wave1(np.clip(v*2-1,0,1))
    upper=wave1(np.clip(v*2,0,1))
    first=lerp(left.x,right.x,qt)
    last=lerp(left.x,right.x,qb)
    wa=lerp(left.width,right.width,qt)
    wb=lerp(left.width,right.width,qb)
    y0=lerp(left.cut,right.cut,qt)-top-1.08
    y1=lerp(left.cut,right.cut,qb)+low+1.08
    yy=y0+(y1-y0)*v
    # Common motion cannot reverse the order of the strokes at a seam.
    curve=wave1(v)
    sway=(86*np.sin(2.2*pi*v-1.4*pi*th-.4)+27*np.sin(4*pi*v+pi*th))*curve
    skew=air*55*sin(pi*2*th)
    xs=[];width=[]
    for i in range(9):
        x0=first[i]
        x1=last[i]
        base=x0+(x1-x0)*z+skew*(z-.5)
        nx0=1 if i%2==0 else -1
        nx1=-nx0
        # A silhouette tilts as a unit at either end. Adjacent pairs
        # first bind, then trade partners in the second bow.
        a=first[i+nx0]-x0 if i<8 else 45
        b=last[i+nx1]-x1 if i>0 else -48
        close=(.83+.24*sin((th+i*.06)*pi))
        turn=(a*upper+b*bottom)*close
        flare=curve*(i-4)*24*air
        lift=np.sin(2*pi*(v+.047*i+th))*(upper+bottom)
        xx=base+press*(sway+flare+turn+24*lift)
        slope=np.gradient(xx,yy)
        # Each analytic guide enters and leaves vertically. Force that
        # exact endpoint derivative instead of widening it by the slope
        # of the first or last sampled chord.
        slope[0]=slope[-1]=0.
        w0=wa[i]+z*(wb[i]-wa[i])
        reflect=np.sin(pi*v*1.8-3.4*th+.57*i)
        perspective=1+press*curve*(.6-.42*reflect**2)
        ww=w0*perspective*np.minimum(1.33,np.sqrt(1+.31*slope**2))
        xs.append(xx)
        width.append(ww)
    return yy,xs,width,air,skew,mid,press,pulse

def silk(c,x,y,width,key,shade,tint,t,open_amount):
    """Use the strand's projected tangent for the value of its broad face.
    Its bright and dark ribs follow the same edge samples as the silhouette.
    """
    z=np.linspace(0,1,len(y))
    rotation=1.73*pi*z+key*.55-3.4*unit(t,4,55)
    slope=np.gradient(x,y)
    slope=slope/np.sqrt(1+slope**2)
    a=.53*np.sin(rotation)+.49*slope
    # Keep the nine ends welded exactly to their corresponding cuts.
    near=np.clip(np.minimum(z,1-z)*9,0,1)
    amount=(.60*np.cos(rotation)+.73*slope)*open_amount
    rail0=x-.5*width,y
    rail1=x+.5*width,y
    indices=np.linspace(0,len(z)-1,21,dtype=int)
    stops=[];dark=[];bright=[];tones=[]
    for i in indices:
        v=amount[i]
        col=blend(shade,INK,min(.52,-.41*v)) if v<0 else blend(shade,SNOW,min(.61,.43*v))
        dark.append(blend(tint,blend(col,INK,.17*open_amount),near[i]))
        bright.append(blend(tint,blend(col,SNOW,.52*open_amount),near[i]))
        tones.append(blend(tint,col,near[i]))
        stops.append(float(z[i]))
    strip(c,rail0,rail1,0,1,tones,stops)
    if open_amount>.015:
        p0=.14+near*.082*a
        p1=.825+near*.054*a
        strip(c,rail0,rail1,p0,p0+.076,bright,stops)
        strip(c,rail0,rail1,p1,p1+.085,dark,stops)

def fabric_bridge(c,left,right,t,tint=SNOW):
    top,low,qt,qb,air=layout(t)
    if top+low<1:
        paint(c,left.path if t<26 else right.path,tint)
        return
    ys,X,W,_,skew,mid,press,pulse=pulled(left,right,t)
    tones=[LILAC,YOLK,CLAY,MIST,'ae83fa',YOLK,'fb9b5b',LILAC,'fff0bf']
    def band(i):
        color=blend(tint,tones[i],pulse)
        silk(c,X[i],ys,W[i],i,color,tint,t,press)
    def shade(base,top):
        if press<.01:return
        x,w=X[base],W[base];z,h=X[top],W[top]
        with mask(c,poly(x-w*.5,ys,x+w*.5,ys)):
            for penumbra,weight in ((15,.07),(10,.14),(6,.27)):
                shade=poly(z-h*.5-penumbra,ys,z+h*.5+.51*penumbra,ys)
                paint(c,shade,'190d23',weight*press)
    def pair(i,j):
        band(i);shade(i,j);band(j)
    # The upper and lower fields meet in one cut. The ink and the
    # material have identical samples there, in opposite depth order.
    center=ys[mid]
    with crop(c,-2300,-1800,2300,center):
        for a,b in ((1,0),(2,3),(5,4),(6,7)):pair(a,b)
        band(8)
    with crop(c,-2300,center,2300,1800):
        band(0)
        for a,b in ((1,2),(4,3),(5,6),(8,7)):pair(a,b)
    # Swap the original glyphs only after the nearer cut is beyond
    # the edge of frame. Each of the two disconnected ends remains exact.
    a=left if qt<.5 else right
    b=left if qb<.5 else right
    with local(c,-skew*.5,-top):
        with crop(c,-2000,-1900,2000,a.cut+.78):paint(c,a.path,tint)
    with local(c,skew*.5,low):
        with crop(c,-2000,b.cut-.78,2000,1900):paint(c,b.path,tint)

def study(c,t):
    wash(c,INK)
    left=ending('Say','again',235)
    right=ending('Say','louder',235)
    with local(c,960,540):
        fabric_bridge(c,left,right,t)
        A=bar('Say','again',235).line
        B=bar('Say','louder',235).line
        dx=-lerp(A.cx,B.cx,u(t,16,34))-112*layout(t)[4]
        dy=-lerp(A.cy,B.cy,u(t,16,34))
        paint(c,tx(A.slice(0,6),dx,dy),SNOW)
if __name__=='__main__':still(lambda c:study(c,int(sys.argv[1])),f'nine-{sys.argv[1]}.png')
