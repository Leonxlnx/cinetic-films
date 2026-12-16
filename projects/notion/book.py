"""Physical typography, desk and lathed pencil geometry."""
from meadow import *
from calendar_ui import brand,zoom_curve

SERIF=str(HERE/'type/Bookface')
FAT=str(HERE/'type/Stamp')
ULTRA=0x16478B
FIELD=0xFFBD27
PULP=0xFFF9E8

def label(s,words,x,y,z,size=144,face=SERIF,col=INK,tracking=-.04,align=.5,tilt=0,mode=1.,cast=False,opac=1.):
    if opac<.001:return
    w=ceil(width(words,size,face,tracking)+size*.45)
    h=ceil(size*1.78)
    draw=lambda c:txt(c,words,size*.225,h*.5,size,col,face,tracking,0.)
    p=s.plate(('letter',words,size,face,col,tracking),w,h,draw,scale=min(2.,3050/w))
    with s.group(x,y,z,rz=tilt):
        s.card(p,0,0,0,anchor=((align*(w-size*.45)+size*.225)/w,.5),cast=cast,lit=mode,o=opac)

def pencil(s,x,y,z,size=1,heading=-38,elevation=32,spin=0,pigment=INK,shell=FIELD):
    """A hexagonal graphite pencil. Planes meet the tip exactly."""
    with s.group(x,y,z,size,ry=-elevation,rz=heading):
        with s.group(rx=spin):
            n=6
            ang=np.linspace(0,2*pi,n+1,dtype='f4')
            # Separate material stations at the scored sharpened end and ferrule.
            for x1,x2,r1,r2,col in [
                (0,20,1.3,6.8,pigment),(20,101,6.8,25.,0xE5AE6D),
                (101,114,25,25,0xF5C300),(114,709,25,25,shell),
                (709,724,25,25,INK),(724,728,25,25,BONE),(728,751,25,25,INK),
                (751,758,25,25,0xBCAA81),(758,807,25,25,0xF25B46),(807,811,25,21,0xE64936),
                (811,812,21,.1,0xD94230)]:
                q=np.empty((2,n+1,3),dtype='f4')
                q[0,:,0]=x1;q[1,:,0]=x2
                q[:,:,1]=np.array([[r1],[r2]])*np.sin(ang)
                q[:,:,2]=np.array([[r1],[r2]])*np.cos(ang)
                if x1==101 or x2==101:
                    which=0 if x1==101 else 1
                    q[which,:,0]+=np.array([2,-6,5,-3,6,-3,2],dtype='f4')
                s.mesh(q,color=col,surface=(2*pi*(r1+r2)*.5,max(1.,x2-x1)))
            # Tiny blind deboss and ink detailing on the yellow shaft.
            with s.group(570,10.8,19.5,rx=-30):
                label(s,'2B',0,0,1.4,15,'Strong',INK,-.006)
                s.card(None,44,0,1,w=43,h=2.1,color=INK,cast=False)


def table(s,theme=0,light=1.):
    s.card(None,0,0,-75,w=5000,h=3350,color=tint(W,PULP if theme==0 else ULTRA,light),lit=light)

