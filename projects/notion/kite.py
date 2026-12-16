"""Bowed wooden spars, folded paper, a dancing string of cut-ribbon bows."""
from brush import *

def print_sail(c,wink=0.):
    # Four-panel kite. Printed like a little sun with alternating full-bleed rays.
    c.clear(color(0xFFBD20))
    daub(c,'M 0 0 L 261 0 L 261 206 L 0 215Z',0xFFB611)
    daub(c,'M 259 0 L 520 0 L 520 215 L 259 206Z',0xFFDA5E)
    daub(c,'M 0 206 L 260 206 L 260 666 L 0 660Z',0xFFD04B)
    daub(c,'M 260 206 L 520 206 L 520 666 L 260 660Z',0xFFAA12)
    xf(c,260,261)
    for k in range(12):
        c.rotate(30)
        daub(c,'M -14 -116 L 2 -187 L 14 -115 L 0 -105 Z',PERSIMMON,.9)
    disk(c,0,0,102,0xF84C26)
    disk(c,0,-1,90,BONE)
    # Face of an impish sun. A tiny wink at the dog.
    nib(c,'M -46 7 Q -43 34 -7 33 Q 23 30 27 3',5.6,INK)
    nib(c,'M 21 3 L 33 4',4.4,INK)
    if wink<.94:
        oval(c,-39,-18,6.8+4.1*wink,12.5*(1.-wink)+.4*wink,INK,7)
    if wink>.2:
        # The pencil line replaces the eye at the top of the tether shot.
        nib(c,'M -53 -15 Q -43 -27 -29 -17',4.8*wink,INK,.19)
        nib(c,'M -48 -15 L -52 -12',2.4*wink,INK,.16)
    oval(c,9,-27,6.5,12.5,INK,7)
    if wink<.55:oval(c,-41,-14-3*wink,2.-wink,2.8*(1.-wink),BONE)
    oval(c,7,-24,2.,2.8,BONE)
    nib(c,'M -14 -18 L -23 -1 L -8 2',4,INK)
    oval(c,-58,7,9.,5.,PERSIMMON,-8)
    oval(c,46,-7,9.,5.,PERSIMMON,-8)
    for x,y in [(38,-26),(49,-28),(45,-36),(-54,-15),(-66,-10)]:
        disk(c,x,y,1.8,INK)
    nib(c,f'M -48 {-42-2.*wink} Q -40 {-54.-8.*wink} -30 {-45.-3.*wink} M 1 -53 Q 9 -61 19 -55',4.,INK)
    c.restore()
    # Long folds and spar shadows. Tails continue off the cut sheet.
    for d in ['M 0 205 L 525 205','M 260 0 L 260 670']:
        daub(c,d,0xA3711A,.2,6,.17)
    daub(c,'M 263 5 L 263 665 M 5 208 L 522 208',W,0.,2.4,.43)
    border="M 257 6 L 510 205 L 260 652 L 9 205Z"
    daub(c,border,0xE98D13,.5,4.,.7)
    for i in range(4):
        xy=np.array([(260,18),(498,205),(260,633),(20,205)])
        a,b=xy[i],xy[(i+1)%4]
        for j in np.arange(0.,1.,.049):
            line(c,*mix(a,b,j),*mix(a,b,j+.021),1.8,0xA9712B,.74)
    # Printed corner tapes.
    daub(c,'M 245 0 L 278 0 L 310 44 L 209 44Z M 514 158 L 514 259 L 463 240 L 463 173Z M 6 155 L 56 152 L 56 252 L 5 251Z M 222 589 L 298 589 L 271 660 L 240 660Z',PERSIMMON)
    for x in [232,248,264,280]:
        line(c,x,30,x+9,17,3.8,BONE)
    for x in [28,482]:
        for y in [198,220]:
            disk(c,x,y,4.2,BONE)
    daub(c,'M 237 610 L 275 610 L 260 623Z',BONE)

def ribbons(c,kind):
    d='M 5 9 Q 36 7 70 36 Q 111 12 135 7 L 123 37 L 137 69 Q 102 69 70 48 Q 41 74 5 72 L 16 42Z'
    print_path(c,d,[PERSIMMON,INK,BONE][kind],INK,3.)
    daub(c,'M 41 33 L 63 42 L 44 43Z M 76 41 L 101 29 L 99 36Z',BONE if kind!=2 else PERSIMMON)
    print_path(c,'M 62 32 Q 73 28 79 37 L 76 53 L 60 48Z',SUN,INK,2.4)

def flight(s,t,x=410,y=-156,z=124,size=.77,angle=21,tip=-11,yaw=21,flutter=1,tail=1,wink=0.):
    """The string, attachment point and trailing ribbons share the animated kite transform."""
    with s.group(x,y,z,size,rx=tip,ry=yaw,rz=angle):
        blink=round(clip(wink)*7)
        silk=s.plate(('sun-printed-kite',blink),520,660,lambda c:print_sail(c,blink/7.),scale=2)
        def sail(a,b):
            a=np.asarray(a,'f4');b=np.asarray(b,'f4')
            # b maps from -205 to 455. a varies from -1 to 1.
            f=np.where(b<0,(205.+b)/205.,(455.-b)/455.)
            w=260*f*a
            u=w/260.
            edge=abs(u)
            flex=(1-edge)*edge*(28+flutter*9*np.sin(t*7+a*2+b*.009))
            lift=20.-58.*edge+flex+.00015*b*b
            lift+=flutter*14*np.sin(t*5.5+b*.013+a*.89)*edge
            return np.stack((w,b-51,lift),axis=-1)
        ab=grid_uv(24,30)
        a=ab[:,:,0]*2-1
        b=np.interp(ab[:,:,1],[0.,.33333333,1.],[-205.,0.,455.]).astype('f4')
        points=sail(a,b)
        uv=np.stack((points[:,:,0]/520.+.5,(b+205.)/660.),axis=-1)
        s.mesh(points,silk,uv=uv)
        # Thin exposed bamboo spars on reverse, lacquered ferrules.
        spine=points[:,12,:]
        s.line(spine-v(0,0,5),6.,0x815022)
        s.line(points[10]-v(0,0,5),6.,0x885327)
        knot=v(-171,-14,-42)
        for k in [6,21]:
            s.line([spine[k]-v(0,0,9),knot],2.65,0x765629)
        # Fibres wound around the junction.
        def spool(c):
            disk(c,15,15,12,INK)
            for i in range(4):line(c,7+i*4,11,11+i*4,20,2.4,BONE)
        s.card(s.plate('kite-knot',30,30,spool,scale=3.),*knot)
        # Anchor the line to the left eyelet on the moving, bowed membrane.
        grommet=sail(-232.*205./(198.*260.),-7.)
        string=s.point(*(grommet+v(0.,0.,2.5)))
        low=s.point(*points[-1,12])
    if tail>.01:
        low=s.local(low)
        q=np.linspace(0,1,80,dtype='f4')[:,None]*tail
        phase=q*7.-t*3.5
        a=low+np.hstack((
            size*(-142*q+37*np.sin(phase)*np.sin(q*pi)),
            size*(347*q+27*q*np.sin(phase)),
            size*(73*np.sin(q*6+2*t)*q-24*q)))
        s.line(a,3.3*size,INK)
        for j in range(5):
            i=j*14+12
            m=a[i+2]-a[i-2]
            ang=degrees(atan2(m[1],m[0]))-90
            kind=[0,2,1,0,0][j]
            b=s.plate('bow-'+str(kind),144,80,lambda c:ribbons(c,kind),scale=2)
            with s.group(*a[i],s=size*(.78-.05*j),rx=26*sin(t*7-j),ry=-14+38*cos(t*4.4-j),rz=ang+8*sin(t*7+j)):
                s.card(b,0,0,2.)
    return string

def cord(s,t,mouth,knot,slack=.045,width=3.7):
    mouth,knot=s.local([mouth,knot])
    q=np.linspace(0.,1.,66,dtype='f4')[:,None]
    length=np.linalg.norm(mouth-knot)
    curves=np.sin(q*pi)
    sag=slack*length*(1+.11*sin(t*3))
    cord=mix(mouth,knot,q)
    cord[:,1:2]+=curves*(sag+9*np.sin(q*8-t*5))
    cord[:,2:3]+=curves*23
    s.line(cord,width,INK)

