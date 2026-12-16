"""A hinged paper theatre.

The book is built around the spine of the closed 800 by 940 jacket. In theatre units
the open spread is 2200 wide, its ground is Y=458 and its depth runs from -646 to 646.
Each skyline half is attached to one of the rigid boards. Horizontal creases let trees,
hills and the two puppets lift from the inside face of the spread. At full extension
the inside of the book is the same coordinate system as the tracking camera.
"""
from desk import *

GROUND=458.
RATIO=800./1100.
def valley(c):
    daub(c,'M 0 0 L 800 0 800 940 0 940 Z',0xDCE3A4,.1)
    daub(c,'M 0 420 C 413 225 547 524 800 344 L 800 940 L 0 940Z',0xAED475,1.)
    daub(c,'M 0 775 C 420 773 579 572 800 682 L 802 942 L -3 942Z',0x8AB963,.83)
    for i in range(3):
        x=[34,729,671][i];y=[854,607,861][i]
        xf(c,x,y,1.,i*9.-17)
        daub(c,'M 0 0 Q -29 -9 -26 -41 Q 3 -32 0 0Z M 0 0 Q 3 -33 36 -21 Q 29 -2 0 0Z',0x55954F,.5)
        c.restore()
    rng=np.random.default_rng(59)
    for j in range(48):
        x,y=rng.uniform(14,778),rng.uniform(501,934)
        line(c,x,y,x+14,y+3,2.4,0xF5FFD2,.6)
    rr(c,0,0,11,940,0,0x244F32,.18)
    line(c,14,0,14,940,3,0xFFFFCF,.58)
def block(s,cover,proof=None):
    # Local board occupies the half-space X >= 0. When closed the page blocks meet
    # at z=0 with one facing downward.
    sign=1 if cover else -1
    s.card(None,399.,0,sign*26.,800,940,color=0x143772)
    for i in range(4):
        s.card(None,399.,0.,sign*(23-i*5.2),784-1.6*i,925+1.5*sin(2*i),
               color=[0xEBDDB7,PULP,0xEFDDB8,0xECEACE][i],cast=i==0)
    p=s.plate('inside-page',800,940,valley,1.3)
    s.card(p,399.,0.,sign*3.1,778.,920.)
    if cover:
        if proof is None or proof[0]>0.:
            s.card(print_art(s,True),400.,0.,27.)
        if proof is not None:
            turn,light,clearance=proof
            # The broad shadow trails the departing sheet. Carry both out of view.
            drift=351.*ramp(turn,.666,.958)
            leaf(s,print_art(s,False),turn,x=400.-drift,z=27.+clearance,lit=light)
    s.card(None,5,0,sign*23.,18.,937.,color=0x16478B)

@contextmanager
def side(s,left,opening):
    """Attach the miniature to the correct side of the spine."""
    dx=(180.-opening) if left else 0.
    with s.group(ry=dx):
        with s.group(0.,0.,(GROUND*RATIO),s=RATIO,rx=-90.):
            yield s
@contextmanager
def hinge(s,z,angle,y=GROUND-10,gap=10.,stand=0.):
    # Narrow folds pack tightly into the two board recesses. The stage bridge
    # extends as each layer opens, accommodating the printed shapes within the book.
    unfold=ramp(angle,0.,72.)
    with s.group(0,y-gap*(1.-unfold),z-stand*(1.-unfold),s=(1,1,.012+.988*unfold),rx=angle-90):
        with s.group(0,-y,-z):
            yield s
def paper_sky(c):
    daub(c,'M 6 266 C 75 84 309 63 491 91 Q 738 8 1068 32 Q 1352 8 1672 102 C 1822 76 2062 116 2118 261 L 2118 1033 L 6 1033Z',SKY,.8)
    # Light scoring on either side of the central fold.
    rr(c,1057,32,5,980,0,0x478E9E,.17)
    rr(c,1063,32,2.5,980,0,PULP,.56)
def flyleaf(c):
    # The inside wrapper shows a pair of line illustrations on its reverse.
    for i in [0,1]:
        xf(c,507.+i*1090,504.,1.8,180.)
        c.translate(-260,-219)
        nib(c,'M 36 221 Q 118 201 156 238 C 293 363 307 44 175 139 C 68 206 370 329 452 137',2.4,0x457A71,.3)
        if i==1:
            xf(c,452,137,.32,35)
            c.translate(-260,-205)
            tiny_sun(c)
            c.restore()
        else:
            for x,y in [(442,133),(413,87),(379,157)]:
                xf(c,x,y,1.,-14)
                nib(c,'M -19 -3 Q -8 -7 0 7 Q 6 -5 19 -8',3.3,INK,.3)
                c.restore()
        c.restore()

def half_sheet(s,p,left,top,z,lift):
    w=1062.
    x=-1062. if left else 0.
    u0=.0 if left else .5
    with hinge(s,z,lift,gap=(22. if z<-400 else 9.)):
        u=grid_uv(1,1)
        X=x+u[:,:,0]*w
        Y=top+(GROUND-7.-top)*u[:,:,1]
        q=np.dstack((X,Y,np.zeros_like(X)+z))
        if z<-400:uv=np.dstack((.5*u[:,:,0]+u0,u[:,:,1]*min(1.,(GROUND-top)/p.h)))
        else:uv=np.dstack(((X+1940.)/p.w,(Y-top)/p.h))
        s.mesh(q,p,uv=uv,back=True)
        if z<-400 and lift<92.:
            r=s.plate("flyleaf",2124,1035,flyleaf,scale=1.)
            s.mesh(q-v(0.,0.,2.8),r,uv=uv,cast=False)
def slack_angle(b,a,d,peak=7.):
    return 90.*arrival(b,a,a+d,2.72)+peak*pulse(b,a+.78*d,.145*d)-peak*.24*pulse(b,a+d*1.12,d*.17)
def paper_set(s,b,opening):
    p=s.plate('sky-fold',2124,1035,paper_sky,1.13)
    for left in [False,True]:
        with side(s,left,opening):
            half_sheet(s,p,left,-572.,-448.,slack_angle(b,46.64,1.63,3.2))
            for j,(y,z,_) in enumerate(BANK):
                sheet=ridgeline(s,j)
                half_sheet(s,sheet,left,y,z,slack_angle(b,46.86+j*.091,1.36-.064*j,3.4))
            haze=slack_angle(b,46.89,1.42,5.1)
            with hinge(s,-344.,haze,stand=63.):
                idx=0 if left else 2
                pcloud=s.plate('cloud'+str(idx),411,138,lambda c:cloud(c,idx),1.5)
                s.card(pcloud,(-632. if left else 819.),(-237. if left else -390.),-344.,w=(412. if left else 322.))
            for j,(x,z,h,k) in enumerate(GROVE):
                if abs(x)>970 or (x<0)!=left:continue
                with hinge(s,z,slack_angle(b,46.94+.047*j,1.18,6.6)):
                    # The supporting paper tongues disappear behind the hill.
                    planted=94+edge(1,x)+15
                    length=GROUND-7.-planted+9.
                    s.card(None,x,GROUND-7.-length*.5,z-2.,15,length,color=0x5D6A3A)
                    tree(s,x,planted,z,h,k,tilt=3*sin(j)+3*cos(j))
            for j,(x,h,k) in enumerate([(-948.,230.,0),(-788.,124.,1),(-685.,105.,1),
                                         (663.,170.,0),(766.,102.,1),(911.,219.,1)]):
                if (x<0)!=left:continue
                with hinge(s,148.,slack_angle(b,47.34+.04*j,1.07,7.)):
                    blossom(s,b*.17+j,x,426.,148.,h/174.,k,18*sin(j*4.),1.)
    # Birds are mounted just above the sky.
    if b>47.19:
        with side(s,True,opening):
            with hinge(s,-221.,slack_angle(b,47.19,1.18,2.3),stand=195.):
                swifts(s,(b-48.)*.12,-291.,-316.,-221.,1.02,-4.)

def heroes(s,b,opening):
    t=(b-52.)*4./7.
    runup=step(b,50.,52.)
    ph=runup*runup
    power=arrival(b,47.67,49.39,3.)
    with side(s,True,opening):
        with hinge(s,94.,slack_angle(b,47.39,1.14,4.),gap=5.5,stand=268.):
            release=ease(b,50.14,51.13,1.86)
            if release<1.:
                for x in (-415.,-277.):
                    length=286.*(1.-release)
                    s.card(None,x,GROUND-9.-length*.5,90.,18.,length,color=0x89B65E)
                    s.card(None,x-5.,GROUND-9.-length*.5,90.8,5.,length,color=0xA1C86B,cast=False)
            a=run(s,t,x=-349.+18*sin(t)*runup,y=159.,z=98.,size=1.14,angle=-6.,phase=ph,gaze=-5.)
    with side(s,False,opening):
        with hinge(s,-111.,slack_angle(b,47.25,1.32,5.1),gap=4.5,stand=327.):
            k=flight(s,t,397.,-170.+17*sin(t),-111.+206*power,.814,
                     29.+5.*sin(t*1.78),6.,-14.+6*sin(t*2.),tail=1.)
    if b>47.8:
        # Draw this connecting piece in world space. Parent board poses have already
        # been applied once to the attachment points.
        with s.group(M=np.linalg.inv(s.M)):
            cord(s,t,a,k,.068+.049*(1.-power),4.4*mix(.72,1.,power))

def cyclorama(s,light=1.):
    # A bent sheet from floor to wall, no hard intersection in the orbit.
    th=np.linspace(.5*pi,0.,22,dtype='f4')
    y=np.r_[-1690.,-900.-790.*np.sin(th),2600.]
    z=np.r_[3800.,-75.+790.*(1.-np.cos(th)),-75.]
    q=np.stack((np.zeros_like(y),y,z),axis=-1)
    uv=grid_uv(1,len(q)-1).copy()
    uv[:,0,1]=uv[:,1,1]=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=-1))]/8600.
    s.mesh(np.stack((q-v(4300.,0.,0.),q+v(4300.,0.,0.)),axis=1),color=PULP,cast=False,
            uv=uv,surface=(8600.,8600.),lit=light)
def contact_board(c):
    # The paper block is only a few millimetres above the table.
    for spread,blur,opacity in [(22.,26.,.18),(6.,11.,.23),(1.,5.,.28)]:
        c.drawRect(rect(104.-spread,94.-spread,802.+spread*2,940.+spread*2),paint(0x413A24,opacity,0,blur))
def grounded(s,b):
    sheet=s.plate('binding-shadow',1000.,1140.,contact_board)
    s.card(sheet,0.,7.,-74.4,cast=False,lit=.16,o=.72*ramp(b,43.,45.1))
    s.card(sheet,-797.,7.,-74.4,cast=False,lit=.16,o=.72*ramp(b,46.36,46.91))

def change_time(s,b):
    # Date registration matches the previous shot. The desk moves through a short
    # macro angle, the figure flips to four, then the front cover carries it away.
    t=b
    punch=ease(b,42.68,44.08,2.03)
    out=ease(b,44.58,46.08,2.18)
    pulse_zoom=punch*(1.-out)
    open0=ease(b,45.46,46.91,1.92)
    opening=180.*open0
    lift=ease(b,45.56,49.28,1.86)
    dive=ease(b,49.94,52.,2.21)
    follow=ramp(b,46.13,49.91)
    position=mix(v(-26.,0.,0.),v(-681.,-57.,-71.),pulse_zoom)
    position+=v(-91.,76.,59.)*sin(pi*lift)+v(-97.,0.,0.)*sin(pi*open0)
    position=mix(position,v(-233.,88.,0.),dive)
    span=zoom(2050.,962.,pulse_zoom)
    span=zoom(span,2954.,ramp(b,45.31,48.06))
    span=zoom(span,767.,dive)
    rx=-9.*(1-punch)+3.*punch+18.*sin(pi*follow)-6.*dive
    ry=1.-11*follow+5*dive
    rz=-2.1+2.*ease(b,43.25,45.)+1.3*sin(pi*lift)-4.9*dive
    proof=None
    light=1.
    tilt=4.2-3.*ease(b,43.25,45.,2.15)
    if b<42.68:
        # Keep the physical boards, spine and contact shadows as the sketch turns.
        tilt,turn,light=desk_camera(s,b)
        proof=(turn,light,3.*ramp(b,40.02,40.31))
    else:
        s.cam(*position,span=span,rx=rx,ry=ry,rz=rz,focus=-21.+109.*lift,
          aperture=.26+.19*lift,focal=1.91-.17*lift,sun=(.36-.11*lift,.52-.12*lift),coverage=1.8)
    # Cream cyclorama beyond the desk edge.
    s.card(None,0.,0.,-2240.,9900.,6100.,color=PULP,cast=False)
    spine=mix(v(-400.*cos(radians(tilt)),-400.*sin(radians(tilt)),-27.),v(0.,GROUND,0.),lift)
    spine[0]+=197.*(open0-lift)
    with s.group(*spine,s=zoom(1.,1./RATIO,lift),rx=90.*lift,rz=tilt*(1.-lift)):
        with s.group(400.,0.,27.+21.5*ramp(b,45.46,46.91),rz=-tilt*(1.-lift)):
            cyclorama(s,light)
            grounded(s,b)
            turn=ease(b,43.74,44.34)
            with s.group(-681.,-57.,-72.+187.*sin(turn*pi),ry=180.*turn):
                if b<44.04:stamp(s,min(1.8,b-39.),2,0.,0.,0.)
                else:
                    with s.group(ry=180.):
                        stamp(s,1.8,4,0.,0.,0.)
            pencil(s,507.,-108.,-49.,1.14,64.,0.,31.,PERSIMMON)
            pencil(s,587.,-72.,-50.,.98,59.,0.,15.,INK,0x278AD1)
        block(s,False)
        with s.group(ry=-opening):block(s,True,proof)
        if b>45.50:
            paper_set(s,b,opening)
            s.paper_reverses=True
            heroes(s,b,opening)
            s.paper_reverses=False

def test():
    s=Press(800)
    for b in [42.7,44.39,45.72,46.22,46.6,47.,47.4,47.73,48.2,49.,50.,50.65,51.25,52.]:
        guard.budget(HERE)
        s.start();change_time(s,b);s.expose()
        cv.imwrite(str(HERE/'prev'/f'pop2-{b:g}.png'),s.read()[:,:,::-1])
    s.release()
if __name__=='__main__':test()

