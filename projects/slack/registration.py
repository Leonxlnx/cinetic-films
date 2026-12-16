"""A moving line of contact resolves the halftone into continuous blue."""
from studio import *
from voice import AZURE
from pressure import rake
from callend import LATE
from opening import PULP,VIOLET
TONE=0x0464C5

PITCH=8.5
def nip(t):
    return swing(t,1543.,1592.,.442,1.22,1.42)
def wave(c,t,index=0):
    if t<1543. or t>=1592.:return
    g=LATE[1]
    travel=nip(t)
    span=g.w*.25
    front=mix(-g.w*.5-span,g.w*.5+span,travel)
    steps=rake(g,PITCH)
    f=sqrt(sin(pi*travel))
    for j,(x,parts) in enumerate(steps):
        if not parts:continue
        rel=(x-front)/span
        force=(1.-sat(abs(rel)))**1.3*f
        if force<.02:continue
        px=g.cx+x
        # The upper and lower impressions start on the outline.
        for direction,y in [(-1.,parts[0][0]),(1.,parts[-1][1])]:
            pulse=(.89+.31*sin(.392*t+j*.83+direction))
            h=(.61+.56*pulse)*force
            height=h*(77. if direction<0. else 49.)
            tint=blend(0x56BDEB,0x094EB7,.81*force)
            py=g.cy+y
            if index==0:
                for k in range(min(20,int(height/PITCH)+1)):
                    z=k*PITCH
                    atten=max(0.,1.-z/max(height,1.))
                    rad=PITCH*.49*sqrt(atten)*min(1.,force*4.)
                    ox=px+1.86*(k%2)
                    oy=py+direction*(z+PITCH*.27)
                    a=(.82-.21*abs(rel))*ease(force,0.,.29)
                    disc(c,ox,oy,rad,tint,a)
                    if rad>2.7:disc(c,ox+rad*.35,oy-rad*.33,rad*.17,PULP,.82)
            elif index==1:
                if height>2.:
                    width=5.61*min(1.,force*3.1)
                    line(c,(px,py),(px,py+direction*height),tint,width,ease(force,0.,.31))
            else:
                size=min(1.,force*5.)
                n=ceil(height/PITCH)
                for k in range(n):
                    z=k*PITCH
                    rad=PITCH*.51*size*ease(height-z,1.,2.*PITCH)
                    if rad>.1:
                        tone=blend(TONE,0x65DAFF,sat(.72*z/height))
                        disc(c,px,py+direction*z,rad,tone,.92)
        # One small spot of cyan sits in the newly painted stroke.
        if index==2 and force>.57:
            a,b=max(parts,key=lambda p:p[1]-p[0])
            disc(c,px,g.cy+(a+b)*.5,PITCH*.18,0xBEEFFF,ease(force,.57,.97))
def test():
    from proofword import coordinates,phase
    moments=(1558.,1567.,1574.)
    s,c=page(W*2,3*465,.389,PULP)
    for i in range(3):
        for j,t in enumerate(moments[::2]):
            with save(c,j*W,465*(.5+i)-CY):
                x,y,z=coordinates(t)
                with save(c,x,y,z):wave(c,t,i)
                phase(c,t,2)
    export(s,D/'cache'/'reg-A.png')
if __name__=='__main__':test()
