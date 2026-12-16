"""Blocking for tracked foreground elements. Units are physical pixels at the focus plane."""
from studio import *
import studio
def ss(a,b,t):return studio.ss(t,a,b)
import struct
F=1595
def curve(a,b,t,k=2.2):return edge(t,a,b,k)
def rx(t):
    c,s=cos(t),sin(t)
    return np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
def ry(t):
    c,s=cos(t),sin(t)
    return np.array([[c,0.,s],[0.,1.,0.],[-s,0.,c]])
def rz(t):
    c,s=cos(t),sin(t)
    return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
def card(x,y,z,axis,width=206,height=None,opacity=1,blur=0,stamp=0,light=.0,online=0,corner=.21,tag=0):
    v=np.zeros((4,4),'f')
    v[0,:3]=(x,y,z);v[0,3]=opacity
    v[1,:3]=axis[:,0]*width;v[1,3]=blur
    v[2,:3]=axis[:,1]*(height or width);v[2,3]=stamp
    v[3]=(light,online,corner,tag)
    return v
def book(name,fn,n,first,end,count=2,priority=None):
    # 4 RGBA texels per plane and packed far-to-near orders. Linear interpolation occurs
    # only along each profile path. Crossing positions never exchange colors.
    ar=np.zeros(((end-first)*count+1,n*4+(n+3)//4,4),'f')
    for j in range(len(ar)):
        v=np.stack(fn(j/count+first))
        ar[j,:4*n]=v.reshape(-1,4)
        ar[j,n*4:].flat[:n]=np.argsort(v[:,0,2],kind='stable') if priority is None else priority
    with (A/(name+'.flt')).open('wb') as h:
        h.write(struct.pack('<III',ar.shape[1],ar.shape[0],4))
        h.write(ar.astype('<f4').tobytes())
    print(name,n,first,end,ar.nbytes)
def team(f):
    # Seven equal cells on each of two photographic rails. Projected width and x position
    # are explicit even on approach. At rest each path is the native front-on silhouette.
    ids=[2,7,5,1,10,12,9, 15,8,6,4,13,0,11]
    players=[]
    shot=5.28
    for j,key in enumerate(ids):
        side=-1 if j<7 else 1
        col=j%7-3
        i=abs(col)
        center=(j==3)
        dest={3:-1,10:0,11:1}.get(j)
        # One contact on the cut. The echoes join in pairs, from the optical center outwards.
        tick=1.93*i+(6 if side>0 else 0)+(.94 if col<0 else 0)
        t=f-tick
        enter=curve(108.,130.,t,1.97)
        arrive=curve(107.,138.,t,2.14)
        snap=bell(t,127.,3.41)
        power=ss(110.,117.,t) if not center else 1.
        # The rails settle on a common optical pitch, independent of the width of the marks.
        spacing=189.+46.*curve(110.,141.,f,1.86)
        x=col*spacing
        y=-244.*arrive if side<0 else 142.+102.*arrive
        start=155. if center else 63.
        size=mix(start,171.,enter)+6.*snap
        z=-254.*(1-enter)*(0 if center else 1)+37.*snap
        pitch=.252*(1.-enter)*side*(0 if center else 1)
        yaw=.58*col/3.*(1.-enter)
        roll=.018*snap*side
        # A controlled glide with an identical gap in every column, followed by a stop.
        examine=curve(146.,180.,f,1.48)
        x+=col*4.*examine;y+=side*4.*examine
        size+=3.*examine
        if dest is not None:
            move=curve(190. if dest==0 else 197.,219. if dest==0 else 222.,f,1.839)
            lateral=curve(197.,225.,f,2.)
            righttime=curve(201.,225.,f,2.36)
            x=mix(x,(38.-112.)*shot,righttime if dest==1 else lateral)
            y=mix(y,(17.+dest*58.)*shot,move)
            size=mix(size,33.05*shot,move)
            z=mix(z,0.,move)
            if f>=189.:roll=pitch=yaw=0.
        else:
            flight=curve(179.+(3-i)*1.7,204.-i*.22,f,1.755)
            power*=1.-ss(184.+(3-i)*1.4,199.+(3-i)*.37,f)
            size*=1.-.33*flight
            y+=side*417.*flight
            z-=580.*flight
            pitch+=side*.53*flight
            yaw+=.224*col*flight
        x*=1.-z/F
        y*=1.-z/F
        size*=1.-z/F
        matrix=rz(roll)@ry(yaw)@rx(pitch)
        gloss=bell(f,127.+tick,4.1)
        wave=bell(f,157.+5.*col*side+5*side,6.)
        players.append(card(x,y,z,matrix,max(1.,size),opacity=power if f>=109. else 0,
                        stamp=key,blur=.245+.36*abs(z/259.),light=gloss,
                        online=wave,tag=float(dest is not None)))
    return players
def build():
    book('sweep',team,14,84,255)
if __name__=='__main__':build()
