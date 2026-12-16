"""Two plans on one afternoon. An elongated serviceable desk in jacket coordinates."""
from plates import *

def ink_title(s,b,words,x,y,z,size=144,align=0,tracking=-.017,lag=.046,face=SERIF,col=INK):
    """Press each letter onto a measured baseline; the matrix retains its exact word advance."""
    running=0.
    lengths=[width(word,size,face,tracking) for word in words.split()]
    space=.255*size
    span=sum(lengths)+(len(lengths)-1)*space
    left=x-align*span
    n=0
    for j,w in enumerate(words.split()):
        # Keep 'fl' together, preserving its actual ligature rather than two offsets.
        for seed in re.finditer(r'fl|fi|.',w):
            i=seed.start();k=seed.group(0)
            advance=width(k,size,face,tracking)
            X=left+width(w[:seed.end()],size,face,tracking)-.5*advance
            age=b-(n*lag+j*.112)
            n+=1
            if age<0.:continue
            u=arrival(age,0.,.72,3.8)
            tilt=1.3*sin(n*6.92)+.62*cos(n*4.31)
            baseline=(.011*sin(n*8.01)-.0047*cos(n*2.08))*size
            down=1.-u
            im=.99+.009*sin(n*9.24)+.041*pulse(age,.30,.087)
            with s.group(X,y+baseline+size*down*.17,z+65*down,im,rx=-53*down,rz=tilt+(6*sin(n)-12)*down):
                label(s,k,0.,0.,0.,size,face,col,0.,align=.5,opac=clip(u*1.77),mode=.62)
        left+=lengths[j]+space

def graphite(s,b,A,B,D,w=5.,ink=PERSIMMON):
    """A pencil track whose endpoint is also the nib target."""
    p=clip(b)
    a=iso(23,p)[:,None]
    q=(1.-a)**2*A+2.*(1.-a)*a*B+a**2*D
    q[:,1]+=.31*np.sin(a[:,0]*32.)
    if p>0.:s.line(q,w,ink,cast=False)
    return q[-1]
def contact(s,b):
    # Three graphic gusts around the dog's ear.
    origin=[(-91,-50,0.),(-61,-56,.42),(-34,-55,.81)]
    target=[(-104,-82),(-62,-91),(-19,-87)]
    end=None
    for j,(x,y,a) in enumerate(origin):
        X,Y=target[j]
        if b<a-.203:break
        end=graphite(s,arrival(b,a-.203,a+.041,1.5),v(x,y,1.),v((x+X)*.5-1,(y+Y)*.5,1.),v(X,Y,1.),4.1,PERSIMMON)
        if j<2 and b<origin[j+1][2]-.203:
            u=ramp(b,a+.041,origin[j+1][2]-.203)
            end=mix(end,v(*origin[j+1][:2],1.),u)+v(0,0,9*sin(pi*u))
    return end if end is not None else v(-91,-50,1.)

def setup(s,b):
    u=ease(b,.49,2.83,2.06)
    exit=ease(b,5.01,6.05,2.23)
    through=ease(b,5.61,6.01,1.66)
    bx=428.;by=2.
    book_pose=affine(bx,by,0,rz=5.1)
    # The calligraphic underline takes over from the proof without a second pencil.
    pull=ease(b,.93,3.31,1.85)
    tip0=v(-610,189,-71)
    tip1=v(-390,165,-71)
    tip2=v(-171,188,-71)
    pen_end=v(-203,48,428)
    dest=mix(tip2,pen_end,exit)
    e=mix(23,-22,exit)
    theta=mix(25,0,exit)
    target=dest+xf3(v(284,0,0),affine(ry=-theta,rz=e))
    span=zoom(336,2030,u)*(1.+.025*sin(.79*b))
    focus=mix(v(mix(397.,9.,u),mix(-26.,3.,u),0.),target,exit)
    span=zoom(span,135.,exit)*zoom(1.,.207,through)
    s.cam(*focus,span=span,rx=mix(-17,-2.36,u)*(1-exit),ry=mix(6,2.,u)*(1-exit),rz=mix(-11,-1.7,u)*(1-exit),
          focus=mix(0,-47,u)*(1-exit)+22.*through,aperture=mix(.37,.23,u),focal=1.9)
    table(s,0)
    with s.group(M=book_pose):
        jacket_prop(s,False,marks=False)
        tip=s.point(*contact(s,b))
    ink_title(s,b-2.36,'A cover',-825.,-116.,-72,159.)
    ink_title(s,b-2.55,'to draw.',-825.,73.,-72,159.)
    end=graphite(s,step(b,3.31,4.35),tip0,tip1,tip2,10.4)
    if b<3.31:
        end=mix(tip,tip0,pull)+v(33,302,229)*sin(pi*pull)
    if b>4.35:end=dest
    # Grade the last facet to the illuminated panel on the far side of the cut.
    pencil(s,*end,size=1.08,heading=mix(-39,e,pull),elevation=mix(29,theta,pull),spin=-38+17*sin(1.44*b),pigment=PERSIMMON,
           shell=tint(FIELD,0xF6A511,through))

def wind(s,b):
    t=(b-6.)*4/7
    u=arrival(b,6.,7.68,3.3)
    v1=ease(b,10.56,12.12)
    at=v(434+69*cos(t*2.35),-93+56*sin(t*2.1),69.)
    # Come out of the yellow shaft into the unprinted lower panel of the sail.
    amber=xf3(v(45.,229.,23.5),affine(*at,.966,rx=7.,ry=-2.,rz=33.))
    widen=arrival(b,6.,6.57,2.2)
    pivot=mix(mix(amber,at+v(48,87,0.),widen),v(0.,0.,0.),u)
    s.cam(*pivot,span=zoom(258.,1980.,u)*zoom(.252,1.,widen)*(1.-.023*t),rx=-3.6,ry=2.8,rz=-2.2*(1-u)-1.8*v1,
          focus=13.,aperture=.36,focal=1.75)
    s.card(None,0,0,-227,4200,2500,color=0x9FD9E9)
    for i,(x,y) in enumerate([(-885,-315),(90,-342),(827,196)]):
        p=s.plate('cloud'+str(i),411,138,lambda c:cloud(c,i),scale=1.5)
        s.card(p,x-62*t,y,-149,w=415.)
    swifts(s,t,-170+80*t,-235,-94,.81)
    knot=flight(s,t,*(at+v(520,-753,0)*v1),.966,24+9*cos(t*2.6),7+13*sin(t*4.),-14+12*cos(t*4.))
    q=iso(72)[:,None]
    linev=mix(v(-465,748,-8),knot,q)+np.sin(q*pi)*v(68,107+44*sin(t*4),25)
    s.line(linev,4.2,INK)
    ink_title(s,b-6.99,'A kite',-813.,-88.,-73,164.)
    ink_title(s,b-7.22,'to fly.',-813.,102.,-73,164.)
    graphite(s,step(b,8.48,9.43),v(-568.,235.,-72.),v(-450.,204.,-72.),v(-325.,224.,-72.),10.2)

def rush(c,which):
    # An illustration on a cut ticket, readable even with the two stubs side by side.
    bg=[0xBCE7F8,0xFFDC74][which]
    linecolor=[0x2587C5,0xD69022][which]
    rr(c,7,7,755,229,13,bg)
    rr(c,7,7,16,229,6,linecolor)
    # A row of punched holes, with entry notches and a slight compressed rim.
    c.save()
    c.clipRect(sk.Rect.MakeLTRB(7,7,762,236))
    blade=sk.Paint(AntiAlias=True,BlendMode=sk.BlendMode.kClear)
    for yy in [7,236]+[29+i*16 for i in range(13)]:
        r=6.1 if yy in (7,236) else 2.85
        disk(c,233.78,yy-.57,r+.4,INK,.21)
        disk(c,234.12,yy+.56,r+.19,W,.54)
        c.drawCircle(234,yy,r,blade)
    c.restore()
    if which==0:
        xf(c,117,131,.77,-40)
        rr(c,-59,-21,156,42,3,FIELD)
        rr(c,-59,-19,153,6,0,PULP,.61)
        rr(c,-59,6,153,12,0,0xDA7718)
        rr(c,80,-21,27,42,5,PERSIMMON)
        rr(c,60,-21,16,42,0,INK)
        line(c,64,-19,64,19,3,PULP)
        daub(c,'M -112 0 L -59 -21 L -59 21 Z',0xCE8848)
        daub(c,'M -112 0 L -91 -8 L -91 8Z',INK)
        nib(c,'M -112 0 L -60 -21 L 101 -21 Q 109 -21 109 -11 L 109 11 Q 109 21 101 21 L -60 21Z',4.2,INK)
        c.restore()
    else:
        xf(c,128,100,.239,28)
        c.translate(-260,-261);tiny_sun(c)
        nib(c,'M 258 661 Q 190 710 304 750',8.,INK)
        c.restore()
    txt(c,'4',383,110,193,INK,'Heavy',-.06)
    txt(c,'PM',570,127,103,INK,'Strong',-.036)
def conflict(s,b):
    land=arrival(b,12.,13.18,3.)
    impact=pulse(b,13.07,.121)
    lock=ease(b,14.68,15.92,2.3)
    s.cam(0.,0.,0.,span=mix(1950.,1920.,lock),rz=1.2*(1-land),focus=0.,aperture=.29)
    s.card(None,0,0,mix(-100.,-3.,lock),3300,1900,color=tint(PULP,W,lock))
    ink_title(s,b-12.14,'Both at',0,-244-495*lock,-72.,157.,align=.5)
    for j,sgn in enumerate([-1.,1.]):
        u=arrival(b,12.-.11*j,13.08+.06*j,2.7)
        x=sgn*(415+725*(1-u)-32*impact)
        x=mix(x,[-312.55,524.8][j],lock)
        colorp=[0xAEE3F8,0xFFD667][j]
        with s.group(x,mix(72+101*(1-u),23.37,lock),mix(51+j*12,0,lock),rz=sgn*(17*(1-u)-2.4+3.1*impact)*(1-lock),rx=39*(1-u)):
            p=s.plate('rough-hour-'+str(j),770,243,lambda c:rush(c,j),scale=1.6)
            s.card(p,w=mix(778.,(855. if j==0 else 812.),lock))
def stamp(s,b,n,x,y,z,fade=1.):
    if b<0:return
    u=arrival(b,0.,.52,3.2)
    if u<.01:return
    with s.group(x,y+(1.-u)*66,z+123*(1.-u),1.+.42*(1-u),rz=-9+23*(1-u),rx=-34*(1-u)):
        label(s,str(n),-62.,0.,0.,194.,'Heavy',INK,-.046,cast=True,opac=fade*u)
        label(s,'PM',63.,24.,0.,68.,'Strong',INK,-.036,cast=True,opac=fade*u)
        cir=step(b,.27,1.17)
        if cir<=.01:return
        q=np.linspace(-.71*pi,(-.71+2.18*cir)*pi,max(4,int(145*cir)),dtype='f4')
        curve=np.stack((177*np.cos(q)+4*np.sin(q*2.3),131*np.sin(q)+6*np.sin(q*1.5),np.zeros_like(q)+1.4),axis=1)
        s.line(curve,7.8,PERSIMMON,o=fade,cast=False)
def return_to_desk(s,b):
    # The scroll arrives with zero velocity. Ease the dolly out of its last
    # position over the next eight frames before gaining full speed.
    local=max(0.,b-38.)
    drive=local*local/.48 if local<.24 else local-.12
    p=arrival(drive,0.,2.03,3.2)
    turn=ease(b,40.31,42.54,1.98)
    pause=ramp(b,42.14,42.68)
    # First frame is exactly registered to the proof image on the Notion page.
    cam=mix(v(-135.,-250.,0.),v(-26.,0.,0.),p)
    up=ease(b,43.25,45.,2.15)
    s.cam(*cam,span=zoom(650.,2050.,p)*(1.+.005*p*(1.-pause)),rx=-9*p,ry=-4*p+5*turn,rz=-2.1*p+2.*up,
          focus=-21.*p,aperture=.29,focal=1.91)
    light=ramp(b,38.,38.24)
    table(s,0,light)
    with s.group(0.,0.,0.,rz=4.2*p-3*up):
        jacket_prop(s,False,turn,lit=light)

    stamp(s,b-39.,2,-681.,-57.,-72.)
    pencil(s,507.,-108.,-49.,1.14,64.,0.,31.,PERSIMMON)
    pencil(s,587.,-72.,-50.,.98,59.,0.,15.,INK,0x278AD1)

def test():
    s=Press(800)
    for b,f in [(-.24,setup),(2.3,setup),(4.1,setup),(5.76,setup),(6.1,wind),(9,wind),(13.8,conflict),(15.9,conflict),(38.,return_to_desk),(41.36,return_to_desk),(43.,return_to_desk)]:
        guard.budget(HERE)
        s.start();f(s,b);s.expose()
        cv.imwrite(str(HERE/'prev'/f'desk{b:g}.png'),s.read()[:,:,::-1])
    s.release()
if __name__=='__main__':test()

