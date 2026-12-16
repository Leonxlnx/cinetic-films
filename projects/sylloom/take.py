"""An inherited meter turns the new text into another take.

This time the four guides already in the editor play the gesture. Their
centers, ends and colors stay where the edit put them until each speaks.
"""
from voice import *
from splice import ending,fabric_bridge,layout

SIZE=235
KICK1,CLAP1,LEFT1,HOLD1=phrase_frames(60)[:4]
KICK2,CLAP2,LEFT2,HOLD2,_,END2=phrase_frames(64)

def last_stress(t):
    # The color stays with e and r while they are being re-ordered.
    # Lift it on the next downbeat, exactly two beats after the attack.
    return plateau(t,HOLD2-11,HOLD2,END2-6,END2)

def switchback(x,r,height,y=0,double=False):
    a=1 if double else 0
    p=sk.Path()
    p.moveTo(x-r,y)
    for i in range(1+a):
        sx=x-r+2*r*i/(1+a)
        mid=x-r+r*(2*i+1)/(1+a)
        ex=x-r+2*r*(i+1)/(1+a)
        p.cubicTo(sx+.31*(mid-sx),y,mid-.42*(mid-sx),y-height,mid,y-height)
        p.cubicTo(mid+.42*(ex-mid),y-height,ex-.31*(ex-mid),y,ex,y)
    return p

def sign(c,x,y,w,cue,t,index,col):
    d=t-cue
    if d>19:return
    rise=u(d,-31,-2)
    force=beat(d,0,9,13)
    out=u(d,4,19)
    taper=1-out
    if taper<.001:return
    r=w*.5*(1-out*.54)
    height=(50,79,63,0)[index]*force
    land=(23,21,35,0)[index]*beat(d,1,7,18)
    y+=land
    if index==3:y+=out*260
    q=switchback(x,r,height,y,index==0)
    line(c,q,col,(6+11*force)*taper)
    dot(c,x-r,y,(6+force*4)*taper,col)
    if index==3:segment(c,x+r,y-8,x+r,y+8,col,5*taper)
    if -18<d<0 and index in [1,2,3]:
        # A single highlight races to the contact point.
        v=land_curve(d)
        ink=arcseg(q,max(0,v-.22),v)
        line(c,ink,SNOW,5+5*force,.8*plateau(d,-17,-10,-4,0))

def land_curve(d):return biased(d,-18,0,.55)

def guides(c,t):
    a=bar('Play','again',175)
    b=bar('Say','again',SIZE)
    x0,_=a.line.origin()
    x1,_=b.line.origin()
    for i,(p,q) in enumerate(zip(a.pieces,b.pieces)):
        warm=u(t,1716,1738)
        x=lerp(x0+p.cx,x1+q.cx,warm)
        width=lerp(p.w-4,q.w-4,warm)
        y=lerp(704,701,warm)
        sign(c,x,y,width,(CLAP1,KICK1,LEFT1,HOLD1-7)[i],t,i,(YOLK,LILAC,YOLK,LILAC)[i])

def inherit(c,t):
    wash(c,INK)
    a=bar('Say','again',SIZE)
    b=bar('Say','louder',SIZE)
    A=a.line
    B=b.line
    d=t-HOLD1
    parts=a.pieces
    ready=u(t,1716,1738)
    room=layout(d)[4]
    bias=u(d,16,34)
    scale=lerp(175/SIZE,1,ready)
    # The two characters shared by both measures are always drawn only once.
    with local(c,960,lerp(548,540,ready),scale):
        with local(c,-lerp(A.cx,B.cx,bias)-112*room,-lerp(A.cy,B.cy,bias)):
            clap(c,parts[0].path,t,CLAP1,SNOW,YOLK,1.24)
            if t<KICK1+30:kick(c,parts[1].path,t,KICK1,SNOW,LILAC,1.21)
            else:drum(c,parts[1].path,t,KICK2,SNOW,LILAC,.96,True)
        if d<5:
            with local(c,-A.cx,-A.cy):
                # The vocal pickup steps away, leaving the final stress
                # room to open. All nine contacts return at the cut.
                prep=plateau(t,LEFT1-9,LEFT1-4,LEFT1+1,LEFT1+12)
                with local(c,-13*prep,0):
                    half_beat(c,parts[2].path,t,LEFT1,SNOW,YOLK,1.3)
                paint(c,parts[3].path,blend(SNOW,LILAC,beat(d,0,5,5)))
        else:
            fabric_bridge(c,ending('Say','again',SIZE),ending('Say','louder',SIZE),d)
    if t<1810:guides(c,t)

@dataclass(frozen=True)
class Placed:
    path:sk.Path
    x:float
    y:float
    size:float
    @property
    def bounds(self):
        z=self.path.computeTightBounds()
        return (self.x-z.width()*.5*self.size,self.y-z.height()*.5*self.size,
                self.x+z.width()*.5*self.size,self.y+z.height()*.5*self.size)
    def draw(self,c,col=INK):
        with local(c,self.x,self.y,self.size):paint(c,place(self.path),col)
    def whole(self):
        return tx(place(self.path),self.x,self.y,self.size)

def articulation(t):
    return plateau(t,1886,1891,1897,1910)*29

def swell(t):
    # Free the word from the line on the second stress. A pressure change
    # travels over the baseline from the tall l to the last release of r.
    actor=bar('Say','louder',SIZE)
    p=actor.line
    rest=p.slice(7).computeTightBounds()
    v=u(t,1899,1921)
    seg=p.parts[7:]
    dots=[m.path for m in seg]
    metrics=[m.computeTightBounds()for m in dots]
    relative=[0]*len(dots)
    scale=[]
    for i,z in enumerate(metrics):
        grow=beat(t,1913+2*i,14,24)
        scale.append(1+.428*v+.13*grow+.065*(i-2.5)*plateau(t,1900,1911,1921,1938))
        if i:
            prev=metrics[i-1]
            margin=(z.left()-prev.right())*.5*(scale[i-1]+scale[i])
            if i==4:margin+=articulation(t)
            relative[i]=relative[i-1]+.5*(prev.width()*scale[i-1]+z.width()*scale[i])+margin
    span=relative[-1]+.5*(metrics[0].width()*scale[0]+metrics[-1].width()*scale[-1])
    center=lerp(960+rest.centerX()-p.cx,960,v)
    x0=center-.5*span+.5*metrics[0].width()*scale[0]
    baseline=lerp(540-p.cy,540-1.428*rest.centerY(),v)
    out=[]
    for i,z in enumerate(metrics):
        h=z.height()
        reaction=beat(t,1913+i*2,8,18)
        kick=knots(t-LEFT2,(-11,0),(-5,1),(0,-.17),(5,.12),(12,0)) if i<4 else 0
        stress=knots(t-HOLD2,(-6,0),(0,1),(6,-.33),(14,0)) if i>=4 else 0
        y=baseline+scale[i]*z.centerY()-58*kick-34*reaction+11*stress
        out.append(Placed(dots[i],x0+relative[i],y,scale[i]))
    return out

def fall_away(c,t,actor,lead):
    # A quiet answer to the swell. As the last word grows, the first
    # two decrease in volume together, without a crop through their ink.
    x,y=actor.line.origin()
    a,b=actor.pieces[:2]
    if t<LEFT2:
        with local(c,x,y):
            hands(c,a.path,t,CLAP2,INK,MULBERRY,1.33)
            drum(c,b.path,t,KICK2,INK,LILAC_INK,.96,True)
        return
    q=u(t,LEFT2,HOLD2)
    if q>.998:return
    pivot=b.path.computeTightBounds().right()
    original=actor.pieces[2].path.computeTightBounds().left()-pivot
    # The pickup has opened the loud / er spacing symmetrically.
    # Compensate for its leftward half to keep the very first pose.
    margin=(original-.5*articulation(LEFT2))*(1-.79*q)
    right=lead.bounds[0]-margin
    # Let the descender lead the recession. Keep a little more height
    # in the letters on approach and pull the ink from them at the end.
    v=sin(q*pi)
    w=1-q
    with local(c,right,y+24*v+46*q,w,w*(1+.08*v)):
        c.translate(-pivot,0)
        if t<CLAP2+17:hands(c,a.path,t,CLAP2,INK,MULBERRY,1.33)
        else:paint(c,a.path,INK,1-u(q,.73,.975))
        paint(c,b.path,INK,1-u(q,.73,.975))

def louder(c,t):
    # A match cut on the bass, preserving every letter's center and
    # changing both its surface and the direction of the ink contrast.
    wash(c,LILAC)
    a=bar('Say','louder',SIZE)
    poses=swell(t)
    if t<HOLD2:fall_away(c,t,a,poses[0])
    for i,element in enumerate(poses):
        p=element.whole()
        v=plateau(t,1887,1893,1898,1906) if i<4 else last_stress(t)
        k=HOLD2+i*2
        a=beat(t,k,9,18)
        base=blend(INK,LILAC_INK,v)
        strips(c,p,t,k,base,blend(MULBERRY,INK,a*.5),14)

def perform(c,t):
    if t<KICK2:inherit(c,t)
    else:louder(c,t)

if __name__=='__main__':still(lambda c:perform(c,int(sys.argv[1])),f'perform-{sys.argv[1]}.png')
