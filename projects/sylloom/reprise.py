"""The 115 poses of the silent bar and its audible replay.

After the cue exchange, it carries the kick. Its t releases one strand
under the y and into the l of Play on the clap. The same sampled gestures
are shown twice. All four pressure bands come from the audible bar.
"""
from stage import *
from dataclasses import dataclass
from fold import form,loop_path
from pressure import play
from song import bar

VOID=f(76)
LIVE=f(80)
NEXT=f(84)
N=LIVE-VOID
# The silent bar shares the sounding performance's local offsets, down
# to the nearest-frame choice at the start of the second stress.
VOICE=phrase_frames(80,True)
assert VOICE==(0,29,43,58,86,115)
assert N==NEXT-LIVE==VOICE.end

def sound_drive(q):
    # Round off the cyclic boundary with the live downbeat.
    a=play(LIVE+q)
    b=play(LIVE)
    return tuple(lerp(x,y,u(q,111,N))for x,y in zip(a,b))

BERRY='5926b7'
RUST='a54007'

PARTS=((0,2),(2,4),(5,7),(8,12),(12,14))

def nearest(q,*where):
    return min((q-x+n for x in where for n in (-N,0,N)),key=abs)
def packet(q):
    q=q%N
    band=sound_drive(q)
    k=nearest(q,0,58)
    c=nearest(q,29,86)
    a=q-43
    s=q-58
    return band,k,c,a,s

@dataclass(frozen=True)
class Act:
    sx:float
    sy:float
    rise:float
    ink:object
    charge:float=0.
    bow:float=0.
    tip:float=0.

def accents(q):
    band,k,c,p,h=packet(q)
    bass,body,edge,air=band
    spring=beat(k,8,7,10)
    down=beat(k,0,6,9)
    clap=beat(c,0,6,9)
    step=beat(p,0,6,10)
    release=beat(h,0,7,10)
    press=plateau(k,-9,-2,4,19)
    pair=plateau(c,-9,-1,3,14)
    breath=plateau(p,-9,-2,3,12)
    hold=plateau(h,-7,0,29,53)
    sustain=plateau(h,1,13,35,53)
    # A two-part squeeze. The stem takes the note first and the dot
    # rebounds on its own short spring.
    sway=knots(k,(-13,0),(-6,-38),(0,105),(8,-84),(17,18),(25,0))
    amount=1 if q<31 or q>86 else .84
    active=Act(1+.28*down+.18*press+.076*spring,1+.28*press-.18*down+.22*spring,
        sway*amount+11*clap+19*step,blend(INK,BERRY,press),
        press*(.69+.29*bass),12*(down-spring),8*(down-spring))
    # The clapping surfaces converge. Preserve the word and maintain
    # the counter in a. The two sides close to 14 native pixels.
    span=knots(c,(-14,0),(-6,1),(0,0),(5,.21),(12,0))
    fold=knots(c,(-14,0),(-6,1),(0,0),(6,-.27),(14,0))
    fall=knots(c,(-12,0),(-6,26),(0,-79),(7,19),(17,0))
    def half(sign):
        return Act(1+.126*pair+.123*clap,1+.17*pair+.22*clap,fall+sign*20*fold-19*down,
            blend(INK,RUST,pair),pair*(.71+.27*edge),12*clap,-sign*12*clap)
    jump=knots(p,(-11,0),(-6,31),(0,-90),(7,36),(14,-11),(21,0))
    keep=plateau(h,-6,2,14,54)
    pickup=Act(1+.13*step+.07*breath-.064*keep,
        1+.17*breath+.17*step,jump-19*down+17*clap,blend(INK,RUST,breath),
        breath*(.78+.22*body),-30*step,0.)
    # An opening sound keeps running under the following clap.
    carry=knots(h,(-7,0),(0,69),(9,-41),(18,20),(33,-24),(49,0))
    texture=.56*body+.28*edge+.16*air
    bodycolor=blend(INK,BERRY,hold*(1-.36*sustain))
    end=Act(1+.18*release+.24*hold+.078*sustain*body,
        1+.24*release+.25*hold+.13*sustain*texture,carry+14*step+(body-.4)*34*sustain,
        bodycolor,keep*(.65+.35*texture),11*hold,14*hold*(1-sustain*.5))
    spans=(28*span-6*clap,-8*press-12*pair,-12*press-8*breath,4*step+4*hold)
    return (half(-1),half(1),active,pickup,end),spans

@lru_cache(maxsize=1)
def alphabet():
    size=264
    base=bar('Play','louder',size,482,-.033).line
    heavy=bar('Play','louder',size,568,-.033).line
    data=[]
    for i,j in PARTS:
        path=base.slice(i,j)
        raw=box(path)
        # Both master outlines come from the same shaped run.
        masters=form(path,heavy.slice(i,j))
        data.append((path,raw,masters))
    return base,data

@dataclass(frozen=True)
class Body:
    motion:Act
    path:sk.Path
    b:tuple
    x:float
    y:float
    w:float
    h:float
    master:object
    def vertex(self,p):
        u,v=p
        return (self.x+(u-self.b[0])*self.motion.sx,
            self.y+(v-self.b[1])*self.motion.sy)
    def trace(self):
        return tx(self.path,self.x-self.b[0]*self.motion.sx,self.y-self.b[1]*self.motion.sy,
            self.motion.sx,self.motion.sy)
    def bounds(self):return self.x,self.y,self.x+self.w,self.y+self.h

def place_words(q):
    q%=N
    acts,gaps=accents(q)
    line,data=alphabet()
    baseline=540-line.cy
    widths=[(b[2]-b[0])*a.sx for (_,b,_),a in zip(data,acts)]
    spans=[v+data[i+1][1][0]-data[i][1][2]for i,v in enumerate(gaps)]
    x=.5*(W-sum(widths)-sum(spans))
    groups=[]
    for i,((p,b,m),a) in enumerate(zip(data,acts)):
        h0=b[3]-b[1]
        y=baseline+(b[1]+b[3])*.5+a.rise-.5*h0*a.sy
        groups.append(Body(a,p,b,x,y,widths[i],h0*a.sy,m))
        x+=widths[i]+(spans[i] if i<4 else 0)
    return groups

def points(i,g,k):
    a=g.motion
    m=g.master
    p=lerp(m.light.p,m.heavy.p,clamp(a.charge))
    u,v=p.T
    z=(u-u.min())/np.ptp(u)
    h=(v-v.min())/np.ptp(v)
    # Ease to a horizontal tangent at each terminal.
    curve=np.sin(np.pi*z)**2
    x=g.x+g.w*(z+.010*a.charge*np.sin(2*np.pi*z))
    y=g.y+g.h*h+a.bow*(curve-.5)+a.tip*(z*z*(3-2*z)-.5)
    y+=(h-.5)*a.charge*g.h*(.111*curve-.045)
    if i==2:
        stem,dot=m.contours[:2]
        stroke=(x[stem].min()+x[stem].max())*.5
        width=x[stem].max()-x[stem].min()
        radius=width*(.6555-.035*a.charge)
        gap=18.77*g.motion.sy+beat(k,-5,5,5)*16-9*beat(k,0,4,5)+18*beat(k,7,7,9)
        upper=y[stem].min()-gap-radius
        a1=2*(u[dot]-u[dot].min())/np.ptp(u[dot])-1.
        a2=2*(v[dot]-v[dot].min())/np.ptp(v[dot])-1.
        # The dot remains round as it lands.
        x[dot]=stroke+radius*a1
        y[dot]=upper+radius*a2
    return np.column_stack((x,y))

def contour(i,g,k):
    a=g.motion
    if max(abs(a.bow),abs(a.tip),abs(a.charge))<.00005:return g.trace()
    return loop_path(points(i,g,k),g.master.contours)

def surface(c,p,i,g,d):
    a=g.motion
    amount=a.charge
    if amount<.002 or not -9<=d<18:
        paint(c,p,a.ink)
        return
    hot=i in (0,1,3)
    scale=(1,-1,.19,1,.65)[i]
    rise=(.26,.26,-1,-.28,.6)[i]
    l,y,r,z=box(p)
    length=((r-l)*abs(scale)+(z-y)*abs(rise))*.5
    strength=1./sqrt(scale**2+rise**2)
    dx,dy=scale*strength,rise*strength
    mult=lerp(-1.35,1.35,u(d,-8,12))
    sx=.5*(l+r)+mult*length*dx
    sy=.5*(y+z)+mult*length*dy
    w=35+48*amount
    # This polished inside edge travels through the ink only once.
    # It never adds a second layer to the silhouette.
    dark=blend(a.ink,'381927' if hot else '271445',.41*amount)
    glow=blend(a.ink,'dc6222' if hot else '8b5ae6',.81*amount)
    shades=[a.ink,dark,glow,a.ink]
    steps=[0,.47,.52,1.]
    c.drawPath(p,grad(c,(sx-w*dx,sy-w*dy),(sx+w*dx,sy+w*dy),shades,steps))

def show(c,q,groups):
    band,k,p,u0,h=packet(q)
    for i,g in enumerate(groups):
        letter=contour(i,g,k)
        surface(c,letter,i,g,(p,p,k,u0,h)[i])

def repeat_line(c,q,finish=True):
    from strand import underline
    q=q%N
    groups=place_words(q)
    underline(c,q,groups,finish)
    show(c,q,groups)

def reprise(c,t):
    wash(c,PAPER)
    repeat_line(c,(t-VOID)%N)

if __name__=='__main__':still(lambda c:reprise(c,int(sys.argv[1])),f'echo-{sys.argv[1]}.png')
