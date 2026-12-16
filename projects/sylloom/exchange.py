"""An assignment becomes a physical pair of leads. Their destination is always
a word in the exact line, their source the two recorded accents in the editor."""
from link import *
from song import bar
from signature import stroke

def signed_hook(c,x,y,theta,col,scale,light=0):
    # The connector has the same half-beat cut as the mark.
    with local(c,x,y,scale,scale,theta):
        p=curve((-15,7),(-15,-6),(-15,-13,-9,-13),(13,-13),(8,-3),(-1,-3),(-1,7),None)
        paint(c,p,col)
        if light>0:
            with local(c,8,2,1,1,180):
                paint(c,p,SNOW,light)

def crossing_wire(h0,x0,x1,y0,y1,width,t,shade,active,k=0):
    # Planar curves share a tangent at the two terminals, regardless of
    # their top-end displacement. The source stays on its own beat.
    dx=x1-x0
    d=y1-y0
    direction=1 if k==0 else -1
    bow=38*sin(pi*(1-h0*1.41)+k*.68)
    bend=-direction*hop(t,840,905)*44
    # Path traced bottom to top. The extra paired control gives the
    # cable a swept curve as its leading end catches its new partner.
    z=(x0+x1)/2+bow+bend
    y=(y0+y1)/2-12*direction*hop(t,838,899)
    bulge=(.225+.026*active)*dx
    p=curve((x0,y0),(x0,y0+d*.32,z-bulge,y-d*.135,z,y),(z+bulge,y+d*.135,x1,y1-d*.28,x1,y1))
    return p

def crossfill(c,p,shade,width,active,taper=1):
    if width<1:return
    q=arcseg(p,1-taper,1) if taper<1 else p
    if taper<.01:return
    line(c,q,shade,width)
    if width>8:
        d=sk.PathMeasure(q,False,4)
        l=d.getLength()
        # A restrained light edge and two material ribs, following
        # the moving rail's own normal rather than the whole frame.
        for scale,col,w in [(.22,SNOW,.115),(-.30,INK,.08)]:
            hi=sk.Path()
            for j in range(49):
                pos,tan=d.getPosTan(l*(j+1)/50)
                x=pos.x()-tan.y()*scale*width
                y=pos.y()+tan.x()*scale*width
                if j==0:hi.moveTo(x,y)
                else:hi.lineTo(x,y)
            line(c,hi,col,width*w,(.31 if scale>0 else .19)*u(width,8,18))

def finalslots():
    actor=bar()
    l=actor.line
    return tuple(tx(p.path,960-l.cx,540-l.cy) for p in actor.pieces)

def gold(label):
    return YOLK if label=='Clap' else LILAC

def exchange(c,t):
    # The pulse lands on 816 and the handoff itself lands at 874.
    if t<805:board_voices(c,t);return
    s=u(t,805,824)
    head=u(t,805,820)
    assign=u(t,842,875)
    lift=u(t,885,916)
    drop=u(t,908,932)
    curtain=lerp(TOP,-88,head)
    wash(c,LIGHTBG)
    if t<822:
        with local(c,0,-184*head):header(c)
    rect(c,-20,curtain,1940,1100,INK)
    if t<822:
        with local(c,0,493*head):score(c,grid(t),one=1,two=1)
    final=finalslots()
    # Leave only the two actual targets of the switch for this close-up.
    old=words()
    positions=[]
    for i,base in enumerate(old[:2]):
        b=base.computeTightBounds()
        dest=final[i].computeTightBounds()
        x0=lerp(b.centerX(),[690,1230][i],s)
        x=lerp(x0,dest.centerX(),lift)
        sc=lerp(lerp(1,1.016,s),dest.width()/b.width(),lift)
        y0=lerp(b.centerY(),[446,430][i],s)
        y=lerp(y0,dest.centerY(),lift)
        positions.append((x,y,sc))
    if t<818:
        with local(c,327*s,0):
            silk_gate(c,old[2],1-head,INK,PURPLE,.7,135)
            with crop(c,0,curtain,1940,1080):silk_gate(c,old[2],1-head,SNOW,YOLK,.7,135)
    if 805<=t<918:
        ph=phrase('Now swap the two.',104,471,-.032)
        if t<889:launch(c,ph,t,[821,827,831,835],960,213,SNOW,kind=(3,2,0,1))
        else:
            with local(c,*ph.origin(x=960,y=213)):
                for i,p in enumerate(ph.am):
                    q=1-u(t,890+2*i,905+2*i)
                    with local(c,0,-50*(1-q)):
                        silk_gate(c,p.path,q,SNOW,LILAC,.78,66,i%2==0)
    # The application control shrinks into the crossing point.
    if 816<t<854:
        a=plateau(t,816,829,841,854)
        with local(c,960,649,1.9*a,1.9*a,0):
            tabicon(c,0,0,0,blend(SOFT,SNOW,a))
    # A pulse travels along the exact cubic whose two ends map beat to type.
    attachments=[]
    for k,i in enumerate((0,1)):
        j=1-i
        sx=lerp(old[i].computeTightBounds().centerX(),[690,1230][i],s)
        sy=lerp(505,846,s)
        a=u(t,842+4*i,875+3*i)
        x0=lerp(positions[i][0],positions[j][0],a)
        y0=lerp(positions[i][1],positions[j][1],a)
        y=lerp(y0+133,624,lift)
        y+=76*hop(t,842+4*i,875+3*i)*(-1 if i==1 else 1)
        title='Kick' if i==0 else 'Clap'
        col=gold(title)
        key=874 if i==0 else 903
        impulse=beat(t,key,7,20)
        thickness=lerp(5,37,plateau(t,823,855,892,913))*(1+.28*impulse)
        taper=1-u(t,896,914)
        w=crossing_wire(a,sx,x0,sy-45,y,thickness,t,col,impulse,i)
        attachments.append((w,col,thickness,impulse,taper,x0,y))
        # No die-cut capsule survives the expansion into the diagram.
        if t<907:
            # One drawn label changes scale as its old ground retreats.
            g=u(t,808,828);fade=1-u(t,890,906)
            scale=knots(t,(809,38/48),(829,1),(891,1),(912,.84))
            if g<.999:
                rect(c,sx-89,sy-35,sx+89,sy+35,LAVENDER if not i else SUN,34,1-g)
            with local(c,sx,sy+18*g,scale):
                voice_sign(c,title,-58-22*g,0,51,blend(PURPLE if not i else HONEY,col,g),impulse,fade)
                say(c,title,30.3-3.3*g,0,48,blend(INK,SNOW,g),round(lerp(536,493,g)),-.02,fade)
    # The upper loom thread masks the lower one before its deep return.
    for i,(p,col,w,hit,tp,x,y) in enumerate(attachments):
        front=u(t,819,842)
        q=u(t,811,824)
        if t<812 or tp<.012:continue
        if i==1:
            line(c,arcseg(p,1-tp*q,1),INK,w+17,front)
        crossfill(c,p,col,w,hit,tp*q)
        if tp>.13:
            node=q*min(1,tp*2)
            dot(c,x,y,w*.56*node,col)
            if w>16:dot(c,x,y,w*.16*node,INK)
        # Timed onset traverses the actual source-to-word segment.
        launch_t=874 if i==0 else 903
        tick=unit(t,launch_t-13,launch_t)
        if 0<tick<1:
            pm=sk.PathMeasure(p,False)
            a,b=pm.getPosTan(pm.getLength()*tick)
            dot(c,a.x(),a.y(),max(4,w*.29),SNOW)
    # The two destinations keep their original reading order throughout.
    for i,(x,y,sc) in enumerate(positions):
        p=old[i]
        b=p.computeTightBounds()
        col=SNOW
        if t>866:col=blend(col,[YOLK,LILAC][i],u(t,867+4*i,881+2*i))
        with local(c,x,y,sc):
            c.translate(-b.centerX(),-b.centerY())
            if i==0:clap(c,p,t,903,col,SNOW)
            elif t<914:kick(c,p,t,874,col,SNOW,.77)
            else:kick(c,p,t,932,col,SNOW,1.03,True)
            if curtain>0:
                with crop(c,-1400,-1200,2200,(curtain-y)/sc+b.centerY()):
                    paint(c,p,INK)
    if t>908:
        for i,k in ((2,919),(3,927)):
            breath(c,final[i],t,k,SNOW,LILAC,i)

def trade(c,t):
    wash(c,INK)
    left,right,a,last=finalslots()
    k1=960 if t<991 else 1018
    k2=932 if t<965 else 989
    if t<1046:
        clap(c,left,t,k1,YOLK,SNOW,1.16)
        kick(c,right,t,k2,LILAC,SNOW,1.03,True)
        half=beat(t,980,6,14)
        mod(c,a,0,-half*11,col=SNOW)
        strips(c,last,t,997,SNOW,LILAC,11)
    else:
        for i,p in enumerate((left,right,a,last)):
            z=p.computeTightBounds()
            silk_gate(c,p,1-u(t,1025+2*i,1039+2*i),SNOW,YOLK,.88,92,i%2==1)

def bridge(c,t):
    if t<932:exchange(c,t)
    elif t<1045:trade(c,t)

if __name__=='__main__':still(lambda c:bridge(c,int(sys.argv[1])),f'bridge-{sys.argv[1]}.png')
